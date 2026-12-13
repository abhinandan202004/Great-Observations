"""Alert drafts for Production Support to raise or dismiss, and the rules that create them."""

from datetime import UTC, datetime, timedelta
from typing import Annotated, Literal
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Request, status
from pydantic import BaseModel, Field
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncConnection

from infrawatch_api.access import require
from infrawatch_api.audit import record
from infrawatch_api.incidents import Detail, FiredAlert, RaiseIn, load_detail, open_incident
from infrawatch_api.telemetry import Level
from infrawatch_core.alerting import Comparator
from infrawatch_core.anomaly import Direction
from infrawatch_core.lifecycle import Severity
from infrawatch_core.policy import Capability
from infrawatch_core.recommend import Recommender, Statistical

router = APIRouter(tags=["alerting"])
RAISER = Depends(require(Capability.RAISE_INCIDENT))


class Draft(FiredAlert):
    id: UUID
    service: str
    severity: Severity
    silenced: bool  # a silence covered it when it fired, so it paged no one


class DraftRaiseIn(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    impact: str = Field(min_length=1, max_length=2000)
    description: str = Field(min_length=1, max_length=10000)
    severity: Severity


RuleKind = Literal["threshold", "anomaly", "absence", "log"]
LOG_LINES = "log lines"  # the metric every log rule reports as


class AlertRuleIn(BaseModel):
    """A whole rule. The fields a kind does not use are cleared by ``normalise``."""

    name: str = Field(min_length=1, max_length=120)
    service: str = Field(min_length=1, max_length=200)
    metric: str = Field(default=LOG_LINES, min_length=1, max_length=200)
    kind: RuleKind = "threshold"
    comparator: Direction = Direction.ABOVE
    threshold: float | None = Field(default=None, allow_inf_nan=False)  # a line count for logs
    duration_seconds: int = Field(ge=0, le=24 * 60 * 60)
    severity: Severity
    enabled: bool = True
    log_levels: list[Level] = []
    log_query: str | None = Field(default=None, max_length=200)


class AlertRuleChange(BaseModel):
    """Any of a rule's fields; the rest keep their stored values."""

    name: str | None = Field(default=None, min_length=1, max_length=120)
    service: str | None = Field(default=None, min_length=1, max_length=200)
    metric: str | None = Field(default=None, min_length=1, max_length=200)
    kind: RuleKind | None = None
    comparator: Direction | None = None
    threshold: float | None = Field(default=None, allow_inf_nan=False)
    duration_seconds: int | None = Field(default=None, ge=0, le=24 * 60 * 60)
    severity: Severity | None = None
    enabled: bool | None = None
    log_levels: list[Level] | None = None
    log_query: str | None = Field(default=None, max_length=200)


class AlertRule(AlertRuleIn):
    id: UUID
    auto: bool
    kind: Literal[RuleKind, "slo"] = "threshold"  # type: ignore[assignment]  # listed, not made here
    slo_id: UUID | None = None  # an SLO's burn rule, changed only on its SLO


SLO_OWNED = "This rule belongs to an SLO; change it on the SLO's page."


def normalise(rule: AlertRuleIn) -> AlertRuleIn:
    """Fix what a kind decides for itself: a log rule counts lines above its threshold, an
    absence rule has no direction, and only log rules carry log filters."""
    if rule.kind == "log":
        query = (rule.log_query or "").strip() or None
        return rule.model_copy(
            update={"metric": LOG_LINES, "comparator": Direction.ABOVE, "log_query": query}
        )
    fixed: dict[str, object] = {"log_levels": [], "log_query": None}
    if rule.kind == "absence":
        fixed["comparator"] = Direction.EITHER
    return rule.model_copy(update=fixed)


def rule_problem(rule: AlertRuleIn) -> str | None:
    """Why a normalised rule cannot be saved, in words for the form; the database checks agree."""
    if rule.kind == "threshold":
        if rule.threshold is None:
            return "A threshold rule needs a threshold."
        if rule.comparator is Direction.EITHER:
            return "A threshold rule fires above or below its threshold, not either."
    elif rule.kind == "log":
        if rule.threshold is None or rule.threshold < 0:
            return "A log rule needs the number of lines it allows, 0 or more."
        if rule.duration_seconds < 60:
            return "A log rule counts lines over a window of at least one minute."
        if not rule.log_levels and not rule.log_query:
            return "A log rule needs a level or text to match."
    elif rule.threshold is not None:
        return f"An {rule.kind} rule takes no threshold."
    if rule.kind == "absence" and rule.duration_seconds == 0:
        return "An absence rule needs how long the silence lasts before it fires."
    return None


DRAFTS = (
    "SELECT a.id, s.name AS service, a.severity, r.name AS rule, r.kind, a.metric, a.attrs, "
    "r.comparator, "
    "r.threshold, a.breach_started_at, a.last_fired_at, a.fire_count, a.snapshot, "
    "a.silence_id IS NOT NULL AS silenced FROM alerts a "
    "JOIN alert_rules r ON r.id = a.rule_id JOIN services s ON s.id = a.service_id "
    "WHERE a.state = 'draft'"
)
RULES = (
    "SELECT r.id, r.name, s.name AS service, r.metric, r.kind, r.comparator, r.threshold, "
    "r.duration_seconds, r.severity, r.enabled, r.auto, coalesce(r.log_levels, '{}') AS "
    "log_levels, r.log_query, r.slo_id FROM alert_rules r JOIN services s ON s.id = r.service_id "
    "WHERE r.deleted_at IS NULL"
)
ADMIN = Depends(require(Capability.MANAGE_USERS_TEAMS_RULES))


async def _locked_draft(conn: AsyncConnection, alert_id: UUID) -> Draft:
    row = (
        await conn.execute(text(f"{DRAFTS} AND a.id = :id FOR UPDATE OF a"), {"id": alert_id})
    ).first()
    if row is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "No open draft with that id")
    return Draft.model_validate(row, from_attributes=True)


@router.get("/drafts", dependencies=[RAISER])
async def list_drafts(request: Request) -> list[Draft]:
    async with request.app.state.engine.connect() as conn:
        rows = await conn.execute(text(f"{DRAFTS} ORDER BY a.fired_at DESC"))
        return [Draft.model_validate(r, from_attributes=True) for r in rows]


@router.post("/drafts/{alert_id}/raise", status_code=status.HTTP_201_CREATED)
async def raise_draft(
    alert_id: UUID,
    body: DraftRaiseIn,
    request: Request,
    actor: Annotated[UUID, RAISER],
) -> Detail:
    async with request.app.state.engine.begin() as conn:
        draft = await _locked_draft(conn, alert_id)
        incident_id = await open_incident(
            conn, RaiseIn(**body.model_dump(), service=draft.service), actor, alert_id
        )
        await conn.execute(
            text(
                "UPDATE alerts SET state = 'raised', incident_id = :incident, decided_by = :actor, "
                "decided_at = now() WHERE id = :id"
            ),
            {"incident": incident_id, "actor": actor, "id": alert_id},
        )
        return await load_detail(conn, incident_id)


@router.post("/drafts/{alert_id}/dismiss")
async def dismiss_draft(
    alert_id: UUID, request: Request, actor: Annotated[UUID, RAISER]
) -> dict[str, str]:
    async with request.app.state.engine.begin() as conn:
        draft = await _locked_draft(conn, alert_id)
        await conn.execute(
            text(
                "UPDATE alerts SET state = 'dismissed', decided_by = :actor, decided_at = now() "
                "WHERE id = :id"
            ),
            {"actor": actor, "id": alert_id},
        )
        await record(
            conn,
            actor_id=actor,
            action="alert.dismiss",
            target_type="alert",
            target_id=str(alert_id),
            detail={"rule": draft.rule, "service": draft.service},
        )
    return {"id": str(alert_id)}


@router.get("/alert-rules", dependencies=[Depends(require(Capability.VIEW_TELEMETRY))])
async def list_rules(request: Request) -> list[AlertRule]:
    async with request.app.state.engine.connect() as conn:
        rows = await conn.execute(text(f"{RULES} ORDER BY r.name"))
        return [AlertRule.model_validate(r, from_attributes=True) for r in rows]


async def _save(conn: AsyncConnection, rule: AlertRuleIn, rule_id: UUID | None) -> UUID:
    """Insert or update one rule; refuse it in words if it is not a rule we can run."""
    rule = normalise(rule)
    problem = rule_problem(rule)
    if problem:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, problem)
    service = await conn.scalar(
        text("SELECT id FROM services WHERE name = :name"), {"name": rule.service}
    )
    if service is None:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, "No such service.")
    values = {**rule.model_dump(exclude={"service"}), "service_id": service, "id": rule_id}
    try:
        if rule_id is None:
            created = await conn.scalar(
                text(
                    "INSERT INTO alert_rules (name, service_id, metric, kind, comparator, "
                    "threshold, duration_seconds, severity, enabled, log_levels, log_query) "
                    "VALUES (:name, :service_id, :metric, :kind, :comparator, :threshold, "
                    ":duration_seconds, :severity, :enabled, CAST(:log_levels AS text[]), "
                    ":log_query) RETURNING id"
                ),
                values,
            )
            return UUID(str(created))
        await conn.execute(
            text(
                "UPDATE alert_rules SET name = :name, service_id = :service_id, metric = :metric, "
                "kind = :kind, comparator = :comparator, threshold = :threshold, "
                "duration_seconds = :duration_seconds, severity = :severity, enabled = :enabled, "
                "log_levels = CAST(:log_levels AS text[]), log_query = :log_query WHERE id = :id"
            ),
            values,
        )
    except IntegrityError as error:
        raise HTTPException(
            status.HTTP_409_CONFLICT, "Another rule already has this name."
        ) from error
    return rule_id


async def _rule(conn: AsyncConnection, rule_id: UUID, lock: bool = False) -> AlertRule:
    locking = " FOR UPDATE OF r" if lock else ""
    row = (await conn.execute(text(f"{RULES} AND r.id = :id{locking}"), {"id": rule_id})).first()
    if row is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "No such rule")
    return AlertRule.model_validate(row, from_attributes=True)


@router.post("/alert-rules", status_code=status.HTTP_201_CREATED)
async def create_rule(
    body: AlertRuleIn, request: Request, actor: Annotated[UUID, ADMIN]
) -> AlertRule:
    async with request.app.state.engine.begin() as conn:
        rule_id = await _save(conn, body, None)
        after = await _rule(conn, rule_id)
        await record(
            conn,
            actor_id=actor,
            action="alert_rule.create",
            target_type="alert_rule",
            target_id=str(rule_id),
            detail={"to": str(after.model_dump(mode="json", exclude={"id", "auto"}))},
        )
        return after


@router.put("/alert-rules/{rule_id}")
async def update_rule(
    rule_id: UUID, body: AlertRuleChange, request: Request, actor: Annotated[UUID, ADMIN]
) -> AlertRule:
    async with request.app.state.engine.begin() as conn:
        before = await _rule(conn, rule_id, lock=True)
        if before.kind == "slo":
            raise HTTPException(status.HTTP_409_CONFLICT, SLO_OWNED)
        changes = body.model_dump(exclude_unset=True)
        if before.auto and changes.get("kind", before.kind) != before.kind:
            raise HTTPException(
                status.HTTP_422_UNPROCESSABLE_CONTENT, "An automatic rule stays an anomaly rule."
            )
        merged = AlertRuleIn.model_validate(
            {**before.model_dump(exclude={"id", "auto", "slo_id"}), **changes}
        )
        await _save(conn, merged, rule_id)
        after = await _rule(conn, rule_id)
        await record(
            conn,
            actor_id=actor,
            action="alert_rule.update",
            target_type="alert_rule",
            target_id=str(rule_id),
            detail={
                "from": str(before.model_dump(mode="json", include=set(changes))),
                "to": str(after.model_dump(mode="json", include=set(changes))),
            },
        )
        return after


@router.delete("/alert-rules/{rule_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_rule(rule_id: UUID, request: Request, actor: Annotated[UUID, ADMIN]) -> None:
    """Retire the rule. Its row stays, because past alerts and incidents name it."""
    async with request.app.state.engine.begin() as conn:
        before = await _rule(conn, rule_id, lock=True)
        if before.kind == "slo":
            raise HTTPException(status.HTTP_409_CONFLICT, SLO_OWNED)
        await conn.execute(
            text("UPDATE alert_rules SET deleted_at = now(), enabled = false WHERE id = :id"),
            {"id": rule_id},
        )
        await record(
            conn,
            actor_id=actor,
            action="alert_rule.delete",
            target_type="alert_rule",
            target_id=str(rule_id),
            detail={"from": str(before.model_dump(mode="json", exclude={"id", "auto"}))},
        )


class AlertingSettings(BaseModel):
    auto_anomaly: bool  # judge every metric no anomaly rule watches, creating P4 auto rules


@router.get("/alerting-settings", dependencies=[Depends(require(Capability.VIEW_TELEMETRY))])
async def get_settings(request: Request) -> AlertingSettings:
    async with request.app.state.engine.connect() as conn:
        row = (await conn.execute(text("SELECT auto_anomaly FROM alerting_settings"))).one()
        return AlertingSettings.model_validate(row, from_attributes=True)


@router.put("/alerting-settings")
async def set_settings(
    body: AlertingSettings,
    request: Request,
    actor: Annotated[UUID, ADMIN],
) -> AlertingSettings:
    async with request.app.state.engine.begin() as conn:
        before = (
            await conn.execute(text("SELECT auto_anomaly FROM alerting_settings FOR UPDATE"))
        ).scalar_one()
        await conn.execute(
            text("UPDATE alerting_settings SET auto_anomaly = :auto_anomaly"), body.model_dump()
        )
        await record(
            conn,
            actor_id=actor,
            action="alerting_settings.update",
            target_type="alerting_settings",
            target_id="auto_anomaly",
            detail={"from": str(before), "to": str(body.auto_anomaly)},
        )
    return body


class ThresholdProposal(BaseModel):
    id: UUID
    rule_id: UUID
    rule: str
    comparator: Comparator
    current: float  # the rule's threshold now, for comparison
    threshold: float
    basis: str
    recommender: str
    proposed_at: datetime


RECOMMENDER: Recommender = Statistical()
PROPOSAL_HISTORY = timedelta(hours=24)
PROPOSALS = (
    "SELECT p.id, p.rule_id, r.name AS rule, r.comparator, r.threshold AS current, "
    "p.threshold, p.basis, p.recommender, p.proposed_at FROM threshold_proposals p "
    "JOIN alert_rules r ON r.id = p.rule_id WHERE p.state = 'pending' AND r.deleted_at IS NULL"
)
DECIDED = {"approve": "approved", "reject": "rejected"}


@router.get("/threshold-proposals", dependencies=[ADMIN])
async def list_proposals(request: Request) -> list[ThresholdProposal]:
    async with request.app.state.engine.connect() as conn:
        rows = await conn.execute(text(f"{PROPOSALS} ORDER BY r.name"))
        return [ThresholdProposal.model_validate(r, from_attributes=True) for r in rows]


@router.post("/alert-rules/{rule_id}/proposals", status_code=status.HTTP_201_CREATED)
async def propose_threshold(
    rule_id: UUID, request: Request, actor: Annotated[UUID, ADMIN]
) -> ThresholdProposal:
    """Ask the recommender for a threshold; it waits as a proposal until an Admin decides."""
    async with request.app.state.engine.begin() as conn:
        rule = (
            await conn.execute(
                text("SELECT * FROM alert_rules WHERE id = :id AND deleted_at IS NULL"),
                {"id": rule_id},
            )
        ).first()
        if rule is None:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "No such rule")
        if rule.kind != "threshold":
            raise HTTPException(status.HTTP_409_CONFLICT, "Anomaly rules have no threshold")
        history = await conn.execute(
            text(
                "SELECT value FROM metric_samples WHERE service_id = :service "
                "AND metric = :metric AND time > :since"
            ),
            {
                "service": rule.service_id,
                "metric": rule.metric,
                "since": datetime.now(UTC) - PROPOSAL_HISTORY,
            },
        )
        proposal = RECOMMENDER.propose(Comparator(rule.comparator), history.scalars().all())
        if proposal is None:
            raise HTTPException(
                status.HTTP_422_UNPROCESSABLE_CONTENT,
                "Not enough varied history in the last 24 hours to propose a threshold",
            )
        proposal_id = (
            await conn.execute(
                text(
                    "INSERT INTO threshold_proposals (rule_id, threshold, basis, recommender) "
                    "VALUES (:rule, :threshold, :basis, :recommender) "
                    "ON CONFLICT (rule_id) WHERE state = 'pending' DO UPDATE SET "
                    "threshold = excluded.threshold, basis = excluded.basis, "
                    "recommender = excluded.recommender, proposed_at = now() RETURNING id"
                ),
                {
                    "rule": rule_id,
                    "threshold": proposal.threshold,
                    "basis": proposal.basis,
                    "recommender": RECOMMENDER.name,
                },
            )
        ).scalar_one()
        await record(
            conn,
            actor_id=actor,
            action="threshold_proposal.create",
            target_type="alert_rule",
            target_id=str(rule_id),
            detail={"threshold": str(proposal.threshold), "basis": proposal.basis},
        )
        row = (await conn.execute(text(f"{PROPOSALS} AND p.id = :id"), {"id": proposal_id})).one()
        return ThresholdProposal.model_validate(row, from_attributes=True)


@router.post("/threshold-proposals/{proposal_id}/{decision}")
async def decide_proposal(
    proposal_id: UUID,
    decision: Literal["approve", "reject"],
    request: Request,
    actor: Annotated[UUID, ADMIN],
) -> dict[str, str]:
    """Approving applies the proposed threshold to its rule; rejecting leaves the rule as it is."""
    async with request.app.state.engine.begin() as conn:
        pending = (
            await conn.execute(
                text(f"{PROPOSALS} AND p.id = :id FOR UPDATE OF p, r"), {"id": proposal_id}
            )
        ).first()
        if pending is None:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "No waiting proposal with that id")
        if decision == "approve":
            await conn.execute(
                text("UPDATE alert_rules SET threshold = :threshold WHERE id = :rule"),
                {"threshold": pending.threshold, "rule": pending.rule_id},
            )
        await conn.execute(
            text(
                "UPDATE threshold_proposals SET state = :state, decided_by = :actor, "
                "decided_at = now() WHERE id = :id"
            ),
            {"state": DECIDED[decision], "actor": actor, "id": proposal_id},
        )
        await record(
            conn,
            actor_id=actor,
            action=f"threshold_proposal.{decision}",
            target_type="alert_rule",
            target_id=str(pending.rule_id),
            detail={"from": str(pending.current), "to": str(pending.threshold)},
        )
    return {"id": str(proposal_id)}
