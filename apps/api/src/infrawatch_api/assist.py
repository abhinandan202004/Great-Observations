"""AI drafts on request, stakeholder updates, and AI threshold proposals (M13, G6.6, G2.5).

Asking queues a request; the worker answers it (ADR 0025), so a slow or failed model never holds
up a page. A draft is only ever shown to the person who asked: the runbook draft fills their form
and is saved only through the usual Submit; the update draft is sent only when Comms or an
Incident Commander presses Send, to every Business stakeholder with the involved teams in CC.
A threshold proposal joins the existing queue and changes nothing until an Admin approves it.
"""

import json
from datetime import datetime
from typing import Annotated, Any, Literal
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Request, status
from pydantic import BaseModel, Field
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncConnection

from infrawatch_api.access import load_roles, require
from infrawatch_api.audit import record
from infrawatch_api.auth import current_user_id
from infrawatch_api.events import publish
from infrawatch_api.incidents import lock_incident
from infrawatch_api.notifications import QUEUE
from infrawatch_api.runbooks import suggested_timeline
from infrawatch_core.lifecycle import Status
from infrawatch_core.policy import Capability, Relation, allows, permits

router = APIRouter(tags=["ai"])
DETAIL = Depends(require(Capability.VIEW_INCIDENT_DETAIL))
STATUS = Depends(require(Capability.VIEW_INCIDENT_STATUS))
ADMIN = Depends(require(Capability.MANAGE_USERS_TEAMS_RULES))
USER = Depends(current_user_id)

Kind = Literal["runbook", "update"]
KINDS = {"runbook": "runbook_draft", "update": "update_draft"}

ASK = text(
    "INSERT INTO ai_requests (kind, incident_id, rule_id, requested_by, input) "
    "VALUES (:kind, :incident, :rule, :by, CAST(:input AS jsonb)) RETURNING id"
)


State = Literal["none", "pending", "ready", "unavailable"]


class Asked(BaseModel):
    """A request's state: waiting for the worker, answered with a draft, or failed."""

    state: State
    id: UUID | None = None
    provider: str | None = None
    model: str | None = None
    requested_at: datetime | None = None
    output: dict[str, Any] | None = None  # the draft's fields, or the proposal's
    error: str | None = None


def _asked(row: Any) -> Asked:
    if row is None:
        return Asked(state="none")
    state: State = "pending" if row.answered_at is None else "unavailable" if row.error else "ready"
    return Asked(
        state=state,
        id=row.id,
        provider=row.provider,
        model=row.model,
        requested_at=row.requested_at,
        output=row.output,
        error=row.error,
    )


async def _may_draft(
    request: Request, conn: AsyncConnection, incident_id: UUID, actor: UUID, kind: Kind
) -> None:
    """The runbook draft is for its writers once Resolved; the update for Comms and the IC."""
    roles = await load_roles(request, actor)
    current, relation = await lock_incident(conn, incident_id, actor)
    if kind == "update":
        if not (allows(roles, Capability.DRAFT_COMMS) or allows(roles, Capability.APPROVE_COMMS)):
            raise HTTPException(
                status.HTTP_403_FORBIDDEN, "Only Comms or an Incident Commander may draft updates"
            )
        return
    if not permits(roles, Capability.WRITE_RUNBOOK, Relation(resolver=relation.team_member)):
        raise HTTPException(
            status.HTTP_403_FORBIDDEN,
            "Only an engineer on a team working this incident may write its runbook",
        )
    if current is not Status.RESOLVED:
        raise HTTPException(status.HTTP_409_CONFLICT, "A runbook is written once it is Resolved")


async def _facts(conn: AsyncConnection, incident_id: UUID, kind: Kind) -> dict[str, Any]:
    """What the draft is written from. An update gets no notes, attachments or analysis: those
    may hold log lines and guesses, and stakeholders see status and impact only (G8.5)."""
    incident = (
        await conn.execute(
            text(
                "SELECT i.number, i.title, s.name AS service, i.severity, i.status, i.impact, "
                "i.description, i.raised_at FROM incidents i "
                "JOIN services s ON s.id = i.service_id WHERE i.id = :id"
            ),
            {"id": incident_id},
        )
    ).one()
    facts: dict[str, Any] = {
        **incident._asdict(),
        "raised_at": incident.raised_at.isoformat(),
        "timeline": await suggested_timeline(conn, incident_id),
    }
    if kind == "update":
        return facts
    attached = (
        await conn.execute(
            text(
                "SELECT kind, title, data ->> 'text' AS note FROM attachments "
                "WHERE incident_id = :id ORDER BY created_at"
            ),
            {"id": incident_id},
        )
    ).all()
    facts["notes"] = [a.note for a in attached if a.kind in ("note", "link") and a.note]
    facts["attached"] = [a.title for a in attached]
    # In shadow mode the analysis is hidden from everyone but Admins, so drafts leave it out.
    live = await conn.scalar(text("SELECT mode = 'live' FROM ai_settings"))
    output = await conn.scalar(
        text(
            "SELECT output FROM predictions WHERE incident_id = :id AND kind = 'rca' "
            "AND output IS NOT NULL ORDER BY created_at DESC LIMIT 1"
        ),
        {"id": incident_id},
    )
    facts["causes"] = output["causes"] if live and output else []
    return facts


@router.post("/incidents/{incident_id}/drafts/{kind}", status_code=status.HTTP_202_ACCEPTED)
async def ask_for_draft(
    incident_id: UUID, kind: Kind, request: Request, actor: Annotated[UUID, USER]
) -> Asked:
    """Queue a draft; the worker answers within seconds and the incident page hears of it."""
    async with request.app.state.engine.begin() as conn:
        await _may_draft(request, conn, incident_id, actor, kind)
        facts = await _facts(conn, incident_id, kind)
        asked = await conn.scalar(
            ASK,
            {
                "kind": KINDS[kind],
                "incident": incident_id,
                "rule": None,
                "by": actor,
                "input": json.dumps(facts),
            },
        )
        await record(
            conn,
            actor_id=actor,
            action="ai_request.create",
            target_type="incident",
            target_id=str(incident_id),
            detail={"kind": KINDS[kind], "request": str(asked)},
        )
    return Asked(state="pending", id=asked)


@router.get("/incidents/{incident_id}/drafts/{kind}", dependencies=[DETAIL])
async def my_draft(
    incident_id: UUID, kind: Kind, request: Request, actor: Annotated[UUID, USER]
) -> Asked:
    """The latest draft of this kind that this person asked for: drafts are not shared."""
    async with request.app.state.engine.connect() as conn:
        row = (
            await conn.execute(
                text(
                    "SELECT * FROM ai_requests WHERE incident_id = :id AND kind = :kind "
                    "AND requested_by = :me ORDER BY requested_at DESC LIMIT 1"
                ),
                {"id": incident_id, "kind": KINDS[kind], "me": actor},
            )
        ).first()
    return _asked(row)


class UpdateIn(BaseModel):
    subject: str = Field(min_length=1, max_length=150)
    body: str = Field(min_length=1, max_length=5000)
    draft_id: UUID | None = None  # the AI draft it started from, if any


class UpdateOut(BaseModel):
    id: UUID
    subject: str
    body: str
    sent_by: str
    sent_at: datetime
    from_draft: bool


UPDATES = (
    "SELECT su.id, su.subject, su.body, u.display_name AS sent_by, su.sent_at, "
    "su.draft_id IS NOT NULL AS from_draft FROM stakeholder_updates su "
    "JOIN users u ON u.id = su.sent_by"
)


@router.post("/incidents/{incident_id}/stakeholder-updates", status_code=status.HTTP_201_CREATED)
async def send_update(
    incident_id: UUID, body: UpdateIn, request: Request, actor: Annotated[UUID, USER]
) -> UpdateOut:
    """Send an update, as written by the person pressing Send, through the outbox (G6.6)."""
    async with request.app.state.engine.begin() as conn:
        await _may_draft(request, conn, incident_id, actor, "update")
        stakeholders = (
            await conn.scalars(
                text(
                    "SELECT DISTINCT u.email FROM users u JOIN user_roles r ON r.user_id = u.id "
                    "WHERE r.role = 'stakeholder' ORDER BY u.email"
                )
            )
        ).all()
        teams = (
            await conn.scalars(
                text(
                    "SELECT DISTINCT t.group_email FROM team_tasks tt JOIN teams t "
                    "ON t.id = tt.team_id WHERE tt.incident_id = :id ORDER BY t.group_email"
                ),
                {"id": incident_id},
            )
        ).all()
        to, cc = (list(stakeholders), list(teams)) if stakeholders else (list(teams), [])
        if not to:
            raise HTTPException(
                status.HTTP_409_CONFLICT, "There is no stakeholder or team address to send to"
            )
        if body.draft_id is not None and not await conn.scalar(
            text(
                "SELECT EXISTS (SELECT 1 FROM ai_requests WHERE id = :draft "
                "AND incident_id = :id AND kind = 'update_draft')"
            ),
            {"draft": body.draft_id, "id": incident_id},
        ):
            raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, "No such draft")
        sent = await conn.scalar(
            text(
                "INSERT INTO stakeholder_updates (incident_id, subject, body, draft_id, sent_by) "
                "VALUES (:id, :subject, :body, :draft, :by) RETURNING id"
            ),
            {
                "id": incident_id,
                "subject": body.subject,
                "body": body.body,
                "draft": body.draft_id,
                "by": actor,
            },
        )
        await conn.execute(
            text(QUEUE),
            {
                "key": f"stakeholder.update:{sent}",
                "kind": "stakeholder.update",
                "incident": incident_id,
                "to": to,
                "cc": cc,
                "subject": f"[InfraWatch] {body.subject}",
                "body": body.body,
            },
        )
        await record(
            conn,
            actor_id=actor,
            action="stakeholder_update.send",
            target_type="incident",
            target_id=str(incident_id),
            detail={
                "update": str(sent),
                "subject": body.subject,
                "recipients": str(len(to) + len(cc)),
                "from_draft": str(body.draft_id is not None),
            },
        )
        await publish(conn, incident_id, "stakeholder_update")
        row = (await conn.execute(text(f"{UPDATES} WHERE su.id = :id"), {"id": sent})).one()
    return UpdateOut.model_validate(row, from_attributes=True)


@router.get("/incidents/{incident_id}/stakeholder-updates", dependencies=[STATUS])
async def list_updates(incident_id: UUID, request: Request) -> list[UpdateOut]:
    """What stakeholders were told, newest first; it holds no logs, so the status view sees it."""
    async with request.app.state.engine.connect() as conn:
        rows = await conn.execute(
            text(f"{UPDATES} WHERE su.incident_id = :id ORDER BY su.sent_at DESC"),
            {"id": incident_id},
        )
        return [UpdateOut.model_validate(r, from_attributes=True) for r in rows]


@router.post("/alert-rules/{rule_id}/proposals/ai", status_code=status.HTTP_202_ACCEPTED)
async def ask_for_threshold(
    rule_id: UUID, request: Request, actor: Annotated[UUID, ADMIN]
) -> Asked:
    """Queue an AI threshold proposal; like any proposal it waits for an Admin's approval."""
    async with request.app.state.engine.begin() as conn:
        kind = await conn.scalar(
            text("SELECT kind FROM alert_rules WHERE id = :id AND deleted_at IS NULL"),
            {"id": rule_id},
        )
        if kind is None:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "No such rule")
        if kind != "threshold":
            raise HTTPException(status.HTTP_409_CONFLICT, "Anomaly rules have no threshold")
        asked = await conn.scalar(
            ASK,
            {"kind": "threshold", "incident": None, "rule": rule_id, "by": actor, "input": "{}"},
        )
        await record(
            conn,
            actor_id=actor,
            action="ai_request.create",
            target_type="alert_rule",
            target_id=str(rule_id),
            detail={"kind": "threshold", "request": str(asked)},
        )
    return Asked(state="pending", id=asked)


@router.get("/alert-rules/{rule_id}/proposals/ai", dependencies=[ADMIN])
async def latest_threshold_request(rule_id: UUID, request: Request) -> Asked:
    """The rule's latest AI request: waiting, its proposal, or why there is none."""
    async with request.app.state.engine.connect() as conn:
        row = (
            await conn.execute(
                text(
                    "SELECT * FROM ai_requests WHERE rule_id = :id "
                    "ORDER BY requested_at DESC LIMIT 1"
                ),
                {"id": rule_id},
            )
        ).first()
    return _asked(row)
