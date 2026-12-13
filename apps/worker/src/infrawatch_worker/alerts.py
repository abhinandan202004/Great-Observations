"""Alert evaluation: every enabled rule against its recent samples, repeats folded into one.

Threshold rules compare against a set value; anomaly rules against the metric's own recent past.
A rule watches every series of its metric (one per host, say): each is judged on its own and
fires its own draft. Absence rules fire for a series that has stopped reporting, such as a
host that is down. Log rules count a service's matching log lines over a trailing window.
While an Admin has automatic anomalies on, every reporting metric that no anomaly rule watches is
judged too, and its first firing creates an "Auto anomaly" rule (P4) that the Admin can then edit.
A new alert covered by an active silence is still made, marked with the silence, but pages no one.
"""

import json
from collections.abc import Sequence
from datetime import datetime, timedelta
from typing import Any
from uuid import UUID

from sqlalchemy import Row, text
from sqlalchemy.ext.asyncio import AsyncConnection

from infrawatch_core.alerting import Comparator, Rule, firing_since, rolling_counts
from infrawatch_core.anomaly import BASELINE, Direction, anomalous_since
from infrawatch_core.slo import LONGEST, burn_ratios
from infrawatch_worker.events import publish
from infrawatch_worker.hooks import queue_alert

STALE = timedelta(seconds=60)  # no sample for this long means the data stopped
CONTEXT = timedelta(minutes=10)  # extra history kept in the snapshot, before the breach
# Anomaly rules read a baseline before each point of the run, so a run can be tracked this long.
HISTORY = 2 * BASELINE
AUTO_SEVERITY = "P4"
GONE = timedelta(hours=24)  # a series silent longer than this has been retired, not gone down

Samples = list[tuple[datetime, float]]


async def evaluate(conn: AsyncConnection, now: datetime) -> int:
    """Evaluate every enabled rule once; return how many drafts were created."""
    created = 0
    auto = (await conn.execute(text("SELECT auto_anomaly FROM alerting_settings"))).scalar_one()
    rules = await conn.execute(
        text(
            "SELECT * FROM alert_rules WHERE enabled AND deleted_at IS NULL "
            "AND (NOT auto OR :auto) ORDER BY name"
        ),
        {"auto": auto},
    )
    for rule in rules.all():
        if rule.kind == "absence":
            created += await _absent(conn, rule, now)
            continue
        if rule.kind == "log":
            created += await _log_lines(conn, rule, now)
            continue
        if rule.kind == "slo":
            created += await _budget_burn(conn, rule, now)
            continue
        for series in await _live_series(conn, rule.service_id, rule.metric, now):
            if rule.kind == "anomaly":
                samples = await _samples(conn, rule.service_id, rule.metric, series, now - HISTORY)
                start = anomalous_since(Direction(rule.comparator), samples, now, STALE)
                # Only the run and the minutes before it: the baseline itself is not the story.
                snapshot = [s for s in samples if start is not None and s[0] >= start - CONTEXT]
            else:
                duration = timedelta(seconds=rule.duration_seconds)
                since = now - duration - CONTEXT
                samples = await _samples(conn, rule.service_id, rule.metric, series, since)
                check = Rule(Comparator(rule.comparator), rule.threshold, duration)
                start, snapshot = firing_since(check, samples, now, STALE), samples
            if start is not None:
                created += await _fire(conn, rule, series, start, snapshot)
    if auto:
        created += await _watch_unruled(conn, now)
    return created


async def _live_series(
    conn: AsyncConnection, service: UUID, metric: str, now: datetime
) -> list[str]:
    """The metric's series that reported recently, as JSON attrs; a stale one cannot fire."""
    rows = await conn.scalars(
        text(
            "SELECT DISTINCT CAST(attrs AS text) FROM metric_samples WHERE service_id = :service "
            "AND metric = :metric AND time > :since"
        ),
        {"service": service, "metric": metric, "since": now - STALE},
    )
    return list(rows)


async def _absent(conn: AsyncConnection, rule: Row[Any], now: datetime) -> int:
    """Fire for each series that reported in the last day but has been quiet past the duration.

    The breach starts at its last sample, so later passes over the same silence fold in quietly
    and only a new silence, after the series came back, counts as another firing.
    """
    quiet = await conn.execute(
        text(
            "SELECT CAST(attrs AS text) AS series, max(time) AS last FROM metric_samples "
            "WHERE service_id = :service AND metric = :metric AND time > :since "
            "GROUP BY attrs HAVING max(time) <= :quiet_since"
        ),
        {
            "service": rule.service_id,
            "metric": rule.metric,
            "since": now - GONE,
            "quiet_since": now - timedelta(seconds=rule.duration_seconds),
        },
    )
    created = 0
    for row in quiet.all():
        samples = await _samples(conn, rule.service_id, rule.metric, row.series, row.last - CONTEXT)
        created += await _fire(conn, rule, row.series, row.last, samples)
    return created


async def _log_lines(conn: AsyncConnection, rule: Row[Any], now: datetime) -> int:
    """Fire while the matching lines in the trailing window are more than the rule allows."""
    window = timedelta(seconds=rule.duration_seconds)
    # The same text match as the logs explorer (infrawatch_api.logs.where), which we cannot import.
    rows = await conn.execute(
        text(
            "WITH hits AS (SELECT date_trunc('minute', l.time) AS minute, count(*) AS n "
            "FROM log_entries l WHERE l.service_id = :service AND l.time >= :since "
            "AND (cardinality(CAST(:levels AS text[])) = 0 "
            "OR l.level = ANY(CAST(:levels AS text[]))) "
            "AND (CAST(:q AS text) IS NULL OR l.correlation_id = :q OR l.trace_id = :q "
            "OR to_tsvector('english', l.message) @@ websearch_to_tsquery('english', :q)) "
            "GROUP BY 1) "
            "SELECT b.minute AS time, CAST(coalesce(h.n, 0) AS float) AS value "
            "FROM generate_series(date_trunc('minute', CAST(:since AS timestamptz)), "
            "date_trunc('minute', CAST(:now AS timestamptz)), INTERVAL '1 minute') AS b(minute) "
            "LEFT JOIN hits h ON h.minute = b.minute ORDER BY 1"
        ),
        {
            "service": rule.service_id,
            "levels": list(rule.log_levels or []),
            "q": rule.log_query,
            "since": now - window - CONTEXT,
            "now": now,
        },
    )
    totals = rolling_counts([(r.time, r.value) for r in rows], window)
    check = Rule(Comparator.ABOVE, rule.threshold, timedelta(0))
    start = firing_since(check, totals, now, STALE)
    if start is None:
        return 0
    return await _fire(conn, rule, "{}", start, totals)


async def _budget_burn(conn: AsyncConnection, rule: Row[Any], now: datetime) -> int:
    """Fire while the SLO's error budget burns faster than either window pair allows."""
    current = now.replace(second=0, microsecond=0)
    since = current - CONTEXT
    target = await conn.scalar(text("SELECT target FROM slos WHERE id = :id"), {"id": rule.slo_id})
    rows = await conn.execute(
        text("SELECT minute, good, total FROM slo_minutes WHERE slo_id = :slo AND minute >= :from"),
        {"slo": rule.slo_id, "from": since - timedelta(minutes=LONGEST)},
    )
    # One point a minute up to the current one, so a quiet stretch reads as no burn, not as data
    # that stopped.
    ratios = burn_ratios([tuple(r) for r in rows], float(target), since, current)
    start = firing_since(Rule(Comparator.ABOVE, 1.0, timedelta(0)), ratios, now, STALE)
    if start is None:
        return 0
    return await _fire(conn, rule, "{}", start, ratios)


async def _samples(
    conn: AsyncConnection, service: UUID, metric: str, series: str, since: datetime
) -> Samples:
    rows = await conn.execute(
        text(
            "SELECT time, value FROM metric_samples WHERE service_id = :service "
            "AND metric = :metric AND attrs = CAST(:series AS jsonb) AND time > :since "
            "ORDER BY time"
        ),
        {"service": service, "metric": metric, "series": series, "since": since},
    )
    return [(row.time, row.value) for row in rows]


async def _watch_unruled(conn: AsyncConnection, now: datetime) -> int:
    """Judge every reporting metric no anomaly rule watches; a firing creates its auto rule."""
    created = 0
    # A disabled anomaly rule counts as watched: that is how an Admin silences one metric.
    unruled = await conn.execute(
        text(
            "SELECT DISTINCT m.service_id, s.name AS service, m.metric, "
            "CAST(m.attrs AS text) AS series FROM metric_samples m "
            "JOIN services s ON s.id = m.service_id WHERE m.time > :since AND NOT EXISTS "
            "(SELECT 1 FROM alert_rules r WHERE r.kind = 'anomaly' AND r.deleted_at IS NULL "
            "AND r.service_id = m.service_id AND r.metric = m.metric) ORDER BY 2, 3, 4"
        ),
        {"since": now - STALE},
    )
    # shortcut: one query per unruled series each pass; fine for tens of series, batch if hundreds.
    for metric in unruled.all():
        samples = await _samples(
            conn, metric.service_id, metric.metric, metric.series, now - HISTORY
        )
        start = anomalous_since(Direction.EITHER, samples, now, STALE)
        if start is None:
            continue
        # Another series of the same metric may have created the rule earlier in this pass.
        rule = (
            await conn.execute(
                text(
                    "INSERT INTO alert_rules (name, service_id, metric, comparator, "
                    "duration_seconds, severity, kind, auto) VALUES (:name, :service_id, "
                    ":metric, 'either', 0, :severity, 'anomaly', true) "
                    "ON CONFLICT DO NOTHING RETURNING *"
                ),
                {
                    "name": f"Auto anomaly: {metric.service} {metric.metric}",
                    "service_id": metric.service_id,
                    "metric": metric.metric,
                    "severity": AUTO_SEVERITY,
                },
            )
        ).first() or (
            await conn.execute(
                text(
                    "SELECT * FROM alert_rules WHERE auto AND deleted_at IS NULL "
                    "AND service_id = :service_id AND metric = :metric"
                ),
                {"service_id": metric.service_id, "metric": metric.metric},
            )
        ).first()
        if rule is not None:
            created += await _fire(
                conn, rule, metric.series, start, [s for s in samples if s[0] >= start - CONTEXT]
            )
    return created


async def _fire(
    conn: AsyncConnection,
    rule: Row[Any],
    series: str,
    start: datetime,
    samples: Sequence[tuple[datetime, float]],
) -> int:
    newest = samples[-1][0]
    # The open alert for this rule and series: a draft, or one raised into an open incident.
    folded = await conn.execute(
        text(
            "WITH open AS (SELECT a.id, a.last_fired_at FROM alerts a WHERE a.rule_id = :rule "
            "AND a.attrs = CAST(:series AS jsonb) "
            "AND (a.state = 'draft' OR (a.state = 'raised' AND EXISTS (SELECT 1 FROM incidents i "
            "WHERE i.id = a.incident_id AND i.status <> 'closed'))) FOR UPDATE) "
            "UPDATE alerts a SET last_fired_at = :newest, "
            "fire_count = fire_count + CASE WHEN :start > open.last_fired_at THEN 1 ELSE 0 END "
            "FROM open WHERE a.id = open.id "
            "RETURNING a.id, a.incident_id, :start > open.last_fired_at AS new_breach"
        ),
        {"rule": rule.id, "series": series, "start": start, "newest": newest},
    )
    existing = folded.first()
    if existing is not None:
        # A new breach folded into a raised incident shows on its page as a higher count.
        if existing.incident_id is not None and existing.new_breach:
            await publish(conn, existing.incident_id, "alert")
        return 0
    snapshot = [{"time": t.isoformat(), "value": v} for t, v in samples]
    silence = await conn.scalar(
        text(
            "SELECT id FROM silences WHERE service_id = :service "
            "AND (rule_id IS NULL OR rule_id = :rule) AND match <@ CAST(:series AS jsonb) "
            "AND starts_at <= now() AND ends_at > now() ORDER BY ends_at DESC LIMIT 1"
        ),
        {"service": rule.service_id, "rule": rule.id, "series": series},
    )
    inserted = await conn.execute(
        text(
            "INSERT INTO alerts (rule_id, service_id, metric, attrs, severity, "
            "breach_started_at, fired_at, last_fired_at, snapshot, silence_id) VALUES (:rule, "
            ":service, :metric, CAST(:series AS jsonb), :severity, :start, :newest, :newest, "
            "CAST(:snapshot AS jsonb), :silence) "
            "ON CONFLICT DO NOTHING RETURNING id"
        ),
        {
            "rule": rule.id,
            "service": rule.service_id,
            "metric": rule.metric,
            "series": series,
            "severity": rule.severity,
            "start": start,
            "newest": newest,
            "snapshot": json.dumps(snapshot),
            "silence": silence,
        },
    )
    alert_id = inserted.scalar_one_or_none()
    if alert_id is None:
        return 0
    if silence is None:
        await queue_alert(conn, alert_id, rule, series, samples)
    return 1
