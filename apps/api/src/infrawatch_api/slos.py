"""Service level objectives (O7): a target share of good events over a rolling window.

The worker counts each SLO's good and total events per minute into ``slo_minutes``; every figure
here is read from those counts. Each SLO owns one alert rule of kind ``slo`` that fires while
its error budget burns too fast, so its drafts, pages and silences work as for any rule. The rule
is created, changed and retired with its SLO, never on its own.
"""

from datetime import timedelta
from typing import Annotated, Any, Literal
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Request, status
from pydantic import BaseModel, Field
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncConnection

from infrawatch_api.access import require
from infrawatch_api.audit import change, record
from infrawatch_api.telemetry import MetricPoint
from infrawatch_core.lifecycle import Severity
from infrawatch_core.policy import Capability
from infrawatch_core.slo import LONGEST, attainment, budget_left, burn, burn_ratios

router = APIRouter(tags=["slos"])
VIEWER = Depends(require(Capability.VIEW_TELEMETRY))
ADMIN = Depends(require(Capability.MANAGE_USERS_TEAMS_RULES))
BURN_METRIC = "error budget burn"
# Fields that decide what is counted: changing one recounts the SLO from the raw data.
COUNTED = ("kind", "service_id", "operation", "latency_ms", "check_id")

SELECT = (
    "SELECT o.id, o.name, s.name AS service, o.service_id, o.kind, o.operation, o.latency_ms, "
    "o.check_id, c.name AS check, CAST(o.target AS float) AS target, o.window_days, "
    "r.id AS rule_id, coalesce(r.enabled, false) AS alert, coalesce(r.severity, 'P2') AS severity "
    "FROM slos o JOIN services s ON s.id = o.service_id "
    "LEFT JOIN uptime_checks c ON c.id = o.check_id "
    "LEFT JOIN alert_rules r ON r.slo_id = o.id AND r.deleted_at IS NULL"
)


class SloIn(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    service: str = Field(min_length=1, max_length=100)
    kind: Literal["availability", "latency", "uptime"]
    operation: str | None = Field(default=None, max_length=200)  # one operation, or all
    latency_ms: int | None = Field(default=None, ge=1, le=600_000)
    check_id: UUID | None = None
    target: float = Field(ge=50, lt=100)
    window_days: Literal[7, 28, 30] = 28
    alert: bool = True  # page when the budget burns too fast
    severity: Severity = Severity.P2


class Slo(SloIn):
    id: UUID
    check: str | None
    rule_id: UUID | None
    objective: str  # the promise, in words
    events: int  # in the window
    attainment: float | None  # percent good in the window; None before any events
    budget_left: float  # percent of the error budget not spent; below 0 once overspent
    burn_1h: float  # how fast the budget burned over the last hour; 1 spends it over the window
    state: str  # Healthy, Burning fast, Budget spent or No events yet


class SloDetail(Slo):
    attainment_hourly: list[MetricPoint]  # percent good per hour
    budget_hourly: list[MetricPoint]  # percent of the budget left, from the window's start


def objective(slo: Any) -> str:
    """What the SLO promises, as people say it."""
    what = {
        "availability": f"{slo.operation or 'all'} requests succeed",
        "latency": f"{slo.operation or 'all'} requests are answered within {slo.latency_ms} ms",
        "uptime": f"probes of {slo.check} succeed",
    }[slo.kind]
    return f"{slo.target:g}% of {what}, over {slo.window_days} days"


def state(events: int, left: float, ratio: float) -> str:
    if events == 0:
        return "No events yet"
    if left <= 0:
        return "Budget spent"
    if ratio > 1:
        return "Burning fast"
    return "Healthy"


async def _figures(conn: AsyncConnection, row: Any) -> dict[str, Any]:
    now = await conn.scalar(text("SELECT date_trunc('minute', now())"))
    window = await conn.execute(
        text(
            "SELECT CAST(coalesce(sum(good), 0) AS bigint) AS good, "
            "CAST(coalesce(sum(total), 0) AS bigint) AS total, "
            "CAST(coalesce(sum(good) FILTER (WHERE minute >= :hour), 0) AS bigint) AS hour_good, "
            "CAST(coalesce(sum(total) FILTER (WHERE minute >= :hour), 0) AS bigint) AS hour_total "
            "FROM slo_minutes WHERE slo_id = :id AND minute >= :start"
        ),
        {
            "id": row.id,
            "start": now - timedelta(days=row.window_days),
            "hour": now - timedelta(hours=1),
        },
    )
    sums = window.one()
    recent = await conn.execute(
        text("SELECT minute, good, total FROM slo_minutes WHERE slo_id = :id AND minute >= :from"),
        {"id": row.id, "from": now - timedelta(minutes=LONGEST)},
    )
    ratio = burn_ratios([tuple(r) for r in recent], row.target, now, now)[0][1]
    achieved = attainment(sums.good, sums.total)
    left = budget_left(achieved, row.target)
    return {
        **row._mapping,
        "objective": objective(row),
        "events": sums.total,
        "attainment": round(100 * achieved, 3) if sums.total else None,
        "budget_left": round(100 * left, 2),
        "burn_1h": round(burn(sums.hour_good, sums.hour_total, row.target), 2),
        "state": state(sums.total, left, ratio),
    }


async def _row(conn: AsyncConnection, slo_id: UUID, lock: bool = False) -> Any:
    locking = " FOR UPDATE OF o" if lock else ""
    row = (await conn.execute(text(f"{SELECT} WHERE o.id = :id{locking}"), {"id": slo_id})).first()
    if row is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "No such SLO.")
    return row


async def _resolve(conn: AsyncConnection, body: SloIn) -> dict[str, Any]:
    """The body as columns, after the checks the database would make less kindly."""
    if body.kind == "latency" and body.latency_ms is None:
        raise HTTPException(
            status.HTTP_422_UNPROCESSABLE_CONTENT, "A latency SLO needs its time limit in ms."
        )
    if body.kind == "uptime" and body.check_id is None:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, "An uptime SLO needs a check.")
    service_id = await conn.scalar(
        text("SELECT id FROM services WHERE name = :name"), {"name": body.service}
    )
    if service_id is None:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, "No such service.")
    if body.kind == "uptime":
        check_service = await conn.scalar(
            text("SELECT service_id FROM uptime_checks WHERE id = :id"), {"id": body.check_id}
        )
        if check_service != service_id:
            raise HTTPException(
                status.HTTP_422_UNPROCESSABLE_CONTENT, "No such uptime check on this service."
            )
    return {
        "name": body.name,
        "service_id": service_id,
        "kind": body.kind,
        "operation": (body.operation or "").strip() or None if body.kind != "uptime" else None,
        "latency_ms": body.latency_ms if body.kind == "latency" else None,
        "check_id": body.check_id if body.kind == "uptime" else None,
        "target": body.target,
        "window_days": body.window_days,
    }


def _conflict() -> HTTPException:
    return HTTPException(
        status.HTTP_409_CONFLICT, "Another SLO, or another alert rule, already has this name."
    )


def _fields(slo: Any) -> dict[str, Any] | None:
    """An SLO as its form fields, for the audit's before and after."""
    if slo is None:
        return None
    if isinstance(slo, SloIn):
        return slo.model_dump()
    return {field: getattr(slo, field) for field in SloIn.model_fields}


async def _audit(
    conn: AsyncConnection, actor: UUID, action: str, slo_id: UUID, before: Any, after: Any
) -> None:
    name = (after or before).name
    await record(
        conn,
        actor_id=actor,
        action=action,
        target_type="slo",
        target_id=str(slo_id),
        detail={"name": name, **change(_fields(before), _fields(after))},
    )


@router.get("/slos", dependencies=[VIEWER])
async def list_slos(request: Request) -> list[Slo]:
    async with request.app.state.engine.connect() as conn:
        rows = (await conn.execute(text(f"{SELECT} ORDER BY s.name, o.name"))).all()
        return [Slo.model_validate(await _figures(conn, row)) for row in rows]


@router.get("/slos/{slo_id}", dependencies=[VIEWER])
async def get_slo(slo_id: UUID, request: Request) -> SloDetail:
    async with request.app.state.engine.connect() as conn:
        row = await _row(conn, slo_id)
        hours = await conn.execute(
            text(
                "SELECT time_bucket(INTERVAL '1 hour', minute) AS hour, "
                "CAST(sum(good) AS bigint) AS good, CAST(sum(total) AS bigint) AS total "
                "FROM slo_minutes WHERE slo_id = :id "
                "AND minute >= now() - make_interval(days => :days) GROUP BY 1 ORDER BY 1"
            ),
            {"id": slo_id, "days": row.window_days},
        )
        hourly, budget = [], []
        good_so_far = total_so_far = 0
        for hour in hours:
            good_so_far += hour.good
            total_so_far += hour.total
            if hour.total:
                hourly.append(MetricPoint(time=hour.hour, value=100 * hour.good / hour.total))
            spent = attainment(good_so_far, total_so_far)
            budget.append(MetricPoint(time=hour.hour, value=100 * budget_left(spent, row.target)))
        return SloDetail.model_validate(
            {**await _figures(conn, row), "attainment_hourly": hourly, "budget_hourly": budget}
        )


@router.post("/slos", status_code=status.HTTP_201_CREATED)
async def add_slo(body: SloIn, request: Request, actor: Annotated[UUID, ADMIN]) -> Slo:
    async with request.app.state.engine.begin() as conn:
        values = await _resolve(conn, body)
        try:
            slo_id = await conn.scalar(
                text(
                    "INSERT INTO slos (name, service_id, kind, operation, latency_ms, check_id, "
                    "target, window_days) VALUES (:name, :service_id, :kind, :operation, "
                    ":latency_ms, :check_id, :target, :window_days) RETURNING id"
                ),
                values,
            )
            await conn.execute(
                text(
                    "INSERT INTO alert_rules (name, service_id, metric, comparator, threshold, "
                    "duration_seconds, severity, enabled, kind, slo_id) VALUES (:name, :service, "
                    ":metric, 'above', NULL, 0, :severity, :alert, 'slo', :slo)"
                ),
                {
                    "name": f"{body.name} budget burn",
                    "service": values["service_id"],
                    "metric": BURN_METRIC,
                    "severity": body.severity,
                    "alert": body.alert,
                    "slo": slo_id,
                },
            )
        except IntegrityError as error:
            raise _conflict() from error
        await _audit(conn, actor, "slo.create", slo_id, None, body)
        return Slo.model_validate(await _figures(conn, await _row(conn, slo_id)))


@router.put("/slos/{slo_id}")
async def change_slo(
    slo_id: UUID, body: SloIn, request: Request, actor: Annotated[UUID, ADMIN]
) -> Slo:
    async with request.app.state.engine.begin() as conn:
        before = await _row(conn, slo_id, lock=True)
        values = await _resolve(conn, body)
        try:
            await conn.execute(
                text(
                    "UPDATE slos SET name = :name, service_id = :service_id, kind = :kind, "
                    "operation = :operation, latency_ms = :latency_ms, check_id = :check_id, "
                    "target = :target, window_days = :window_days WHERE id = :id"
                ),
                {**values, "id": slo_id},
            )
            await conn.execute(
                text(
                    "UPDATE alert_rules SET name = :name, service_id = :service, "
                    "severity = :severity, enabled = :alert WHERE slo_id = :slo "
                    "AND deleted_at IS NULL"
                ),
                {
                    "name": f"{body.name} budget burn",
                    "service": values["service_id"],
                    "severity": body.severity,
                    "alert": body.alert,
                    "slo": slo_id,
                },
            )
        except IntegrityError as error:
            raise _conflict() from error
        if any(getattr(before, field) != values[field] for field in COUNTED):
            # The old counts measured something else; the worker recounts from the raw data.
            await conn.execute(text("DELETE FROM slo_minutes WHERE slo_id = :id"), {"id": slo_id})
        await _audit(conn, actor, "slo.update", slo_id, before, body)
        return Slo.model_validate(await _figures(conn, await _row(conn, slo_id)))


@router.delete("/slos/{slo_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_slo(slo_id: UUID, request: Request, actor: Annotated[UUID, ADMIN]) -> None:
    """Its burn rule is retired, not removed, because past alerts name it."""
    async with request.app.state.engine.begin() as conn:
        before = await _row(conn, slo_id, lock=True)
        await conn.execute(
            text(
                "UPDATE alert_rules SET deleted_at = now(), enabled = false "
                "WHERE slo_id = :id AND deleted_at IS NULL"
            ),
            {"id": slo_id},
        )
        await conn.execute(text("DELETE FROM slos WHERE id = :id"), {"id": slo_id})
        await _audit(conn, actor, "slo.delete", slo_id, before, None)
