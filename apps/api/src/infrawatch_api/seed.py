"""``python -m infrawatch_api.seed``: load the demo data into ``DATABASE_URL``.

Idempotent: rows that already exist are left untouched, so it is safe to run repeatedly.
"""

import asyncio
import os
from typing import NamedTuple

from sqlalchemy import text
from sqlalchemy.ext.asyncio import create_async_engine

from infrawatch_api.auth import hash_password
from infrawatch_core.roles import Role


class DemoUser(NamedTuple):
    email: str
    display_name: str
    role: Role
    team: str | None = None
    is_lead: bool = False


class DemoService(NamedTuple):
    name: str
    team: str
    description: str


class DemoRule(NamedTuple):
    name: str
    service: str
    metric: str
    comparator: str
    threshold: float | None
    duration_seconds: int
    severity: str
    kind: str = "threshold"


PAYMENTS = "Payments Platform"
INFRA = "Core Infrastructure"

TEAMS = {
    PAYMENTS: "payments-team@infrawatch.local",
    INFRA: "infra-team@infrawatch.local",
}

USERS = (
    DemoUser("support@infrawatch.local", "Demo Production Support", Role.PRODUCTION_SUPPORT),
    DemoUser("developer@infrawatch.local", "Demo Developer", Role.DEVELOPER, PAYMENTS, True),
    DemoUser("sre@infrawatch.local", "Demo SRE", Role.SRE, INFRA, True),
    # Second engineers, so escalation has someone after the on-call to pass to.
    DemoUser("developer2@infrawatch.local", "Demo Developer Two", Role.DEVELOPER, PAYMENTS),
    DemoUser("sre2@infrawatch.local", "Demo SRE Two", Role.SRE, INFRA),
    DemoUser("admin@infrawatch.local", "Demo Admin", Role.ADMIN),
    DemoUser("commander@infrawatch.local", "Demo Incident Commander", Role.INCIDENT_COMMANDER),
    DemoUser("comms@infrawatch.local", "Demo Comms", Role.COMMS),
    DemoUser("viewer@infrawatch.local", "Demo Read-only Viewer", Role.VIEWER),
    DemoUser("stakeholder@infrawatch.local", "Demo Business Stakeholder", Role.STAKEHOLDER),
)

SERVICES = (
    DemoService("checkout", PAYMENTS, "Demo checkout service, run by the demo app."),
    DemoService(
        "payment-gateway",
        PAYMENTS,
        "Downstream dependency of checkout; target of the dependency-latency fault.",
    ),
    DemoService(
        "demo-host", INFRA, "Host running the demo app; metrics reported by the collector agent."
    ),
)

# Thresholds sit well clear of the normal baseline (error rate under 10%, p95 under 250 ms) and
# well inside what the faults produce (error-burst over 20%, dependency-latency over 500 ms).
RULES = (
    DemoRule("Checkout error rate high", "checkout", "error_rate_percent", "above", 15, 60, "P2"),
    DemoRule("Checkout latency high", "checkout", "latency_p95_ms", "above", 500, 60, "P3"),
    DemoRule("Demo host CPU saturated", "demo-host", "cpu_percent", "above", 90, 120, "P3"),
    # No threshold: it learns checkout's normal latency and flags a sustained departure above it.
    DemoRule(
        "Checkout latency anomalous",
        "checkout",
        "latency_p95_ms",
        "above",
        None,
        0,
        "P3",
        "anomaly",
    ),
    # Fires for each agent host that stops reporting for a minute: a server that is down.
    DemoRule(
        "Host stopped reporting", "demo-host", "cpu_percent", "either", None, 60, "P2", "absence"
    ),
)


class DemoCheck(NamedTuple):
    name: str
    service: str
    url: str


# Probed by the worker from inside the compose network.
CHECKS = (
    DemoCheck("demo-app health", "checkout", "http://demo-app:8000/health"),
    DemoCheck("api health", "demo-host", "http://api:8000/health"),
)


class DemoSlo(NamedTuple):
    name: str
    service: str
    kind: str
    target: float
    window_days: int
    latency_ms: int | None = None
    check: str | None = None


# The demo app fails about 0.5% of checkouts and answers in about 60 ms at p95, so these hold
# with room to spare until a fault runs for a long while.
SLOS = (
    DemoSlo("Checkout availability", "checkout", "availability", 99.0, 28),
    DemoSlo("Checkout latency", "checkout", "latency", 99.0, 28, latency_ms=500),
    DemoSlo("Demo app up", "checkout", "uptime", 99.9, 7, check="demo-app health"),
)


async def seed(database_url: str) -> None:
    engine = create_async_engine(database_url)
    async with engine.begin() as conn:
        await conn.execute(
            text(
                "INSERT INTO teams (name, group_email) VALUES (:name, :group_email) "
                "ON CONFLICT (name) DO NOTHING"
            ),
            [{"name": name, "group_email": email} for name, email in TEAMS.items()],
        )
        await conn.execute(
            text(
                "INSERT INTO users (email, display_name) VALUES (:email, :display_name) "
                "ON CONFLICT (email) DO NOTHING"
            ),
            [{"email": u.email, "display_name": u.display_name} for u in USERS],
        )
        # Only where no password is set yet, so a rerun never changes one.
        password = os.environ["DEMO_USER_PASSWORD"]
        await conn.execute(
            text(
                "UPDATE users SET password_hash = :hash "
                "WHERE email = :email AND password_hash IS NULL"
            ),
            [{"email": u.email, "hash": hash_password(password)} for u in USERS],
        )
        await conn.execute(
            text(
                "INSERT INTO user_roles (user_id, role) "
                "SELECT id, :role FROM users WHERE email = :email ON CONFLICT DO NOTHING"
            ),
            [{"email": u.email, "role": u.role.value} for u in USERS],
        )
        await conn.execute(
            text(
                "INSERT INTO memberships (user_id, team_id, is_lead) "
                "SELECT u.id, t.id, :is_lead FROM users u CROSS JOIN teams t "
                "WHERE u.email = :email AND t.name = :team ON CONFLICT DO NOTHING"
            ),
            [{"email": u.email, "team": u.team, "is_lead": u.is_lead} for u in USERS if u.team],
        )
        await conn.execute(
            text(
                "INSERT INTO services (name, team_id, description) "
                "SELECT :name, id, :description FROM teams WHERE name = :team "
                "ON CONFLICT (name) DO NOTHING"
            ),
            [s._asdict() for s in SERVICES],
        )
        await conn.execute(
            text(
                "INSERT INTO alert_rules "
                "(name, service_id, metric, comparator, threshold, duration_seconds, severity, "
                "kind) SELECT :name, id, :metric, :comparator, :threshold, :duration_seconds, "
                ":severity, :kind "
                # Names are unique among live rules only (0023), so the index is partial.
                "FROM services WHERE name = :service "
                "ON CONFLICT (name) WHERE deleted_at IS NULL DO NOTHING"
            ),
            [r._asdict() for r in RULES],
        )
        await conn.execute(
            text(
                "INSERT INTO uptime_checks (name, service_id, url) "
                "SELECT :name, id, :url FROM services WHERE name = :service "
                "ON CONFLICT (name) DO NOTHING"
            ),
            [c._asdict() for c in CHECKS],
        )
        await conn.execute(
            text(
                "INSERT INTO slos (name, service_id, kind, latency_ms, check_id, target, "
                "window_days) SELECT :name, s.id, :kind, :latency_ms, "
                "(SELECT id FROM uptime_checks WHERE name = :check), :target, :window_days "
                "FROM services s WHERE s.name = :service ON CONFLICT (name) DO NOTHING"
            ),
            [o._asdict() for o in SLOS],
        )
        # Each SLO's burn rule, as the API makes it; skipped once the SLO has a live one.
        await conn.execute(
            text(
                "INSERT INTO alert_rules (name, service_id, metric, comparator, threshold, "
                "duration_seconds, severity, kind, slo_id) SELECT o.name || ' budget burn', "
                "o.service_id, 'error budget burn', 'above', NULL, 0, 'P2', 'slo', o.id "
                "FROM slos o WHERE o.name = ANY(:names) AND NOT EXISTS "
                "(SELECT 1 FROM alert_rules r WHERE r.slo_id = o.id AND r.deleted_at IS NULL)"
            ),
            {"names": [o.name for o in SLOS]},
        )
        # Payments has a weekly rotation; Core Infrastructure has none, to show the no-on-call flag.
        await conn.execute(
            text(
                "INSERT INTO oncall_rotations (team_id, handover_local, time_zone, shift_days) "
                "SELECT id, '2026-01-05 09:00', 'UTC', 7 FROM teams WHERE name = :team "
                "ON CONFLICT DO NOTHING"
            ),
            {"team": PAYMENTS},
        )
        await conn.execute(
            text(
                "INSERT INTO oncall_members (team_id, position, user_id) "
                "SELECT t.id, :position, u.id FROM teams t CROSS JOIN users u "
                "WHERE t.name = :team AND u.email = :email ON CONFLICT DO NOTHING"
            ),
            [
                {"team": PAYMENTS, "position": i, "email": email}
                for i, email in enumerate(
                    ("developer@infrawatch.local", "developer2@infrawatch.local")
                )
            ],
        )
    await engine.dispose()


def main() -> None:
    asyncio.run(seed(os.environ["DATABASE_URL"]))
    print(
        f"Seeded {len(TEAMS)} teams, {len(USERS)} users, {len(SERVICES)} services, "
        f"{len(RULES)} alert rules, {len(CHECKS)} uptime checks and {len(SLOS)} SLOs."
    )


if __name__ == "__main__":
    main()
