"""Log search for the logs explorer (O4).

Lines filtered by time, service, level, attributes and text, paged by a ``(time, id)`` keyset
cursor in either direction: ``before`` pages back, ``after`` tails. The volume histogram and
the facets take the same filters, so every part of the page describes the same lines.
"""

import json
import math
from collections import defaultdict
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Annotated, Any
from uuid import UUID

from fastapi import APIRouter, Depends, Query, Request
from pydantic import AwareDatetime, BaseModel
from sqlalchemy import text

from infrawatch_api.access import require
from infrawatch_api.query import QuerySeries, matches, refuse
from infrawatch_api.telemetry import Level, LogLine, MetricPoint
from infrawatch_core.policy import Capability

router = APIRouter(tags=["logs"])
READER = Depends(require(Capability.VIEW_INCIDENT_DETAIL))

TARGET_BUCKETS = 60
FACET_SAMPLE = 10_000
TOP_VALUES = 10
TOP_KEYS = 20

Cursor = tuple[datetime, UUID]


@dataclass(frozen=True)
class Filters:
    since: datetime
    until: datetime | None
    services: list[str]
    levels: list[str]
    q: str | None
    match: dict[str, str]


def filters(
    since: AwareDatetime,
    until: AwareDatetime | None = None,
    service: Annotated[list[str] | None, Query()] = None,
    level: Annotated[list[Level] | None, Query()] = None,
    q: Annotated[str | None, Query(max_length=200)] = None,
    match: Annotated[list[str] | None, Query()] = None,
) -> Filters:
    if until is not None and until <= since:
        raise refuse("The range must start before it ends")
    return Filters(
        since=since,
        until=until,
        services=[s for s in service or [] if s],
        levels=list(level or []),
        q=(q or "").strip() or None,
        match=matches(match or []),
    )


Filtered = Annotated[Filters, Depends(filters)]


def parse_cursor(value: str) -> Cursor:
    """``<iso time>,<uuid>``: the line a page starts after."""
    at, sep, line = value.rpartition(",")
    try:
        if not sep:
            raise ValueError
        time = datetime.fromisoformat(at)
        if time.tzinfo is None:
            raise ValueError
        return time, UUID(line)
    except ValueError:
        raise refuse(f"A cursor is <time with zone>,<line id>, not {value!r}") from None


def where(f: Filters) -> tuple[str, dict[str, Any]]:
    """The WHERE clause for these filters, built per request so each index can be used."""
    clauses = ["l.time >= :since"]
    params: dict[str, Any] = {"since": f.since}
    if f.until is not None:
        clauses.append("l.time <= :until")
        params["until"] = f.until
    if f.services:
        clauses.append("s.name = ANY(CAST(:services AS text[]))")
        params["services"] = f.services
    if f.levels:
        clauses.append("l.level = ANY(CAST(:levels AS text[]))")
        params["levels"] = f.levels
    if f.match:
        clauses.append("l.attrs @> CAST(:match AS jsonb)")
        params["match"] = json.dumps(f.match)
    if f.q:
        clauses.append(
            "(l.correlation_id = :q OR l.trace_id = :q"
            " OR to_tsvector('english', l.message) @@ websearch_to_tsquery('english', :q))"
        )
        params["q"] = f.q
    return " AND ".join(clauses), params


CURSOR = "(CAST(:cursor_time AS timestamptz), CAST(:cursor_id AS uuid))"
FROM = " FROM log_entries l JOIN services s ON s.id = l.service_id WHERE "


@router.get("/logs", dependencies=[READER])
async def search_logs(
    request: Request,
    f: Filtered,
    before: str | None = None,
    after: str | None = None,
    limit: Annotated[int, Query(ge=1, le=1000)] = 200,
) -> list[LogLine]:
    """Matching lines, newest first. ``q`` matches words in the message, a correlation id or a
    trace id. ``before`` pages back from a line; ``after`` gives only lines newer than one.

    shortcut: ``after`` follows (time, id), so a line that arrives late with an older time is
    only found by a fresh search; track ingest order if tailing must catch those too.
    """
    if before and after:
        raise refuse("Page with before or after, not both")
    clause, params = where(f)
    order = "DESC"
    if before:
        clause += " AND (l.time, l.id) < " + CURSOR
        params["cursor_time"], params["cursor_id"] = parse_cursor(before)
    if after:
        # Oldest first, so a burst larger than the limit is read in order over later polls.
        clause += " AND (l.time, l.id) > " + CURSOR
        params["cursor_time"], params["cursor_id"] = parse_cursor(after)
        order = "ASC"
    async with request.app.state.engine.connect() as conn:
        rows = await conn.execute(
            text(
                "SELECT l.id, l.time, s.name AS service, l.level, l.message, l.correlation_id,"
                " l.attrs, l.trace_id, l.span_id"
                f"{FROM}{clause} ORDER BY l.time {order}, l.id {order} LIMIT :limit"
            ),
            {**params, "limit": limit},
        )
        lines = [LogLine(**row._mapping) for row in rows]
    return lines[::-1] if after else lines


def bucket_seconds(since: datetime, until: datetime) -> int:
    """Whole seconds per bar, for about ``TARGET_BUCKETS`` bars."""
    return max(1, math.ceil((until - since).total_seconds() / TARGET_BUCKETS))


@router.get("/logs/histogram", dependencies=[READER])
async def log_histogram(request: Request, f: Filtered) -> list[QuerySeries]:
    """Lines per time bucket, one series per level, labelled ``{"level": ...}``."""
    clause, params = where(f)
    step = bucket_seconds(f.since, f.until or datetime.now(UTC))
    async with request.app.state.engine.connect() as conn:
        rows = await conn.execute(
            text(
                "SELECT time_bucket(make_interval(secs => :step), l.time) AS bucket, l.level,"
                f" count(*) AS lines{FROM}{clause} GROUP BY 1, 2 ORDER BY 1"
            ),
            {**params, "step": float(step)},
        )
        by_level: dict[str, list[MetricPoint]] = defaultdict(list)
        for row in rows:
            by_level[row.level].append(MetricPoint(time=row.bucket, value=row.lines))
    return [QuerySeries(labels={"level": lvl}, points=pts) for lvl, pts in by_level.items()]


class Count(BaseModel):
    value: str
    count: int


class Facets(BaseModel):
    sampled: int  # lines counted; FACET_SAMPLE means the newest lines only
    service: list[Count]
    level: list[Count]
    attrs: dict[str, list[Count]]


def top(counts: dict[str, int], n: int = TOP_VALUES) -> list[Count]:
    ranked = sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))[:n]
    return [Count(value=value, count=count) for value, count in ranked]


@router.get("/logs/facets", dependencies=[READER])
async def log_facets(request: Request, f: Filtered) -> Facets:
    """The commonest services, levels and attribute values among the matching lines.

    shortcut: counts come from the newest ``FACET_SAMPLE`` lines, so wide ranges are sampled;
    keep a facet rollup if exact counts over long ranges are needed.
    """
    clause, params = where(f)
    async with request.app.state.engine.connect() as conn:
        rows = await conn.execute(
            text(
                # The clause is fixed fragments from where(); every value is a bound parameter.
                "WITH sample AS (SELECT s.name AS service, l.level, l.attrs"  # noqa: S608
                f"{FROM}{clause} ORDER BY l.time DESC LIMIT :sample)"
                " SELECT 'service' AS facet, NULL AS key, service AS value, count(*) AS n"
                " FROM sample GROUP BY service"
                " UNION ALL SELECT 'level', NULL, level, count(*) FROM sample GROUP BY level"
                " UNION ALL SELECT 'attr', a.key, a.value, count(*)"
                " FROM sample, jsonb_each_text(sample.attrs) a GROUP BY a.key, a.value"
            ),
            {**params, "sample": FACET_SAMPLE},
        )
        facets: dict[str, dict[str, int]] = {"service": {}, "level": {}}
        attrs: dict[str, dict[str, int]] = defaultdict(dict)
        for row in rows:
            if row.facet == "attr":
                attrs[row.key][row.value] = row.n
            else:
                facets[row.facet][row.value] = row.n
    sampled = sum(facets["level"].values())
    keys = sorted(attrs, key=lambda k: (-sum(attrs[k].values()), k))[:TOP_KEYS]
    return Facets(
        sampled=sampled,
        service=top(facets["service"]),
        level=top(facets["level"]),
        attrs={key: top(attrs[key]) for key in keys},
    )
