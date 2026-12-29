"""Flags services that have gone quiet and tells the owning team (M15, G6.10).

A flag stays while its reason applies and goes when it clears. A team is emailed when something
its service used to send goes stale, not about what it never had, so a new service brings no
mail. Services nobody owns yet (team Unassigned) are flagged only: that team has no real address.
"""

import os
from datetime import datetime

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncConnection

from infrawatch_core.staleness import LIMITS, Reason, stale

NEWEST = text(
    "SELECT s.id, s.name, t.name AS team, t.group_email, "
    "greatest("
    "(SELECT time FROM metric_samples WHERE service_id = s.id ORDER BY time DESC LIMIT 1), "
    "(SELECT time FROM log_entries WHERE service_id = s.id ORDER BY time DESC LIMIT 1), "
    "(SELECT start_time FROM spans WHERE service_id = s.id ORDER BY start_time DESC LIMIT 1)"
    ") AS telemetry, "
    "(SELECT max(time) FROM change_events WHERE service_id = s.id) AS change, "
    "(SELECT max(r.reviewed_at) FROM runbook_reviews r "
    "JOIN runbook_versions v ON v.id = r.version_id JOIN incidents i ON i.id = v.incident_id "
    "WHERE i.service_id = s.id AND r.decision = 'approved') AS runbook "
    "FROM services s JOIN teams t ON t.id = s.team_id ORDER BY s.name"
)
# Telemetry expires, so a flag keeps the last time it knew (greatest ignores nulls).
FLAG = text(
    "INSERT INTO service_flags (service_id, reason, last_seen) VALUES (:service, :reason, :seen) "
    "ON CONFLICT (service_id, reason) DO UPDATE "
    "SET last_seen = greatest(service_flags.last_seen, excluded.last_seen)"
)
EMAIL = text(
    "INSERT INTO outbox (idempotency_key, kind, to_addresses, cc_addresses, subject, body) "
    "VALUES (:key, 'service.stale', CAST(:to AS text[]), '{}', :subject, :body) "
    "ON CONFLICT (idempotency_key) DO NOTHING RETURNING id"
)
WORDS = {
    Reason.TELEMETRY: ("telemetry", "Check that its agent or exporter is running."),
    Reason.CHANGE: ("change event", "Check that its deployments still report to InfraWatch."),
    Reason.RUNBOOK: ("approved runbook", "Check that its runbooks still match how it runs."),
}


async def flag_stale(conn: AsyncConnection, now: datetime) -> int:
    """Bring the flags up to date; return how many emails were queued."""
    known = {
        (f.service_id, f.reason): f.last_seen
        for f in await conn.execute(text("SELECT service_id, reason, last_seen FROM service_flags"))
    }
    web = os.environ.get("WEB_URL", "http://localhost:3000")
    queued = 0
    for service in (await conn.execute(NEWEST)).all():
        newest: dict[Reason, datetime | None] = {r: getattr(service, r) for r in Reason}
        reasons = stale(newest, now)
        for reason in Reason:
            seen, flag = newest[reason], (service.id, reason.value)
            if reason not in reasons:
                if flag in known:
                    await conn.execute(
                        text("DELETE FROM service_flags WHERE service_id = :s AND reason = :r"),
                        {"s": service.id, "r": reason.value},
                    )
                continue
            await conn.execute(FLAG, {"service": service.id, "reason": reason.value, "seen": seen})
            if seen is None or known.get(flag) is not None or service.team == "Unassigned":
                continue
            what, check = WORDS[reason]
            window = f"{LIMITS[reason].days} days" if LIMITS[reason].days else "hour"
            sent = await conn.scalar(
                EMAIL,
                {
                    # One email per service, reason and day, however often it comes and goes.
                    "key": f"service.stale:{service.id}:{reason.value}:{now:%Y-%m-%d}",
                    "to": [service.group_email],
                    "subject": f"[InfraWatch] {service.name}: no {what} in the last {window}",
                    "body": (
                        f"The last {what} for {service.name} was on {seen:%Y-%m-%d at %H:%M} UTC. "
                        f"{check}\n\n{web}/services\n"
                    ),
                },
            )
            queued += sent is not None
    return queued
