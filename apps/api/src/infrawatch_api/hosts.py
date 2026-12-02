"""Server health: the fleet of hosts reporting telemetry, each one's health, and its detail.

A host is any ``host.name`` seen at ingest (our agent, or an OpenTelemetry Collector).
shortcut: health reads the agent's metric names (cpu_percent, memory_percent, ...); map the
Collector's hostmetrics names (system.cpu.utilization, ...) here if a fleet sends those.
"""

import json
from collections import defaultdict
from datetime import UTC, datetime, timedelta
from typing import Annotated, Any
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Request, status
from pydantic import AwareDatetime, BaseModel, Field, model_validator
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncConnection

from infrawatch_api import access
from infrawatch_api.access import require
from infrawatch_api.audit import record
from infrawatch_api.telemetry import HOST, LogLine, MetricPoint
from infrawatch_core.health import Health, Limit, Thresholds, assess
from infrawatch_core.policy import Capability, allows

router = APIRouter(tags=["infrastructure"])
VIEWER = Depends(require(Capability.VIEW_TELEMETRY))

LISTED = timedelta(hours=24)  # a host silent for longer has been retired and leaves the fleet
LATEST_WINDOW = timedelta(minutes=10)
SPARK_WINDOW = timedelta(minutes=30)
MAX_RANGE = timedelta(hours=24)
POINTS = 240  # per chart line; the bucket grows with the range
HOST_LOGS = 50
JUDGED = ("cpu_percent", "memory_percent", "disk_percent", "filesystem_used_percent", "load1")
SHOWN = (*JUDGED, "uptime_seconds", "swap_percent", "process_count")
SPARKS = ("cpu_percent", "memory_percent")


class HealthLimit(BaseModel):
    warning: float = Field(gt=0)
    critical: float = Field(gt=0)

    @model_validator(mode="after")
    def ordered(self) -> "HealthLimit":
        if self.warning >= self.critical:
            raise ValueError("warning must be below critical")
        return self


class HealthSettings(BaseModel):
    cpu_percent: HealthLimit
    memory_percent: HealthLimit
    disk_percent: HealthLimit
    load_per_core: HealthLimit
    down_after_seconds: int = Field(ge=15, le=3600)

    def thresholds(self) -> Thresholds:
        return Thresholds(
            cpu_percent=Limit(**self.cpu_percent.model_dump()),
            memory_percent=Limit(**self.memory_percent.model_dump()),
            disk_percent=Limit(**self.disk_percent.model_dump()),
            load_per_core=Limit(**self.load_per_core.model_dump()),
            down_after=timedelta(seconds=self.down_after_seconds),
        )


class HostSummary(BaseModel):
    name: str
    status: Health
    reasons: list[str]
    last_seen: AwareDatetime
    attrs: dict[str, Any]  # inventory: OS, cores, memory, addresses, agent version
    latest: dict[str, float]  # disk_percent is the fullest filesystem
    sparklines: dict[str, list[MetricPoint]]


class Series(BaseModel):
    metric: str
    attrs: dict[str, Any]  # its own labels, e.g. mountpoint; host.name is left out
    points: list[MetricPoint]


class HostAlert(BaseModel):
    id: UUID
    rule: str
    metric: str
    severity: str
    state: str
    incident_id: UUID | None
    last_fired_at: AwareDatetime


class HostDetail(HostSummary):
    first_seen: AwareDatetime
    series: list[Series]
    alerts: list[HostAlert]
    logs: list[LogLine] | None  # None when the caller's role may not read logs


async def _settings(conn: AsyncConnection) -> HealthSettings:
    stored = await conn.scalar(text("SELECT host_health FROM alerting_settings"))
    return HealthSettings.model_validate(stored)


async def _latest(
    conn: AsyncConnection, now: datetime, host: str | None
) -> dict[str, dict[str, float]]:
    """Each host's newest reading of each judged metric; disk_percent becomes the fullest disk."""
    rows = await conn.execute(
        text(
            "SELECT DISTINCT ON (metric, attrs) attrs->>'host.name' AS host, metric, value "
            "FROM metric_samples WHERE time > :since AND attrs ? 'host.name' "
            "AND metric = ANY(:metrics) "
            "AND (CAST(:host AS text) IS NULL OR attrs->>'host.name' = :host) "
            "ORDER BY metric, attrs, time DESC"
        ),
        {"since": now - LATEST_WINDOW, "metrics": list(SHOWN), "host": host},
    )
    latest: dict[str, dict[str, float]] = defaultdict(dict)
    for row in rows:
        values = latest[row.host]
        if row.metric in ("disk_percent", "filesystem_used_percent"):
            values["disk_percent"] = max(values.get("disk_percent", 0.0), row.value)
        else:
            values[row.metric] = row.value
    return latest


async def _sparklines(
    conn: AsyncConnection, now: datetime, host: str | None
) -> dict[str, dict[str, list[MetricPoint]]]:
    rows = await conn.execute(
        text(
            "SELECT attrs->>'host.name' AS host, metric, bucket AS time, avg AS value "
            "FROM metrics_1m WHERE bucket > :since AND attrs ? 'host.name' "
            "AND metric = ANY(:metrics) "
            "AND (CAST(:host AS text) IS NULL OR attrs->>'host.name' = :host) "
            "ORDER BY host, metric, bucket"
        ),
        {"since": now - SPARK_WINDOW, "metrics": list(SPARKS), "host": host},
    )
    lines: dict[str, dict[str, list[MetricPoint]]] = defaultdict(lambda: defaultdict(list))
    for row in rows:
        lines[row.host][row.metric].append(MetricPoint(time=row.time, value=row.value))
    return lines


async def _summaries(conn: AsyncConnection, host: str | None) -> list[HostSummary]:
    now = datetime.now(UTC)
    limits = (await _settings(conn)).thresholds()
    hosts = await conn.execute(
        text(
            "SELECT name, attrs, last_seen FROM hosts WHERE last_seen > :since "
            "AND (CAST(:host AS text) IS NULL OR name = :host) ORDER BY name"
        ),
        {"since": now - LISTED, "host": host},
    )
    latest = await _latest(conn, now, host)
    sparks = await _sparklines(conn, now, host)
    summaries = []
    for row in hosts:
        values = latest.get(row.name, {})
        cores = str(row.attrs.get("host.cpu.count", ""))
        status_, reasons = assess(
            values, int(cores) if cores.isdigit() else None, row.last_seen, now, limits
        )
        summaries.append(
            HostSummary(
                name=row.name,
                status=status_,
                reasons=reasons,
                last_seen=row.last_seen,
                attrs=row.attrs,
                latest=values,
                sparklines=dict(sparks.get(row.name, {})),
            )
        )
    return summaries


@router.get("/hosts", dependencies=[VIEWER])
async def list_hosts(request: Request) -> list[HostSummary]:
    """Every host that reported in the last day, with its health and newest readings."""
    async with request.app.state.engine.connect() as conn:
        return await _summaries(conn, None)


@router.get("/hosts/{name}")
async def host_detail(
    name: str,
    since: AwareDatetime,
    request: Request,
    user: Annotated[UUID, VIEWER],
) -> HostDetail:
    """One host: its health, inventory, every series it reports since ``since``, open alerts
    and recent logs. Long ranges read the minute rollup; each line has about 240 points."""
    span = datetime.now(UTC) - since
    if not timedelta(0) < span <= MAX_RANGE:
        raise HTTPException(
            status.HTTP_422_UNPROCESSABLE_CONTENT, "The range must be within the last 24 hours"
        )
    step = max(5, int(span.total_seconds() // POINTS))
    async with request.app.state.engine.connect() as conn:
        found = await _summaries(conn, name)
        first_seen = await conn.scalar(
            text("SELECT first_seen FROM hosts WHERE name = :name"), {"name": name}
        )
        if not found or first_seen is None:
            raise HTTPException(status.HTTP_404_NOT_FOUND, f"No host {name} in the last day")
        params = {"name": name, "since": since, "step": float(step)}
        if step >= 60:
            rows = await conn.execute(
                text(
                    "SELECT metric, CAST(attrs AS text) AS series, "
                    "time_bucket(make_interval(secs => :step), bucket) AS time, "
                    "sum(sum) / sum(count) AS value FROM metrics_1m "
                    "WHERE attrs->>'host.name' = :name AND bucket >= :since "
                    "GROUP BY 1, 2, 3 ORDER BY 1, 2, 3"
                ),
                params,
            )
        else:
            rows = await conn.execute(
                text(
                    "SELECT metric, CAST(attrs AS text) AS series, "
                    "time_bucket(make_interval(secs => :step), time) AS time, "
                    "avg(value) AS value FROM metric_samples "
                    "WHERE attrs->>'host.name' = :name AND time >= :since "
                    "GROUP BY 1, 2, 3 ORDER BY 1, 2, 3"
                ),
                params,
            )
        grouped: dict[tuple[str, str], list[MetricPoint]] = defaultdict(list)
        for row in rows:
            grouped[(row.metric, row.series)].append(MetricPoint(time=row.time, value=row.value))
        series = [
            Series(
                metric=metric,
                attrs={k: v for k, v in json.loads(labels).items() if k != HOST},
                points=points,
            )
            for (metric, labels), points in grouped.items()
        ]
        alerts = await conn.execute(
            text(
                "SELECT a.id, r.name AS rule, a.metric, a.severity, a.state, a.incident_id, "
                "a.last_fired_at FROM alerts a JOIN alert_rules r ON r.id = a.rule_id "
                "WHERE a.attrs->>'host.name' = :name AND (a.state = 'draft' OR "
                "(a.state = 'raised' AND EXISTS (SELECT 1 FROM incidents i "
                "WHERE i.id = a.incident_id AND i.status <> 'closed'))) "
                "ORDER BY a.last_fired_at DESC"
            ),
            {"name": name},
        )
        open_alerts = [HostAlert.model_validate(a, from_attributes=True) for a in alerts]
        logs = None
        if allows(await access.load_roles(request, user), Capability.VIEW_INCIDENT_DETAIL):
            lines = await conn.execute(
                text(
                    "SELECT l.id, l.time, s.name AS service, l.level, l.message, "
                    "l.correlation_id FROM log_entries l JOIN services s ON s.id = l.service_id "
                    "WHERE l.attrs->>'host.name' = :name AND l.time >= :since "
                    "ORDER BY l.time DESC LIMIT :limit"
                ),
                {"name": name, "since": since, "limit": HOST_LOGS},
            )
            logs = [LogLine(**line._mapping) for line in lines]
    return HostDetail(
        **found[0].model_dump(),
        first_seen=first_seen,
        series=series,
        alerts=open_alerts,
        logs=logs,
    )


@router.get("/host-health", dependencies=[VIEWER])
async def get_host_health(request: Request) -> HealthSettings:
    async with request.app.state.engine.connect() as conn:
        return await _settings(conn)


@router.put("/host-health")
async def set_host_health(
    body: HealthSettings,
    request: Request,
    actor: Annotated[UUID, Depends(require(Capability.MANAGE_USERS_TEAMS_RULES))],
) -> HealthSettings:
    async with request.app.state.engine.begin() as conn:
        before = await conn.scalar(text("SELECT host_health FROM alerting_settings FOR UPDATE"))
        await conn.execute(
            text("UPDATE alerting_settings SET host_health = CAST(:health AS jsonb)"),
            {"health": body.model_dump_json()},
        )
        await record(
            conn,
            actor_id=actor,
            action="host_health.update",
            target_type="alerting_settings",
            target_id="host_health",
            detail={"from": json.dumps(before), "to": body.model_dump_json()},
        )
    return body
