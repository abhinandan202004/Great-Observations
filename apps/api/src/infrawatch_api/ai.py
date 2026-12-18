"""Root-cause suggestions, feedback on them, and the shadow-mode gate (G6.2, G6.4, G6.5).

The worker writes predictions (ADR 0025); this only reads them, so a slow or failed model never
slows an incident page. In shadow mode (ADR 0027) only Admins see suggestions, and switching to
live is refused until the provider answering now has top-3 accuracy of at least 70% over at
least 20 incidents with an approved runbook. Evidence includes logs, so viewers and stakeholders
never see a suggestion (G8.5).
"""

from datetime import datetime
from typing import Annotated, Literal
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Request, status
from pydantic import BaseModel, Field
from sqlalchemy import text

from infrawatch_api.access import load_roles, require
from infrawatch_api.audit import record
from infrawatch_core.policy import Capability
from infrawatch_core.roles import Role
from infrawatch_core.runbook import RootCause

router = APIRouter(tags=["ai"])
DETAIL = Depends(require(Capability.VIEW_INCIDENT_DETAIL))
FEEDBACK = Depends(require(Capability.GIVE_AI_FEEDBACK))
ADMIN = Depends(require(Capability.MANAGE_USERS_TEAMS_RULES))

TARGET_TOP3 = 0.7  # fixed on 2026-11-09, before any evaluation (G6.3)
TARGET_SCORED = 20

Mode = Literal["shadow", "live"]
Vote = Literal["up", "down"]

LATEST = text(
    "SELECT p.id, p.provider, p.model, p.evidence, p.output, p.created_at FROM predictions p "
    "WHERE p.incident_id = :id AND p.kind = 'rca' ORDER BY p.created_at DESC LIMIT 1"
)
# Per prediction: was it scored (the incident has an approved runbook), and did the approved
# root cause come first, or in the first three?
SCOREBOARD = text(
    "WITH truth AS (SELECT DISTINCT ON (v.incident_id) v.incident_id, v.root_cause_category "
    "AS category FROM runbook_versions v JOIN runbook_reviews r ON r.version_id = v.id "
    "AND r.decision = 'approved' ORDER BY v.incident_id, v.version DESC), "
    "judged AS (SELECT p.provider, p.model, p.created_at, p.error IS NOT NULL AS failed, "
    "(p.error IS NULL AND t.category IS NOT NULL) AS scored, "
    "coalesce(p.output -> 'causes' -> 0 ->> 'category' = t.category, false) AS top1, "
    "coalesce((SELECT bool_or(c.cause ->> 'category' = t.category) FROM "
    "jsonb_array_elements(p.output -> 'causes') WITH ORDINALITY c(cause, n) WHERE c.n <= 3), "
    "false) AS top3 FROM predictions p LEFT JOIN truth t ON t.incident_id = p.incident_id "
    "WHERE p.kind = 'rca') "
    "SELECT provider, model, count(*) AS predictions, count(*) FILTER (WHERE failed) AS failed, "
    "count(*) FILTER (WHERE scored) AS scored, count(*) FILTER (WHERE scored AND top1) AS top1, "
    "count(*) FILTER (WHERE scored AND top3) AS top3, max(created_at) AS latest "
    "FROM judged GROUP BY provider, model ORDER BY latest DESC"
)


class EvidenceOut(BaseModel):
    id: str
    kind: str  # alert, metric, log, change or runbook
    text: str
    ref: str  # metric name, log level, service, or the past incident's id


class CauseOut(BaseModel):
    category: RootCause
    confidence: float
    reason: str
    evidence: list[EvidenceOut]  # only what this cause cites, in its order
    my_vote: Vote | None


class RcaOut(BaseModel):
    # shadow: hidden from this caller; pending: not analysed yet; unavailable: the provider failed
    state: Literal["shadow", "pending", "unavailable", "ready"]
    shadow: bool = False  # shown only because the caller is an Admin while in shadow mode
    prediction_id: UUID | None = None
    provider: str | None = None
    model: str | None = None
    created_at: datetime | None = None
    causes: list[CauseOut] = []


async def _mode(request: Request) -> Mode:
    async with request.app.state.engine.connect() as conn:
        return (await conn.execute(text("SELECT mode FROM ai_settings"))).scalar_one()  # type: ignore[no-any-return]


@router.get("/incidents/{incident_id}/rca")
async def get_rca(incident_id: UUID, request: Request, user: Annotated[UUID, DETAIL]) -> RcaOut:
    shadow = await _mode(request) == "shadow"
    if shadow and Role.ADMIN not in await load_roles(request, user):
        return RcaOut(state="shadow")
    async with request.app.state.engine.connect() as conn:
        exists = await conn.execute(
            text("SELECT 1 FROM incidents WHERE id = :id"), {"id": incident_id}
        )
        if exists.scalar_one_or_none() is None:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "Incident not found")
        found = (await conn.execute(LATEST, {"id": incident_id})).one_or_none()
        if found is None:
            return RcaOut(state="pending", shadow=shadow)
        about = {
            "shadow": shadow,
            "prediction_id": found.id,
            "provider": found.provider,
            "model": found.model,
            "created_at": found.created_at,
        }
        if found.output is None:
            return RcaOut(state="unavailable", **about)
        votes = dict(
            (
                await conn.execute(
                    text(
                        "SELECT category, vote FROM prediction_feedback "
                        "WHERE prediction_id = :p AND user_id = :u"
                    ),
                    {"p": found.id, "u": user},
                )
            )
            .tuples()
            .all()
        )
    evidence = {e["id"]: EvidenceOut.model_validate(e) for e in found.evidence}
    return RcaOut(
        state="ready",
        causes=[
            CauseOut(
                category=c["category"],
                confidence=c["confidence"],
                reason=c["reason"],
                evidence=[evidence[i] for i in c["evidence"] if i in evidence],
                my_vote=votes.get(c["category"]),
            )
            for c in found.output["causes"]
        ],
        **about,
    )


class FeedbackIn(BaseModel):
    prediction_id: UUID
    category: RootCause
    vote: Vote
    comment: str = Field(default="", max_length=2000)


@router.put("/incidents/{incident_id}/rca/feedback", status_code=status.HTTP_204_NO_CONTENT)
async def give_feedback(
    incident_id: UUID, body: FeedbackIn, request: Request, user: Annotated[UUID, FEEDBACK]
) -> None:
    """One vote per person and cause, which they may change (G6.5)."""
    if await _mode(request) == "shadow":
        raise HTTPException(status.HTTP_409_CONFLICT, "AI suggestions are in shadow mode.")
    async with request.app.state.engine.begin() as conn:
        output = (
            await conn.execute(
                text(
                    "SELECT output FROM predictions WHERE id = :p AND incident_id = :i "
                    "AND kind = 'rca'"
                ),
                {"p": body.prediction_id, "i": incident_id},
            )
        ).scalar_one_or_none()
        if output is None:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "No suggestion with that id here")
        if body.category not in {c["category"] for c in output["causes"]}:
            raise HTTPException(
                status.HTTP_422_UNPROCESSABLE_CONTENT, "That cause is not among the suggestions."
            )
        await conn.execute(
            text(
                "INSERT INTO prediction_feedback (prediction_id, user_id, category, vote, comment) "
                "VALUES (:p, :u, :category, :vote, :comment) "
                "ON CONFLICT (prediction_id, user_id, category) DO UPDATE SET "
                "vote = excluded.vote, comment = excluded.comment, updated_at = now()"
            ),
            {
                "p": body.prediction_id,
                "u": user,
                "category": body.category,
                "vote": body.vote,
                "comment": body.comment,
            },
        )
        await record(
            conn,
            actor_id=user,
            action="prediction.feedback",
            target_type="prediction",
            target_id=str(body.prediction_id),
            detail={"category": body.category, "vote": body.vote},
        )


class ProviderScore(BaseModel):
    provider: str
    model: str | None
    predictions: int
    failed: int
    scored: int  # incidents with an approved runbook to judge against
    top1: int
    top3: int


class AiSettings(BaseModel):
    mode: Mode
    target_top3: float = TARGET_TOP3
    target_scored: int = TARGET_SCORED
    providers: list[ProviderScore]  # the provider answering now first
    live_allowed: bool


class ModeIn(BaseModel):
    mode: Mode


def _allowed(providers: list[ProviderScore]) -> bool:
    if not providers:
        return False
    now = providers[0]
    return now.scored >= TARGET_SCORED and now.top3 >= TARGET_TOP3 * now.scored


async def _settings(request: Request) -> AiSettings:
    async with request.app.state.engine.connect() as conn:
        mode = (await conn.execute(text("SELECT mode FROM ai_settings"))).scalar_one()
        rows = (await conn.execute(SCOREBOARD)).all()
    providers = [ProviderScore.model_validate(row, from_attributes=True) for row in rows]
    return AiSettings(mode=mode, providers=providers, live_allowed=_allowed(providers))


@router.get("/ai-settings", dependencies=[ADMIN])
async def get_ai_settings(request: Request) -> AiSettings:
    """The scoreboard (G6.4): per provider, how often the approved root cause ranked first or in
    the first three."""
    return await _settings(request)


@router.put("/ai-settings")
async def set_ai_mode(body: ModeIn, request: Request, actor: Annotated[UUID, ADMIN]) -> AiSettings:
    current = await _settings(request)
    if body.mode == "live" and not current.live_allowed:
        now = current.providers[0] if current.providers else None
        so_far = f"{now.top3} of {now.scored}" if now else "no incidents"
        raise HTTPException(
            status.HTTP_409_CONFLICT,
            f"Suggestions stay in shadow mode until the approved root cause is in the top three "
            f"for at least 70% of at least {TARGET_SCORED} incidents; so far {so_far}.",
        )
    async with request.app.state.engine.begin() as conn:
        before = (await conn.execute(text("SELECT mode FROM ai_settings FOR UPDATE"))).scalar_one()
        await conn.execute(text("UPDATE ai_settings SET mode = :mode"), {"mode": body.mode})
        await record(
            conn,
            actor_id=actor,
            action="ai_settings.update",
            target_type="ai_settings",
            target_id="mode",
            detail={"from": before, "to": body.mode},
        )
    return current.model_copy(update={"mode": body.mode})
