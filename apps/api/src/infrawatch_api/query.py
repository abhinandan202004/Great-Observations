"""Metric queries for the explorer and dashboards.

Any metric of a service, filtered by labels, grouped by one label, aggregated per time step,
optionally as a per-second rate. The step picks the source: raw samples below a minute, the
``metrics_1m`` rollup below an hour, ``metrics_1h`` above (ADR 0019).
"""

import json
import math
from collections import defaultdict
from datetime import UTC, datetime, timedelta
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
from pydantic import AwareDatetime, BaseModel
from sqlalchemy import text

from infrawatch_api.access import require
from infrawatch_api.telemetry import MetricPoint, service_id
from infrawatch_core.policy import Capability

router = APIRouter(tags=["query"])
VIEWER = Depends(require(Capability.VIEW_TELEMETRY))

Agg = Literal["avg", "min", "max", "sum", "count", "p95"]
Source = Literal["raw", "1m", "1h"]
TARGET_POINTS = 300
MAX_POINTS = 2000
MAX_SERIES = 50
MAX_MATCHES = 10
MAX_RANGE = timedelta(days=366)
P95_RANGE = timedelta(hours=24)  # a percentile needs raw samples, which stay 30 days
MIN_STEP = 5
LABEL_WINDOW = timedelta(days=1)
MAX_LABEL_VALUES = 100

RESOLUTION: dict[Source, int] = {"raw": 1, "1m": 60, "1h": 3600}
# Per source: its table, its time column, and how each aggregate combines that table's rows.
_ROLLUP = {
    "avg": "sum(sum) / sum(count)",
    "min": "min(min)",
    "max": "max(max)",
    "sum": "sum(sum)",
    "count": "sum(count)",
    "last": "last(last, bucket)",
    "seen": "max(seen)",
}
SOURCES: dict[Source, tuple[str, str, dict[str, str]]] = {
    "raw": (
        "metric_samples",
        "time",
        {
            "avg": "avg(value)",
            "min": "min(value)",
            "max": "max(value)",
            "sum": "sum(value)",
            "count": "count(*)",
            "p95": "percentile_cont(0.95) WITHIN GROUP (ORDER BY value)",
            "last": "last(value, time)",
            "seen": "max(time)",
        },
    ),
    "1m": ("metrics_1m", "bucket", _ROLLUP),
    "1h": ("metrics_1h", "bucket", _ROLLUP),
}
# A rate is worked out per series first; these combine a group's series rates.
OVER_RATES = {
    "avg": "avg(v)",
    "min": "min(v)",
    "max": "max(v)",
    "sum": "sum(v)",
    "count": "count(v)",
    "p95": "percentile_cont(0.95) WITHIN GROUP (ORDER BY v)",
}


class QuerySeries(BaseModel):
    labels: dict[str, str]
    points: list[MetricPoint]


def refuse(reason: str) -> HTTPException:
    return HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, reason)


def plan(start: datetime, end: datetime, step: int | None, agg: Agg) -> tuple[Source, int]:
    """The source to read and the step in seconds, rounded up to that source's resolution."""
    span = (end - start).total_seconds()
    if span <= 0:
        raise refuse("The range must start before it ends")
    if end - start > MAX_RANGE:
        raise refuse("A query covers at most a year")
    if step is None:
        step = max(MIN_STEP, math.ceil(span / TARGET_POINTS))
    source: Source
    if agg == "p95":
        if end - start > P95_RANGE:
            raise refuse("A p95 covers at most 24 hours; use max for longer ranges")
        source = "raw"
    else:
        source = "raw" if step < 60 else "1m" if step < 3600 else "1h"
    resolution = RESOLUTION[source]
    step = max(MIN_STEP, math.ceil(step / resolution) * resolution)
    if span / step > MAX_POINTS:
        raise refuse(f"That step gives more than {MAX_POINTS} points; widen it")
    return source, step


def statement(source: Source, agg: Agg, rate: bool) -> str:
    """Rows of (at, grp, val): bucket start, the group's label (null when ungrouped), value."""
    table, at, combine = SOURCES[source]
    rows = (
        f"FROM {table} WHERE service_id = :sid AND metric = :metric"
        f" AND {at} >= :start AND {at} < :end AND attrs @> CAST(:match AS jsonb)"
    )
    bucket = f"time_bucket(CAST(:step AS integer) * INTERVAL '1 second', {at})"
    if not rate:
        return (
            f"SELECT {bucket} AS at, attrs ->> :key AS grp, CAST({combine[agg]} AS float8) AS val "
            f"{rows} GROUP BY 1, 2 ORDER BY 2, 1"
        )
    # Divides by the time between each bucket's newest samples, so the filling bucket is right.
    # Counter resets make a negative difference; those buckets are dropped, not reported.
    # Table and expressions come only from the fixed maps above; values are bound parameters.
    return (
        f"WITH per AS (SELECT {bucket} AS t, attrs, {combine['last']} AS last,"  # noqa: S608
        f" {combine['seen']} AS seen {rows} GROUP BY 1, 2),"
        " rates AS (SELECT t, attrs, (last - lag(last) OVER w)"
        " / nullif(extract(epoch FROM seen - lag(seen) OVER w), 0) AS v FROM per"
        " WINDOW w AS (PARTITION BY attrs ORDER BY t))"
        f" SELECT t AS at, attrs ->> :key AS grp, CAST({OVER_RATES[agg]} AS float8) AS val"
        " FROM rates"
        " WHERE v >= 0 GROUP BY 1, 2 ORDER BY 2, 1"
    )


def matches(pairs: list[str]) -> dict[str, str]:
    """``key=value`` filters as the jsonb a series' labels must contain."""
    if len(pairs) > MAX_MATCHES:
        raise refuse(f"At most {MAX_MATCHES} label filters")
    found: dict[str, str] = {}
    for pair in pairs:
        key, sep, value = pair.partition("=")
        if not sep or not key.strip():
            raise refuse(f"A filter is key=value, not {pair!r}")
        found[key.strip()] = value.strip()
    return found


@router.get("/query/metrics", dependencies=[VIEWER])
async def query_metrics(
    request: Request,
    service: Annotated[str, Query(min_length=1, max_length=100)],
    metric: Annotated[str, Query(min_length=1, max_length=100)],
    start: Annotated[AwareDatetime, Query(alias="from")],
    end: Annotated[AwareDatetime | None, Query(alias="to")] = None,
    step: Annotated[int | None, Query(ge=1, le=86_400)] = None,
    agg: Agg = "avg",
    rate: bool = False,
    group_by: Annotated[str | None, Query(max_length=100)] = None,
    match: Annotated[list[str] | None, Query()] = None,
) -> list[QuerySeries]:
    """One series per value of ``group_by`` (one series in all without it), oldest point first."""
    end = end or datetime.now(UTC)
    source, step = plan(start, end, step, agg)
    async with request.app.state.engine.connect() as conn:
        params = {
            "sid": await service_id(conn, service),
            "metric": metric,
            "start": start,
            "end": end,
            "step": step,
            "match": json.dumps(matches(match or [])),
            "key": group_by or "",
        }
        rows = (await conn.execute(text(statement(source, agg, rate)), params)).all()
    grouped: dict[str | None, list[MetricPoint]] = defaultdict(list)
    for row in rows:
        if row.val is not None:
            grouped[row.grp].append(MetricPoint(time=row.at, value=row.val))
    if len(grouped) > MAX_SERIES:
        raise refuse(f"That gives more than {MAX_SERIES} series; filter or group by another label")
    return [
        QuerySeries(labels={group_by: g} if group_by and g is not None else {}, points=points)
        for g, points in grouped.items()
    ]


@router.get("/query/labels", dependencies=[VIEWER])
async def query_labels(
    request: Request,
    service: Annotated[str, Query(min_length=1, max_length=100)],
    metric: Annotated[str, Query(min_length=1, max_length=100)],
) -> dict[str, list[str]]:
    """Each label key the metric's series carried in the last day, with its values, sorted."""
    async with request.app.state.engine.connect() as conn:
        found = await conn.scalars(
            text(
                "SELECT DISTINCT attrs FROM metrics_1m WHERE service_id = :sid"
                " AND metric = :metric AND bucket > :since LIMIT 1000"
            ),
            {
                "sid": await service_id(conn, service),
                "metric": metric,
                "since": datetime.now(UTC) - LABEL_WINDOW,
            },
        )
        values: dict[str, set[str]] = defaultdict(set)
        for attrs in found:
            for key, value in attrs.items():
                values[key].add(str(value))
    return {key: sorted(values[key])[:MAX_LABEL_VALUES] for key in sorted(values)}
