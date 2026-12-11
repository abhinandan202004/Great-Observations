"""Trace search and one trace's spans, from the ``spans`` hypertable that OTLP fills (O5)."""

from datetime import UTC, datetime, timedelta
from typing import Annotated, Any
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Path, Query, Request, status
from pydantic import AwareDatetime, BaseModel
from sqlalchemy import text

from infrawatch_api import access
from infrawatch_api.access import require
from infrawatch_api.query import refuse
from infrawatch_api.telemetry import LogLine
from infrawatch_core.policy import Capability, allows

router = APIRouter(tags=["traces"])
VIEWER = Depends(require(Capability.VIEW_TELEMETRY))

MAX_RANGE = timedelta(days=7)  # spans are kept a week
MAX_TRACE_LOGS = 500
# A trace's spans start close together; this bounds the chunks read when summarising one.
TRACE_SLACK = timedelta(hours=1)

TraceId = Annotated[str, Path(pattern=r"^[0-9a-f]{32}$")]


def window(since: datetime, until: datetime | None) -> tuple[datetime, datetime]:
    """The range, ending now unless given, and at most as long as spans are kept."""
    end = until or datetime.now(UTC)
    if since >= end:
        raise refuse("The range must start before it ends")
    if end - since > MAX_RANGE:
        raise refuse("Spans are kept for 7 days; choose a shorter range")
    return since, end


class TraceSummary(BaseModel):
    trace_id: str
    start: AwareDatetime
    duration_ms: float
    spans: int
    errors: bool
    service: str  # the root span's, or the earliest span's when the root is missing
    operation: str
    services: list[str]


@router.get("/traces", dependencies=[VIEWER])
async def search_traces(
    request: Request,
    since: AwareDatetime,
    until: AwareDatetime | None = None,
    service: str | None = None,
    operation: Annotated[str | None, Query(max_length=200)] = None,
    min_ms: Annotated[float | None, Query(ge=0)] = None,
    errors: bool = False,
    limit: Annotated[int, Query(ge=1, le=100)] = 50,
) -> list[TraceSummary]:
    """The newest traces with a span that matches, each summarised over all its spans."""
    start, end = window(since, until)
    clauses = ["s.start_time >= :since", "s.start_time <= :until"]
    params: dict[str, Any] = {"since": start, "until": end, "limit": limit}
    if service:
        clauses.append("v.name = :service")
        params["service"] = service
    if operation:
        clauses.append("s.name = :operation")
        params["operation"] = operation
    if min_ms is not None:
        clauses.append("s.duration_ns >= :min_ns")
        params["min_ns"] = int(min_ms * 1_000_000)
    if errors:
        clauses.append("s.status = 'error'")
    hits = " AND ".join(clauses)
    async with request.app.state.engine.connect() as conn:
        rows = await conn.execute(
            text(
                # The clauses are fixed fragments; every value is a bound parameter.
                "WITH hits AS (SELECT s.trace_id, max(s.start_time) AS at"  # noqa: S608
                " FROM spans s JOIN services v ON v.id = s.service_id"
                f" WHERE {hits} GROUP BY s.trace_id ORDER BY at DESC LIMIT :limit)"
                " SELECT h.trace_id, min(s.start_time) AS start,"
                " max(extract(epoch FROM s.start_time) * 1000 + s.duration_ns / 1e6)"
                "   - min(extract(epoch FROM s.start_time) * 1000) AS duration_ms,"
                " count(*) AS spans, bool_or(s.status = 'error') AS errors,"
                " (array_agg(v.name ORDER BY s.parent_span_id IS NOT NULL, s.start_time))[1]"
                "   AS service,"
                " (array_agg(s.name ORDER BY s.parent_span_id IS NOT NULL, s.start_time))[1]"
                "   AS operation,"
                " array_agg(DISTINCT v.name) AS services"
                " FROM hits h JOIN spans s ON s.trace_id = h.trace_id"
                " AND s.start_time BETWEEN :low AND :high"
                " JOIN services v ON v.id = s.service_id"
                " GROUP BY h.trace_id ORDER BY start DESC"
            ),
            {**params, "low": start - TRACE_SLACK, "high": end + TRACE_SLACK},
        )
        return [
            TraceSummary(**{**row._mapping, "duration_ms": float(row.duration_ms)}) for row in rows
        ]


class Span(BaseModel):
    span_id: str
    parent_span_id: str | None
    service: str
    name: str
    kind: str
    start: AwareDatetime
    duration_ms: float
    status: str
    status_message: str | None
    attrs: dict[str, Any]
    events: list[dict[str, Any]]


class Trace(BaseModel):
    trace_id: str
    spans: list[Span]  # oldest first
    logs: list[LogLine] | None  # None when the caller's role may not read logs


@router.get("/traces/{trace_id}")
async def get_trace(trace_id: TraceId, request: Request, user: Annotated[UUID, VIEWER]) -> Trace:
    """Every span of one trace, and the log lines that name it."""
    async with request.app.state.engine.connect() as conn:
        rows = await conn.execute(
            text(
                "SELECT s.span_id, s.parent_span_id, v.name AS service, s.name, s.kind,"
                " s.start_time AS start, s.duration_ns / 1e6 AS duration_ms, s.status,"
                " s.status_message, s.attrs, s.events"
                " FROM spans s JOIN services v ON v.id = s.service_id"
                " WHERE s.trace_id = :trace ORDER BY s.start_time, s.span_id"
            ),
            {"trace": trace_id},
        )
        spans = [Span(**{**r._mapping, "duration_ms": float(r.duration_ms)}) for r in rows]
        if not spans:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "No spans for that trace")
        logs = None
        if allows(await access.load_roles(request, user), Capability.VIEW_INCIDENT_DETAIL):
            lines = await conn.execute(
                text(
                    "SELECT l.id, l.time, s.name AS service, l.level, l.message,"
                    " l.correlation_id, l.attrs, l.trace_id, l.span_id"
                    " FROM log_entries l JOIN services s ON s.id = l.service_id"
                    " WHERE l.trace_id = :trace ORDER BY l.time LIMIT :limit"
                ),
                {"trace": trace_id, "limit": MAX_TRACE_LOGS},
            )
            logs = [LogLine(**line._mapping) for line in lines]
    return Trace(trace_id=trace_id, spans=spans, logs=logs)
