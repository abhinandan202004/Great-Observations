"""SLO minutes: each SLO's good and total events per minute, kept beyond the raw data.

Spans live a week and raw metrics a month, but an SLO's window runs up to 30 days, so the
counts are copied into ``slo_minutes`` as they arrive. Each pass rewrites the last few minutes
too, so spans that arrive late still count.
"""

from datetime import datetime, timedelta

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncConnection

LATE = timedelta(minutes=5)  # minutes recounted each pass, for late spans and probes
BACKFILL = timedelta(days=7)  # a new SLO starts from what the raw data still holds

# Good and total events per minute from :start to :end, for one SLO, upserted.
SPANS = (
    "SELECT date_trunc('minute', s.start_time) AS minute, "
    "count(*) FILTER (WHERE CASE WHEN :kind = 'latency' "
    "THEN s.duration_ns <= CAST(:latency_ns AS bigint) ELSE s.status <> 'error' END) AS good, "
    "count(*) AS total FROM spans s WHERE s.kind = 'server' AND s.service_id = :service "
    "AND (CAST(:operation AS text) IS NULL OR s.name = :operation) "
    "AND s.start_time >= :start AND s.start_time < :end GROUP BY 1"
)
PROBES = (
    "SELECT date_trunc('minute', m.time) AS minute, count(*) FILTER (WHERE m.value = 1) AS good, "
    "count(*) AS total FROM metric_samples m WHERE m.service_id = :service "
    "AND m.metric = 'uptime_up' "
    "AND m.attrs = jsonb_build_object('check.name', CAST(:check AS text)) "
    "AND m.time >= :start AND m.time < :end GROUP BY 1"
)
UPSERT = (
    "INSERT INTO slo_minutes (slo_id, minute, good, total) SELECT :slo, minute, good, total "
    "FROM ({counts}) c ON CONFLICT (slo_id, minute) DO UPDATE "
    "SET good = EXCLUDED.good, total = EXCLUDED.total RETURNING (xmax = 0) AS new"
)


async def record(conn: AsyncConnection, now: datetime) -> int:
    """Count every SLO's finished minutes since it was last counted; return the new minutes."""
    slos = await conn.execute(
        text(
            "SELECT s.id, s.kind, s.service_id, s.operation, s.latency_ms, s.window_days, "
            "c.name AS check_name, (SELECT max(m.minute) FROM slo_minutes m "
            "WHERE m.slo_id = s.id) AS last FROM slos s "
            "LEFT JOIN uptime_checks c ON c.id = s.check_id"
        )
    )
    end = now.replace(second=0, microsecond=0)  # the minute still filling is not counted yet
    added = 0
    for slo in slos.all():
        earliest = end - min(timedelta(days=slo.window_days), BACKFILL)
        start = max(slo.last - LATE, earliest) if slo.last else earliest
        counts = PROBES if slo.kind == "uptime" else SPANS
        rows = await conn.execute(
            text(UPSERT.format(counts=counts)),
            {
                "slo": slo.id,
                "kind": slo.kind,
                "service": slo.service_id,
                "operation": slo.operation,
                "latency_ns": (slo.latency_ms or 0) * 1_000_000,
                "check": slo.check_name,
                "start": start,
                "end": end,
            },
        )
        added += sum(1 for row in rows if row.new)
    return added
