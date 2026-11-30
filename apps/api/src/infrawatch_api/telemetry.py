"""Telemetry ingest and query endpoints."""

import hashlib
import hmac
import json
import math
from collections.abc import Mapping
from datetime import UTC, datetime, timedelta
from typing import Annotated, Any, Literal
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import AwareDatetime, BaseModel, Field, StringConstraints, ValidationError
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncConnection, AsyncEngine

from infrawatch_api import access
from infrawatch_api.access import require
from infrawatch_core.policy import Capability, allows

router = APIRouter(tags=["telemetry"])

MAX_QUERY_POINTS = 2000
MAX_CHANGE_MARKERS = 500

Level = Literal["debug", "info", "warning", "error"]

HOST = "host.name"
MAX_ATTRS = 32
MAX_KEY = 100
MAX_VALUE = 500

Key = Annotated[str, StringConstraints(min_length=1, max_length=MAX_KEY)]
Value = Annotated[str, StringConstraints(max_length=MAX_VALUE)]
Attrs = Annotated[dict[Key, Value], Field(max_length=MAX_ATTRS)]


class MetricSample(BaseModel):
    time: AwareDatetime
    metric: str = Field(min_length=1, max_length=100)
    value: float = Field(allow_inf_nan=False)
    attrs: Attrs = {}


class MetricBatch(BaseModel):
    service: str
    samples: list[MetricSample] = Field(min_length=1, max_length=1000)
    attrs: Attrs = {}  # resource attributes: the host's inventory, and host.name for the series


class LogEntry(BaseModel):
    id: UUID
    time: AwareDatetime
    level: Level
    message: str = Field(min_length=1, max_length=2000)
    correlation_id: str | None = Field(default=None, max_length=100)
    attrs: Attrs = {}


class LogBatch(BaseModel):
    service: str
    entries: list[LogEntry] = Field(min_length=1, max_length=1000)
    attrs: Attrs = {}


class ChangeEvent(BaseModel):
    id: UUID
    time: AwareDatetime
    service: str
    kind: Literal["deploy", "config", "feature_flag"]
    summary: str = Field(min_length=1, max_length=500)


class IngestResult(BaseModel):
    accepted: int


class MetricPoint(BaseModel):
    time: AwareDatetime
    value: float


class ChangeMarker(BaseModel):
    time: AwareDatetime
    kind: str
    summary: str


class LogLine(BaseModel):
    id: UUID
    time: AwareDatetime
    service: str
    level: str
    message: str
    correlation_id: str | None


bearer = HTTPBearer(auto_error=False)


def require_ingest_key(
    request: Request,
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer)],
) -> None:
    # shortcut: any valid key may write for any service;
    # bind keys to services when M3 adds key management.
    keys: tuple[str, ...] = request.app.state.ingest_keys
    token = credentials.credentials if credentials else ""
    if not any(hmac.compare_digest(token.encode(), key.encode()) for key in keys):
        raise HTTPException(
            status.HTTP_401_UNAUTHORIZED,
            "Missing or invalid ingest API key.",
            headers={"WWW-Authenticate": "Bearer"},
        )


async def service_id(conn: AsyncConnection, name: str, *, register: bool = False) -> object:
    """The service's id. ``register`` files an unknown name under the Unassigned team."""
    if register:
        await conn.execute(
            text(
                "INSERT INTO services (name, team_id, description) SELECT :name, id, "
                "'Registered by its first OpenTelemetry data' FROM teams WHERE name = 'Unassigned' "
                "ON CONFLICT (name) DO NOTHING"
            ),
            {"name": name},
        )
    found = await conn.scalar(text("SELECT id FROM services WHERE name = :name"), {"name": name})
    if found is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, f"Unknown service: {name}")
    return found


def bounded(attrs: Mapping[str, Any]) -> dict[str, Any]:
    """Attributes fit to store: scalar values, at most 32 keys, long text cut short."""
    kept: dict[str, Any] = {}
    for key in sorted(attrs):
        value = attrs[key]
        if len(kept) == MAX_ATTRS or not 0 < len(key) <= MAX_KEY or value is None:
            continue
        if isinstance(value, float) and not math.isfinite(value):
            continue
        if not isinstance(value, str | int | float | bool):
            value = json.dumps(value)
        kept[key] = value[:MAX_VALUE] if isinstance(value, str) else value
    return kept


def series_attrs(resource: Mapping[str, Any], own: Mapping[str, Any]) -> str:
    """A point's series labels as JSON: its own attributes plus the host it came from."""
    host = {HOST: resource[HOST]} if resource.get(HOST) else {}
    return json.dumps(bounded({**own, **host}))


async def touch_host(conn: AsyncConnection, resource: Mapping[str, Any]) -> None:
    """Record that the host in ``resource`` is reporting, merging its inventory attributes."""
    if not resource.get(HOST):
        return
    inventory = {k: v for k, v in resource.items() if k != "service.name"}
    await conn.execute(
        text(
            "INSERT INTO hosts (name, attrs, first_seen, last_seen) "
            "VALUES (:name, CAST(:attrs AS jsonb), now(), now()) ON CONFLICT (name) "
            "DO UPDATE SET attrs = hosts.attrs || excluded.attrs, last_seen = now()"
        ),
        {"name": str(resource[HOST])[:MAX_VALUE], "attrs": json.dumps(bounded(inventory))},
    )


async def store_samples(conn: AsyncConnection, rows: list[dict[str, Any]]) -> None:
    """Rows of time, service_id, metric, value and attrs (JSON); resends store nothing twice."""
    if rows:
        await conn.execute(
            text(
                "INSERT INTO metric_samples (time, service_id, metric, value, attrs) "
                "VALUES (:time, :service_id, :metric, :value, CAST(:attrs AS jsonb)) "
                "ON CONFLICT DO NOTHING"
            ),
            rows,
        )


async def store_logs(conn: AsyncConnection, rows: list[dict[str, Any]]) -> None:
    if rows:
        await conn.execute(
            text(
                "INSERT INTO log_entries (id, time, service_id, level, message, correlation_id, "
                "attrs, trace_id, span_id) VALUES (:id, :time, :service_id, :level, :message, "
                ":correlation_id, CAST(:attrs AS jsonb), :trace_id, :span_id) "
                "ON CONFLICT DO NOTHING"
            ),
            rows,
        )


@router.post("/ingest/metrics", dependencies=[Depends(require_ingest_key)])
async def ingest_metrics(batch: MetricBatch, request: Request) -> IngestResult:
    # shortcut: ingest routes are not audited (high-volume machine traffic, not human actions)
    engine: AsyncEngine = request.app.state.engine
    async with engine.begin() as conn:
        sid = await service_id(conn, batch.service)
        await touch_host(conn, batch.attrs)
        await store_samples(
            conn,
            [
                {
                    "service_id": sid,
                    **s.model_dump(exclude={"attrs"}),
                    "attrs": series_attrs(batch.attrs, s.attrs),
                }
                for s in batch.samples
            ],
        )
    return IngestResult(accepted=len(batch.samples))


@router.post("/ingest/logs", dependencies=[Depends(require_ingest_key)])
async def ingest_logs(batch: LogBatch, request: Request) -> IngestResult:
    engine: AsyncEngine = request.app.state.engine
    async with engine.begin() as conn:
        sid = await service_id(conn, batch.service)
        await touch_host(conn, batch.attrs)
        await store_logs(
            conn,
            [
                {
                    "service_id": sid,
                    **e.model_dump(exclude={"attrs"}),
                    "attrs": series_attrs(batch.attrs, e.attrs),
                    "trace_id": None,
                    "span_id": None,
                }
                for e in batch.entries
            ],
        )
    return IngestResult(accepted=len(batch.entries))


@router.post("/ingest/changes")
async def ingest_change(request: Request) -> IngestResult:
    """Change-event webhook for CI/CD and configuration systems.

    The sender signs the exact request body with HMAC-SHA256 and the shared secret, and
    sends ``X-Signature-256: sha256=<hex digest>``. The signature is checked before the
    body is parsed. A replayed request is harmless: the event id is the primary key.
    """
    secret: str = request.app.state.change_webhook_secret
    body = await request.body()
    expected = "sha256=" + hmac.new(secret.encode(), body, hashlib.sha256).hexdigest()
    given = request.headers.get("X-Signature-256", "")
    if not secret or not hmac.compare_digest(given.encode(), expected.encode()):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Missing or invalid signature.")
    try:
        event = ChangeEvent.model_validate_json(body)
    except ValidationError as error:
        raise HTTPException(422, str(error)) from error

    engine: AsyncEngine = request.app.state.engine
    async with engine.begin() as conn:
        sid = await service_id(conn, event.service)
        await conn.execute(
            text(
                "INSERT INTO change_events (id, time, service_id, kind, summary) "
                "VALUES (:id, :time, :service_id, :kind, :summary) ON CONFLICT DO NOTHING"
            ),
            {"service_id": sid, **event.model_dump(exclude={"service"})},
        )
    return IngestResult(accepted=1)


# The read endpoints below are unauthenticated until M3 puts them behind login
# (phase-1-plan, M2 decisions).
@router.get("/services", dependencies=[Depends(require(Capability.VIEW_TELEMETRY))])
async def service_names(request: Request) -> list[str]:
    engine: AsyncEngine = request.app.state.engine
    async with engine.connect() as conn:
        return list(await conn.scalars(text("SELECT name FROM services ORDER BY name")))


@router.get(
    "/services/{service}/metrics", dependencies=[Depends(require(Capability.VIEW_TELEMETRY))]
)
async def metric_names(service: str, since: AwareDatetime, request: Request) -> list[str]:
    """Names of the metrics the service has reported since ``since``."""
    engine: AsyncEngine = request.app.state.engine
    async with engine.connect() as conn:
        sid = await service_id(conn, service)
        names = await conn.scalars(
            text(
                "SELECT DISTINCT metric FROM metric_samples"
                " WHERE service_id = :sid AND time >= :since ORDER BY metric"
            ),
            {"sid": sid, "since": since},
        )
        return list(names)


@router.get(
    "/services/{service}/changes", dependencies=[Depends(require(Capability.VIEW_TELEMETRY))]
)
async def change_markers(
    service: str, since: AwareDatetime, request: Request
) -> list[ChangeMarker]:
    """Deploy, config and feature-flag events since ``since``, oldest first (newest 500)."""
    engine: AsyncEngine = request.app.state.engine
    async with engine.connect() as conn:
        sid = await service_id(conn, service)
        rows = await conn.execute(
            text(
                "SELECT time, kind, summary FROM ("
                "  SELECT time, kind, summary FROM change_events"
                "  WHERE service_id = :sid AND time >= :since"
                "  ORDER BY time DESC LIMIT :limit"
                ") newest ORDER BY time"
            ),
            {"sid": sid, "since": since, "limit": MAX_CHANGE_MARKERS},
        )
        return [ChangeMarker(time=r.time, kind=r.kind, summary=r.summary) for r in rows]


@router.get("/logs", dependencies=[Depends(require(Capability.VIEW_INCIDENT_DETAIL))])
async def search_logs(
    request: Request,
    since: AwareDatetime,
    until: AwareDatetime | None = None,
    service: str | None = None,
    level: Level | None = None,
    q: Annotated[str | None, Query(max_length=200)] = None,
    limit: Annotated[int, Query(ge=1, le=1000)] = 200,
) -> list[LogLine]:
    """Log entries, newest first. ``q`` matches words in the message, or a correlation id.

    shortcut: one fixed query whose optional filters are skipped when null, so the
    planner cannot always use the level and full-text indexes; build the WHERE clause
    per request if searches over long time ranges become slow.
    """
    engine: AsyncEngine = request.app.state.engine
    async with engine.connect() as conn:
        rows = await conn.execute(
            text(
                "SELECT l.id, l.time, s.name AS service, l.level, l.message, l.correlation_id"
                " FROM log_entries l JOIN services s ON s.id = l.service_id"
                " WHERE l.time >= :since"
                " AND (CAST(:until AS timestamptz) IS NULL OR l.time <= :until)"
                " AND (CAST(:service AS text) IS NULL OR s.name = :service)"
                " AND (CAST(:level AS text) IS NULL OR l.level = :level)"
                " AND (CAST(:q AS text) IS NULL OR l.correlation_id = :q"
                "      OR to_tsvector('english', l.message) @@ websearch_to_tsquery('english', :q))"
                " ORDER BY l.time DESC LIMIT :limit"
            ),
            {
                "since": since,
                "until": until,
                "service": service or None,
                "level": level,
                "q": q or None,
                "limit": limit,
            },
        )
        return [LogLine(**row._mapping) for row in rows]


@router.get(
    "/services/{service}/metrics/{metric}",
    dependencies=[Depends(require(Capability.VIEW_TELEMETRY))],
)
async def metric_series(
    service: str, metric: str, since: AwareDatetime, request: Request
) -> list[MetricPoint]:
    """Samples since ``since``, oldest first.

    All of the metric's series (one per host, say) are averaged per 5 s bucket.
    shortcut: at most the newest 2000 buckets; /query/metrics serves long ranges from rollups.
    """
    engine: AsyncEngine = request.app.state.engine
    async with engine.connect() as conn:
        sid = await service_id(conn, service)
        rows = await conn.execute(
            text(
                "SELECT time, value FROM ("
                "  SELECT time_bucket('5 seconds', time) AS time, avg(value) AS value"
                "  FROM metric_samples"
                "  WHERE service_id = :sid AND metric = :metric AND time >= :since"
                "  GROUP BY 1 ORDER BY 1 DESC LIMIT :limit"
                ") newest ORDER BY time"
            ),
            {"sid": sid, "metric": metric, "since": since, "limit": MAX_QUERY_POINTS},
        )
        return [MetricPoint(time=row.time, value=row.value) for row in rows]


DASHBOARD_LOGS = 50
DASHBOARD_RANGE = timedelta(hours=24)


class Dashboard(BaseModel):
    """Everything a service's prebuilt health dashboard shows, in one round trip (G2.1)."""

    metrics: dict[str, list[MetricPoint]]
    changes: list[ChangeMarker]
    logs: list[LogLine] | None  # None when the caller's role may not read logs


@router.get("/services/{service}/dashboard")
async def dashboard(
    service: str,
    since: AwareDatetime,
    request: Request,
    user: Annotated[UUID, Depends(require(Capability.VIEW_TELEMETRY))],
) -> Dashboard:
    """Every metric the service reported since ``since``, its change markers and newest logs.

    Each metric keeps at most its newest ``MAX_QUERY_POINTS`` samples, as the series endpoint
    does; ``since`` may reach back at most a day, which keeps the page inside its 2 s budget.
    """
    if datetime.now(UTC) - since > DASHBOARD_RANGE:
        raise HTTPException(
            status.HTTP_422_UNPROCESSABLE_CONTENT, "A dashboard covers at most the last 24 hours"
        )
    async with request.app.state.engine.connect() as conn:
        sid = await service_id(conn, service)
        rows = await conn.execute(
            text(
                "SELECT metric, time, value FROM ("
                "  SELECT metric, time, value,"
                "  row_number() OVER (PARTITION BY metric ORDER BY time DESC) AS newest FROM ("
                "    SELECT metric, time_bucket('5 seconds', time) AS time,"
                "    avg(value) AS value FROM metric_samples"
                "    WHERE service_id = :sid AND time >= :since GROUP BY 1, 2"
                "  ) buckets"
                ") s WHERE newest <= :limit ORDER BY metric, time"
            ),
            {"sid": sid, "since": since, "limit": MAX_QUERY_POINTS},
        )
        metrics: dict[str, list[MetricPoint]] = {}
        for row in rows:
            metrics.setdefault(row.metric, []).append(MetricPoint(time=row.time, value=row.value))
    readable = allows(await access.load_roles(request, user), Capability.VIEW_INCIDENT_DETAIL)
    return Dashboard(
        metrics=metrics,
        changes=await change_markers(service, since, request),
        logs=(
            await search_logs(
                request,
                since,
                until=None,
                service=service,
                level=None,
                q=None,
                limit=DASHBOARD_LOGS,
            )
            if readable
            else None
        ),
    )


MAX_PANELS = 24


class Panel(BaseModel):
    service: str = Field(min_length=1, max_length=100)
    metric: str = Field(min_length=1, max_length=100)


class Layout(BaseModel):
    """A user's own dashboard (G2.2): panels in display order, so rearranging is a reorder."""

    panels: list[Panel] = Field(max_length=MAX_PANELS)


@router.get("/dashboard-layout")
async def get_layout(
    request: Request, user: Annotated[UUID, Depends(require(Capability.VIEW_TELEMETRY))]
) -> Layout:
    async with request.app.state.engine.connect() as conn:
        panels = await conn.scalar(
            text("SELECT panels FROM dashboard_layouts WHERE user_id = :user"), {"user": user}
        )
    return Layout(panels=panels or [])


@router.put("/dashboard-layout")
async def set_layout(
    body: Layout,
    request: Request,
    user: Annotated[UUID, Depends(require(Capability.VIEW_TELEMETRY))],
) -> Layout:
    """Replace the caller's layout: adding, removing and moving panels all save the whole list."""
    pairs = [(p.service, p.metric) for p in body.panels]
    if len(set(pairs)) != len(pairs):
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, "A panel appears twice")
    async with request.app.state.engine.begin() as conn:
        known = set(
            await conn.scalars(
                text("SELECT name FROM services WHERE name = ANY(:names)"),
                {"names": list({p.service for p in body.panels})},
            )
        )
        unknown = sorted({p.service for p in body.panels} - known)
        if unknown:
            raise HTTPException(
                status.HTTP_422_UNPROCESSABLE_CONTENT, f"Unknown service: {', '.join(unknown)}"
            )
        await conn.execute(
            text(
                "INSERT INTO dashboard_layouts (user_id, panels) "
                "VALUES (:user, CAST(:panels AS jsonb)) ON CONFLICT (user_id) "
                "DO UPDATE SET panels = excluded.panels, updated_at = now()"
            ),
            {"user": user, "panels": json.dumps(body.model_dump()["panels"])},
        )
    return body
