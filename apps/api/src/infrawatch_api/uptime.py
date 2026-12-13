"""Uptime checks (O7): URLs the worker probes on a schedule.

Only Admins manage checks. A check may watch an internal service, so private addresses are
allowed; link-local and cloud metadata addresses are not. Each probe is stored as the metric
samples ``uptime_up`` and ``uptime_response_ms`` labelled ``check.name``; the uptime figures here
are read from their minute rollup.
"""

from datetime import datetime
from typing import Annotated, Literal
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Request, status
from pydantic import BaseModel, Field
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncConnection

from infrawatch_api.access import require
from infrawatch_api.audit import change, record
from infrawatch_core.policy import Capability
from infrawatch_core.uptime import probe_url_problem

router = APIRouter(tags=["uptime"])
VIEWER = Depends(require(Capability.VIEW_TELEMETRY))
ADMIN = Depends(require(Capability.MANAGE_USERS_TEAMS_RULES))

# Share of probes that were up, as a percentage, over the last :span.
UPTIME = (
    "(SELECT round(CAST(100 * sum(m.sum) / nullif(sum(m.count), 0) AS numeric), 3) "
    "FROM metrics_1m m WHERE m.service_id = c.service_id AND m.metric = 'uptime_up' "
    "AND m.attrs = jsonb_build_object('check.name', c.name) "
    "AND m.bucket >= now() - INTERVAL '{span}')"
)
SELECT = (  # the spans are fixed here, never input
    "SELECT c.id, c.name, s.name AS service, c.url, c.expected_status, c.body_contains, "  # noqa: S608
    "c.interval_seconds, c.timeout_seconds, c.enabled, c.last_checked_at, c.last_up, "
    "c.last_status, c.last_ms, c.last_error, "
    f"{UPTIME.format(span='1 day')} AS uptime_24h, {UPTIME.format(span='7 days')} AS uptime_7d "
    "FROM uptime_checks c JOIN services s ON s.id = c.service_id"
)


class UptimeCheckIn(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    service: str = Field(min_length=1, max_length=100)
    url: str = Field(min_length=1, max_length=2000)
    expected_status: str = Field(default="2xx", pattern=r"^([23]xx|[1-5]\d\d)$")
    body_contains: str | None = Field(default=None, max_length=200)
    interval_seconds: Literal[30, 60, 300] = 60
    timeout_seconds: int = Field(default=10, ge=1, le=30)
    enabled: bool = True


FIELDS = set(UptimeCheckIn.model_fields)  # what an Admin sets, and so what the audit records


class UptimeCheck(UptimeCheckIn):
    id: UUID
    last_checked_at: datetime | None
    last_up: bool | None  # None until the first probe
    last_status: int | None
    last_ms: float | None
    last_error: str | None
    uptime_24h: float | None  # percent of probes up; None before any were rolled up
    uptime_7d: float | None


async def _one(conn: AsyncConnection, check_id: UUID) -> UptimeCheck:
    row = (await conn.execute(text(f"{SELECT} WHERE c.id = :id"), {"id": check_id})).first()
    if row is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "No such uptime check.")
    return UptimeCheck.model_validate(row, from_attributes=True)


async def _save(
    conn: AsyncConnection, body: UptimeCheckIn, actor: UUID, check_id: UUID | None
) -> UUID:
    problem = probe_url_problem(body.url)
    if problem:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, problem)
    service_id = await conn.scalar(
        text("SELECT id FROM services WHERE name = :name"), {"name": body.service}
    )
    if service_id is None:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, "No such service.")
    # The stored check, for the audit's before; it also answers 404 for an unknown id.
    before = None if check_id is None else (await _one(conn, check_id)).model_dump(include=FIELDS)
    values = {
        **body.model_dump(exclude={"service"}),
        "body_contains": body.body_contains or None,
        "service_id": service_id,
        "id": check_id,
    }
    try:
        if check_id is None:
            saved = await conn.scalar(
                text(
                    "INSERT INTO uptime_checks (name, service_id, url, expected_status, "
                    "body_contains, interval_seconds, timeout_seconds, enabled) VALUES (:name, "
                    ":service_id, :url, :expected_status, :body_contains, :interval_seconds, "
                    ":timeout_seconds, :enabled) RETURNING id"
                ),
                values,
            )
        else:
            # A changed check is probed again at once, so its last result is never stale long.
            saved = await conn.scalar(
                text(
                    "UPDATE uptime_checks SET name = :name, service_id = :service_id, url = :url, "
                    "expected_status = :expected_status, body_contains = :body_contains, "
                    "interval_seconds = :interval_seconds, timeout_seconds = :timeout_seconds, "
                    "enabled = :enabled, last_checked_at = NULL WHERE id = :id RETURNING id"
                ),
                values,
            )
    except IntegrityError as error:
        raise HTTPException(
            status.HTTP_409_CONFLICT, "Another uptime check already has this name."
        ) from error
    if saved is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "No such uptime check.")
    await record(
        conn,
        actor_id=actor,
        action="uptime_check.create" if check_id is None else "uptime_check.update",
        target_type="uptime_check",
        target_id=str(saved),
        detail={"name": body.name, **change(before, body.model_dump())},
    )
    return UUID(str(saved))


@router.get("/uptime-checks", dependencies=[VIEWER])
async def list_checks(request: Request) -> list[UptimeCheck]:
    async with request.app.state.engine.connect() as conn:
        rows = await conn.execute(text(f"{SELECT} ORDER BY s.name, c.name"))
        return [UptimeCheck.model_validate(r, from_attributes=True) for r in rows]


@router.post("/uptime-checks", status_code=status.HTTP_201_CREATED)
async def add_check(
    body: UptimeCheckIn, request: Request, actor: Annotated[UUID, ADMIN]
) -> UptimeCheck:
    async with request.app.state.engine.begin() as conn:
        return await _one(conn, await _save(conn, body, actor, None))


@router.put("/uptime-checks/{check_id}")
async def change_check(
    check_id: UUID, body: UptimeCheckIn, request: Request, actor: Annotated[UUID, ADMIN]
) -> UptimeCheck:
    async with request.app.state.engine.begin() as conn:
        return await _one(conn, await _save(conn, body, actor, check_id))


@router.delete("/uptime-checks/{check_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_check(check_id: UUID, request: Request, actor: Annotated[UUID, ADMIN]) -> None:
    """Its past samples stay in the metrics, as any series does."""
    async with request.app.state.engine.begin() as conn:
        if await conn.scalar(text("SELECT 1 FROM slos WHERE check_id = :id"), {"id": check_id}):
            raise HTTPException(
                status.HTTP_409_CONFLICT, "An SLO uses this check; delete it first."
            )
        before = (await _one(conn, check_id)).model_dump(include=FIELDS)
        await conn.execute(text("DELETE FROM uptime_checks WHERE id = :id"), {"id": check_id})
        await record(
            conn,
            actor_id=actor,
            action="uptime_check.delete",
            target_type="uptime_check",
            target_id=str(check_id),
            detail={"name": before["name"], **change(before, None)},
        )
