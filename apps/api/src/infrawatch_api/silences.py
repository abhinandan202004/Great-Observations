"""Silences: mute the pages of a service's alerts for a while, such as during maintenance.

An alert a silence covers is still made, marked with the silence, so the drafts page shows what
happened; only the Slack, Teams and webhook pages are skipped. Ending a silence early moves its
end to now, so its history stays.
"""

import json
from datetime import datetime, timedelta
from typing import Annotated, Any
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Request, status
from pydantic import AwareDatetime, BaseModel, Field
from sqlalchemy import text

from infrawatch_api.access import require
from infrawatch_api.audit import record
from infrawatch_api.query import matches
from infrawatch_core.policy import Capability

router = APIRouter(tags=["alerting"])
VIEWER = Depends(require(Capability.VIEW_TELEMETRY))
# Production Support and SREs silence during maintenance, without being Admins.
SILENCER = Depends(require(Capability.SILENCE_ALERTS))
LONGEST = timedelta(days=7)

SELECT = (
    "SELECT x.id, s.name AS service, x.rule_id, r.name AS rule, x.match, x.starts_at, "
    "x.ends_at, x.reason, u.display_name AS created_by, x.created_at, "
    "(SELECT count(*) FROM alerts a WHERE a.silence_id = x.id) AS muted FROM silences x "
    "JOIN services s ON s.id = x.service_id LEFT JOIN alert_rules r ON r.id = x.rule_id "
    "JOIN users u ON u.id = x.created_by"
)


class Silence(BaseModel):
    id: UUID
    service: str
    rule_id: UUID | None
    rule: str | None  # None: every rule of the service
    match: dict[str, Any]  # labels a series must carry; empty: every series
    starts_at: datetime
    ends_at: datetime
    reason: str
    created_by: str
    created_at: datetime
    muted: int  # alerts it has kept from paging


class SilenceIn(BaseModel):
    service: str = Field(min_length=1, max_length=100)
    rule_id: UUID | None = None
    match: list[str] = []  # key=value
    starts_at: AwareDatetime | None = None  # now
    ends_at: AwareDatetime
    reason: str = Field(min_length=1, max_length=500)


def window_problem(starts: datetime, ends: datetime, now: datetime) -> str | None:
    if ends <= starts:
        return "A silence must end after it starts."
    if ends <= now:
        return "A silence must end in the future."
    if ends - starts > LONGEST:
        return "A silence lasts at most 7 days."
    return None


@router.get("/silences", dependencies=[VIEWER])
async def list_silences(request: Request) -> list[Silence]:
    """Active and upcoming silences, and those that ended in the last 7 days."""
    async with request.app.state.engine.connect() as conn:
        rows = await conn.execute(
            text(f"{SELECT} WHERE x.ends_at > now() - INTERVAL '7 days' ORDER BY x.ends_at DESC")
        )
        return [Silence.model_validate(r, from_attributes=True) for r in rows]


@router.post("/silences", status_code=status.HTTP_201_CREATED)
async def add_silence(
    body: SilenceIn, request: Request, actor: Annotated[UUID, SILENCER]
) -> Silence:
    labels = matches(body.match)
    async with request.app.state.engine.begin() as conn:
        now = await conn.scalar(text("SELECT now()"))
        starts = body.starts_at or now
        problem = window_problem(starts, body.ends_at, now)
        if problem:
            raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, problem)
        service_id = await conn.scalar(
            text("SELECT id FROM services WHERE name = :name"), {"name": body.service}
        )
        if service_id is None:
            raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, "No such service.")
        if body.rule_id is not None and not await conn.scalar(
            text(
                "SELECT 1 FROM alert_rules WHERE id = :id AND service_id = :service "
                "AND deleted_at IS NULL"
            ),
            {"id": body.rule_id, "service": service_id},
        ):
            raise HTTPException(
                status.HTTP_422_UNPROCESSABLE_CONTENT, "That rule does not watch this service."
            )
        silence_id = await conn.scalar(
            text(
                "INSERT INTO silences (service_id, rule_id, match, starts_at, ends_at, reason, "
                "created_by) VALUES (:service, :rule, CAST(:match AS jsonb), :starts, :ends, "
                ":reason, :actor) RETURNING id"
            ),
            {
                "service": service_id,
                "rule": body.rule_id,
                "match": json.dumps(labels),
                "starts": starts,
                "ends": body.ends_at,
                "reason": body.reason,
                "actor": actor,
            },
        )
        await record(
            conn,
            actor_id=actor,
            action="silence.create",
            target_type="silence",
            target_id=str(silence_id),
            detail={
                "service": body.service,
                "rule_id": str(body.rule_id or "every rule"),
                "match": json.dumps(labels),
                "starts_at": starts.isoformat(),
                "ends_at": body.ends_at.isoformat(),
                "reason": body.reason,
            },
        )
        row = (await conn.execute(text(f"{SELECT} WHERE x.id = :id"), {"id": silence_id})).one()
        return Silence.model_validate(row, from_attributes=True)


@router.post("/silences/{silence_id}/expire")
async def expire_silence(
    silence_id: UUID, request: Request, actor: Annotated[UUID, SILENCER]
) -> Silence:
    """End a silence now. One that has not started yet ends before it begins."""
    async with request.app.state.engine.begin() as conn:
        ended = await conn.scalar(
            text(
                "UPDATE silences SET ends_at = now(), "
                "starts_at = least(starts_at, now() - INTERVAL '1 second') "
                "WHERE id = :id AND ends_at > now() RETURNING id"
            ),
            {"id": silence_id},
        )
        if ended is None:
            exists = await conn.scalar(
                text("SELECT 1 FROM silences WHERE id = :id"), {"id": silence_id}
            )
            if not exists:
                raise HTTPException(status.HTTP_404_NOT_FOUND, "No such silence.")
            raise HTTPException(status.HTTP_409_CONFLICT, "That silence has already ended.")
        await record(
            conn,
            actor_id=actor,
            action="silence.expire",
            target_type="silence",
            target_id=str(silence_id),
        )
        row = (await conn.execute(text(f"{SELECT} WHERE x.id = :id"), {"id": silence_id})).one()
        return Silence.model_validate(row, from_attributes=True)
