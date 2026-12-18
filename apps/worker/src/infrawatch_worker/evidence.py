"""The evidence one root-cause analysis is given (G6.2), from the incident's own data.

The window runs from 30 minutes before the incident was raised to 5 minutes after (or now, if
sooner): its fired alerts, the service's metrics that moved out of their usual range, its
commonest error and warning messages, its change events, and the approved runbooks of the most
similar earlier incidents. Each item gets a short id the providers cite.
"""

from collections.abc import Sequence
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Any
from uuid import UUID

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncConnection

from infrawatch_core.anomaly import (
    MIN_BASELINE,
    Direction,
    centre_and_spread,
    is_anomalous,
    robust_z,
)
from infrawatch_core.embedding import MODEL, incident_text
from infrawatch_core.rca import Evidence, Kind
from infrawatch_core.runbook import RootCause

BEFORE, AFTER = timedelta(minutes=30), timedelta(minutes=5)
RECENT = timedelta(
    minutes=10
)  # metric points this close to the raise are judged; older is baseline
TOP = 5  # items kept per kind
LONGEST = 300  # characters of any one log message or runbook text sent

INCIDENT = text(
    "SELECT i.service_id, s.name AS service, i.title, i.impact, i.description, i.raised_at "
    "FROM incidents i JOIN services s ON s.id = i.service_id WHERE i.id = :id"
)
ALERTS = text(
    "SELECT metric, severity, breach_started_at, snapshot FROM alerts "
    "WHERE incident_id = :id ORDER BY breach_started_at"
)
METRICS = text(
    "SELECT metric, time, value FROM metric_samples WHERE service_id = :service "
    "AND time BETWEEN :start AND :end ORDER BY metric, time"
)
# Numbers vary per line ("took 843 ms"), so messages are counted with their digits masked.
LOGS = text(
    "SELECT level, regexp_replace(message, '[0-9]+', 'N', 'g') AS message, count(*) AS n "
    "FROM log_entries WHERE service_id = :service AND time BETWEEN :start AND :end "
    "AND level IN ('error', 'warning') GROUP BY 1, 2 ORDER BY n DESC, 2 LIMIT :top"
)
CHANGES = text(
    "SELECT kind, summary, time FROM change_events WHERE service_id = :service "
    "AND time BETWEEN :start AND :end ORDER BY time LIMIT :top"
)
# Only earlier incidents' runbooks: an answer written later must not leak into the evidence.
RUNBOOKS = text(
    "WITH me AS (SELECT embedding FROM embeddings WHERE incident_id = :id "
    "AND version_id IS NULL AND model = :model) "
    "SELECT v.incident_id, i.number, i.title, v.root_cause_category, v.root_cause, "
    "1 - (e.embedding <=> (SELECT embedding FROM me)) AS score FROM embeddings e "
    "JOIN runbook_versions v ON v.id = e.version_id JOIN incidents i ON i.id = v.incident_id "
    "WHERE e.model = :model AND v.incident_id <> :id AND i.raised_at <= :raised "
    "ORDER BY e.embedding <=> (SELECT embedding FROM me) LIMIT :top"
)


@dataclass(frozen=True)
class Unusual:
    value: float
    centre: float
    z: float


def unusual(points: Sequence[tuple[datetime, float]], raised: datetime) -> Unusual | None:
    """The most unusual point near the raise, judged against the series before it, if any is."""
    baseline = [v for t, v in points if t < raised - RECENT]
    recent = [v for t, v in points if t >= raised - RECENT]
    if len(baseline) < MIN_BASELINE or not recent:
        return None
    z, value = max(((robust_z(v, baseline), v) for v in recent), key=lambda p: abs(p[0]))
    if not is_anomalous(Direction.EITHER, z):
        return None
    return Unusual(value, centre_and_spread(baseline)[0], z)


def _minutes(when: datetime, raised: datetime) -> str:
    minutes = round((raised - when).total_seconds() / 60)
    return f"{abs(minutes)} min {'before' if minutes >= 0 else 'after'} the incident was raised"


def _latest(snapshot: Any) -> str:
    if isinstance(snapshot, list) and snapshot and isinstance(snapshot[-1], dict):
        return f", latest value {snapshot[-1].get('value')}"
    return ""


async def collect(
    conn: AsyncConnection, incident_id: UUID, now: datetime
) -> tuple[str, list[Evidence]]:
    """The incident's text and its evidence, ids numbered per kind in the order shown."""
    inc = (await conn.execute(INCIDENT, {"id": incident_id})).one()
    raised = inc.raised_at
    window = {
        "service": inc.service_id,
        "start": raised - BEFORE,
        "end": min(raised + AFTER, now),
        "top": TOP,
    }
    items: list[Evidence] = []

    for n, a in enumerate((await conn.execute(ALERTS, {"id": incident_id})).all(), 1):
        items.append(
            Evidence(
                f"a{n}",
                Kind.ALERT,
                f"{a.severity} alert on {a.metric}, breaching from "
                f"{_minutes(a.breach_started_at, raised)}{_latest(a.snapshot)}",
                tag=a.metric,
                ref=a.metric,
            )
        )

    series: dict[str, list[tuple[datetime, float]]] = {}
    for row in (await conn.execute(METRICS, window)).all():
        series.setdefault(row.metric, []).append((row.time, row.value))
    found = [(metric, u) for metric, points in series.items() if (u := unusual(points, raised))]
    found.sort(key=lambda m: abs(m[1].z), reverse=True)
    for n, (metric, u) in enumerate(found[:TOP], 1):
        items.append(
            Evidence(
                f"m{n}",
                Kind.METRIC,
                f"{metric} reached {u.value:.4g} against a usual {u.centre:.4g} "
                f"(robust z {u.z:.1f})",
                tag=metric,
                weight=abs(u.z),
                ref=metric,
            )
        )

    for n, log in enumerate((await conn.execute(LOGS, window)).all(), 1):
        items.append(
            Evidence(
                f"l{n}",
                Kind.LOG,
                f"{log.n} {log.level} lines: {log.message[:LONGEST]}",
                tag=log.level,
                weight=float(log.n),
                ref=log.level,
            )
        )

    for n, c in enumerate((await conn.execute(CHANGES, window)).all(), 1):
        items.append(
            Evidence(
                f"c{n}",
                Kind.CHANGE,
                f"{c.kind} {_minutes(c.time, raised)}: {c.summary[:LONGEST]}",
                tag=c.kind,
                ref=inc.service,
            )
        )

    runbooks = await conn.execute(
        RUNBOOKS, {"id": incident_id, "model": MODEL, "raised": raised, "top": TOP}
    )
    for n, r in enumerate(runbooks.all(), 1):
        category = RootCause(r.root_cause_category).replace("_", " ")
        items.append(
            Evidence(
                f"r{n}",
                Kind.RUNBOOK,
                f"Runbook of #{r.number} {r.title} (similarity {r.score:.2f}), root cause "
                f"{category}: {r.root_cause[:LONGEST]}",
                tag=r.root_cause_category,
                weight=round(r.score, 3),
                ref=str(r.incident_id),
            )
        )

    return incident_text(inc.service, inc.title, inc.impact, inc.description), items
