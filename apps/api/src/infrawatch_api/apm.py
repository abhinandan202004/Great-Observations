"""Service performance from spans (O5): rate, errors and duration per service and operation,
a latency heatmap, and the service map drawn from which spans call which.

Every figure counts server spans, the requests a service answered. They are read from the raw
``spans`` hypertable over the range asked (at most the week spans are kept).
shortcut: no span rollup; add a per-minute continuous aggregate when wide ranges get slow.
"""

from datetime import datetime
from typing import Any, Literal

from fastapi import APIRouter, Depends, HTTPException, Request, status
from pydantic import AwareDatetime, BaseModel
from sqlalchemy import text

from infrawatch_api.access import require
from infrawatch_api.logs import bucket_seconds
from infrawatch_api.telemetry import MetricPoint
from infrawatch_api.traces import TRACE_SLACK, window
from infrawatch_core.policy import Capability

router = APIRouter(tags=["apm"])
VIEWER = Depends(require(Capability.VIEW_TELEMETRY))

APDEX_MS = 500  # T: satisfied at or under T, tolerating at or under 4T
# Upper edges of the heatmap's duration bands, in ms; the last band holds everything slower.
BANDS_MS = [1, 2, 5, 10, 20, 50, 100, 200, 500, 1000, 2000, 5000, 10000]
MS = 1_000_000


class Figures(BaseModel):
    name: str
    requests: int
    rate: float  # requests per second over the range
    error_percent: float
    p50_ms: float
    p95_ms: float
    p99_ms: float
    apdex: float


def apdex(satisfied: int, tolerating: int, total: int) -> float:
    """(satisfied + tolerating / 2) / total, 1 when there were no requests to disappoint."""
    return round((satisfied + tolerating / 2) / total, 3) if total else 1.0


def figures(row: Any, seconds: float) -> Figures:
    """One group's row of counts and percentiles (in ns) as the figures people read."""
    p50, p95, p99 = (float(p) / MS for p in row.pct)
    return Figures(
        name=row.name,
        requests=row.requests,
        rate=round(row.requests / seconds, 3),
        error_percent=round(100 * row.errors / row.requests, 2),
        p50_ms=round(p50, 2),
        p95_ms=round(p95, 2),
        p99_ms=round(p99, 2),
        apdex=apdex(row.satisfied, row.tolerating, row.requests),
    )


# Per group of server spans in the range: counts, percentiles and the Apdex counts.
FIGURES = (
    "count(*) AS requests, count(*) FILTER (WHERE s.status = 'error') AS errors,"
    " percentile_cont(ARRAY[0.5, 0.95, 0.99]) WITHIN GROUP (ORDER BY s.duration_ns) AS pct,"
    " count(*) FILTER (WHERE s.duration_ns <= CAST(:t AS bigint)) AS satisfied,"
    " count(*) FILTER (WHERE s.duration_ns > CAST(:t AS bigint)"
    " AND s.duration_ns <= 4 * CAST(:t AS bigint)) AS tolerating"
    " FROM spans s JOIN services v ON v.id = s.service_id"
    " WHERE s.kind = 'server' AND s.start_time >= :since AND s.start_time < :until"
)


def _range(since: datetime, until: datetime | None) -> tuple[dict[str, Any], float]:
    start, end = window(since, until)
    return {"since": start, "until": end, "t": APDEX_MS * MS}, (end - start).total_seconds()


@router.get("/apm/services", dependencies=[VIEWER])
async def services(
    request: Request, since: AwareDatetime, until: AwareDatetime | None = None
) -> list[Figures]:
    """Every service that answered requests in the range, busiest first."""
    params, seconds = _range(since, until)
    async with request.app.state.engine.connect() as conn:
        rows = await conn.execute(
            text(f"SELECT v.name, {FIGURES} GROUP BY v.name ORDER BY requests DESC"),
            params,
        )
        return [figures(row, seconds) for row in rows]


class Cell(BaseModel):
    time: AwareDatetime
    band: int  # 0 is under bands[0] ms; k is bands[k-1] up to bands[k]; len(bands) is slower
    count: int


class ServiceDetail(BaseModel):
    service: Figures
    operations: list[Figures]
    step_seconds: int
    rate: list[MetricPoint]  # requests per second, per step
    errors: list[MetricPoint]  # error percentage, per step
    p95: list[MetricPoint]  # ms, per step
    bands: list[int]
    heatmap: list[Cell]


@router.get("/apm/services/{service}", dependencies=[VIEWER])
async def service_detail(
    service: str, request: Request, since: AwareDatetime, until: AwareDatetime | None = None
) -> ServiceDetail:
    """One service: its figures, each operation's, how they moved, and its latency heatmap."""
    params, seconds = _range(since, until)
    params |= {"service": service, "bands": [b * MS for b in BANDS_MS]}
    step = bucket_seconds(params["since"], params["until"])
    params["step"] = float(step)
    mine = f"{FIGURES} AND v.name = :service"
    async with request.app.state.engine.connect() as conn:
        rows = (await conn.execute(text(f"SELECT v.name, {mine} GROUP BY v.name"), params)).all()
        if not rows:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "No requests to that service then")
        operations = await conn.execute(
            text(f"SELECT s.name, {mine} GROUP BY s.name ORDER BY requests DESC"), params
        )
        steps = await conn.execute(
            text(
                "SELECT time_bucket(make_interval(secs => :step), s.start_time) AS at, v.name,"
                f" {mine} GROUP BY at, v.name ORDER BY at"
            ),
            params,
        )
        cells = await conn.execute(
            text(
                "SELECT time_bucket(make_interval(secs => :step), s.start_time) AS at,"
                " width_bucket(s.duration_ns, CAST(:bands AS bigint[])) AS band,"
                " count(*) AS n FROM spans s JOIN services v ON v.id = s.service_id"
                " WHERE s.kind = 'server' AND s.start_time >= :since AND s.start_time < :until"
                " AND v.name = :service GROUP BY at, band ORDER BY at, band"
            ),
            params,
        )
        per_step = [(row.at, figures(row, step)) for row in steps]
        return ServiceDetail(
            service=figures(rows[0], seconds),
            operations=[figures(row, seconds) for row in operations],
            step_seconds=step,
            rate=[MetricPoint(time=at, value=f.rate) for at, f in per_step],
            errors=[MetricPoint(time=at, value=f.error_percent) for at, f in per_step],
            p95=[MetricPoint(time=at, value=f.p95_ms) for at, f in per_step],
            bands=BANDS_MS,
            heatmap=[Cell(time=c.at, band=c.band, count=c.n) for c in cells],
        )


class Node(BaseModel):
    name: str
    kind: Literal["service", "database"]
    rate: float
    error_percent: float


class Edge(BaseModel):
    source: str
    target: str
    rate: float  # calls per second
    error_percent: float


class ServiceMap(BaseModel):
    nodes: list[Node]
    edges: list[Edge]


def build_map(
    services: list[Figures], calls: list[tuple[str, str, bool, int, int]], seconds: float
) -> ServiceMap:
    """Nodes for the services and for the databases they call; an edge per caller and callee.
    ``calls`` holds (caller, callee, callee is a database, calls, failed calls)."""
    edges = [
        Edge(
            source=source,
            target=target,
            rate=round(n / seconds, 3),
            error_percent=round(100 * failed / n, 2),
        )
        for source, target, _, n, failed in calls
    ]
    databases: dict[str, list[int]] = {}
    for _, target, is_db, n, failed in calls:
        if is_db:
            seen = databases.setdefault(target, [0, 0])
            seen[0] += n
            seen[1] += failed
    nodes = [
        Node(name=s.name, kind="service", rate=s.rate, error_percent=s.error_percent)
        for s in services
    ] + [
        Node(
            name=name,
            kind="database",
            rate=round(n / seconds, 3),
            error_percent=round(100 * failed / n, 2),
        )
        for name, (n, failed) in sorted(databases.items())
    ]
    return ServiceMap(nodes=nodes, edges=edges)


@router.get("/apm/map", dependencies=[VIEWER])
async def service_map(
    request: Request, since: AwareDatetime, until: AwareDatetime | None = None
) -> ServiceMap:
    """Who calls whom: a client span whose child server span is in another service, or a
    client span naming a ``db.system``."""
    params, seconds = _range(since, until)
    params |= {"low": params["since"] - TRACE_SLACK, "high": params["until"] + TRACE_SLACK}
    async with request.app.state.engine.connect() as conn:
        found = [
            figures(row, seconds)
            for row in await conn.execute(
                text(f"SELECT v.name, {FIGURES} GROUP BY v.name ORDER BY v.name"), params
            )
        ]
        calls = await conn.execute(
            text(
                "SELECT cv.name AS source, sv.name AS target, false AS is_db, count(*) AS n,"
                " count(*) FILTER (WHERE s.status = 'error') AS failed"
                " FROM spans c JOIN spans s ON s.trace_id = c.trace_id"
                " AND s.parent_span_id = c.span_id AND s.start_time BETWEEN :low AND :high"
                " JOIN services cv ON cv.id = c.service_id JOIN services sv ON sv.id = s.service_id"
                " WHERE c.kind = 'client' AND c.start_time >= :since AND c.start_time < :until"
                " AND s.service_id <> c.service_id GROUP BY 1, 2"
                " UNION ALL"
                " SELECT cv.name, c.attrs->>'db.system', true, count(*),"
                " count(*) FILTER (WHERE c.status = 'error')"
                " FROM spans c JOIN services cv ON cv.id = c.service_id"
                " WHERE c.kind = 'client' AND c.attrs ? 'db.system'"
                " AND c.start_time >= :since AND c.start_time < :until GROUP BY 1, 2"
            ),
            params,
        )
        return build_map(found, [tuple(row) for row in calls], seconds)
