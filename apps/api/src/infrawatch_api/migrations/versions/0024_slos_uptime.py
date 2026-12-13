"""SLOs and uptime checks (O7).

An uptime check is probed by the worker, which writes each result as the metric samples
``uptime_up`` and ``uptime_response_ms`` and keeps the last one on the check for the list.
An SLO is good events over total events in a rolling window. The worker keeps its per-minute
counts in ``slo_minutes``, because spans live only a week and windows run up to 30 days.
Each SLO owns one alert rule of kind ``slo`` that fires when its error budget burns too fast.

Revision ID: 0024
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0024"
down_revision: str | None = "0023"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

KINDS_0023 = (
    "kind IN ('threshold', 'anomaly', 'absence', 'log') "
    "AND (kind IN ('threshold', 'log')) = (threshold IS NOT NULL) "
    "AND (kind = 'anomaly' OR NOT auto) "
    "AND (kind <> 'absence' OR duration_seconds > 0) "
    "AND (kind <> 'log' OR (duration_seconds > 0 AND threshold >= 0 "
    "AND metric = 'log lines' AND (cardinality(log_levels) > 0 OR log_query IS NOT NULL)))"
)
COMPARATOR_0023 = (
    "(comparator IN ('above', 'below') AND kind <> 'log') "
    "OR (kind = 'log' AND comparator = 'above') "
    "OR (kind IN ('anomaly', 'absence') AND comparator = 'either')"
)


def _now() -> sa.Column:  # type: ignore[type-arg]
    return sa.Column(
        "created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
    )


def upgrade() -> None:
    op.create_table(
        "uptime_checks",
        sa.Column("id", sa.Uuid, primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("name", sa.Text, nullable=False, unique=True),
        sa.Column("service_id", sa.Uuid, sa.ForeignKey("services.id"), nullable=False),
        sa.Column("url", sa.Text, nullable=False),
        # '2xx', '3xx', or one exact status code such as '204'.
        sa.Column("expected_status", sa.Text, nullable=False, server_default="2xx"),
        sa.Column("body_contains", sa.Text),
        sa.Column("interval_seconds", sa.Integer, nullable=False, server_default="60"),
        sa.Column("timeout_seconds", sa.Integer, nullable=False, server_default="10"),
        sa.Column("enabled", sa.Boolean, nullable=False, server_default=sa.true()),
        _now(),
        sa.Column("last_checked_at", sa.DateTime(timezone=True)),
        sa.Column("last_up", sa.Boolean),
        sa.Column("last_status", sa.Integer),
        sa.Column("last_ms", sa.Float),
        sa.Column("last_error", sa.Text),
        sa.CheckConstraint(
            "expected_status ~ '^([23]xx|[1-5][0-9][0-9])$'", name="ck_uptime_checks_status"
        ),
        sa.CheckConstraint("interval_seconds IN (30, 60, 300)", name="ck_uptime_checks_interval"),
        sa.CheckConstraint("timeout_seconds BETWEEN 1 AND 30", name="ck_uptime_checks_timeout"),
    )

    op.create_table(
        "slos",
        sa.Column("id", sa.Uuid, primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("name", sa.Text, nullable=False, unique=True),
        sa.Column("service_id", sa.Uuid, sa.ForeignKey("services.id"), nullable=False),
        sa.Column("kind", sa.Text, nullable=False),
        sa.Column("operation", sa.Text),  # availability and latency: one operation, or all
        sa.Column("latency_ms", sa.Integer),
        sa.Column("check_id", sa.Uuid, sa.ForeignKey("uptime_checks.id")),
        sa.Column("target", sa.Numeric(6, 3), nullable=False),  # percent of events that are good
        sa.Column("window_days", sa.Integer, nullable=False),
        _now(),
        sa.CheckConstraint(
            "kind IN ('availability', 'latency', 'uptime') "
            "AND (kind = 'latency') = (latency_ms IS NOT NULL) "
            "AND (kind = 'uptime') = (check_id IS NOT NULL) "
            "AND (kind <> 'uptime' OR operation IS NULL) "
            "AND (latency_ms IS NULL OR latency_ms > 0)",
            name="ck_slos_kind",
        ),
        sa.CheckConstraint("target >= 50 AND target < 100", name="ck_slos_target"),
        sa.CheckConstraint("window_days IN (7, 28, 30)", name="ck_slos_window"),
    )

    op.create_table(
        "slo_minutes",
        sa.Column("slo_id", sa.Uuid, sa.ForeignKey("slos.id", ondelete="CASCADE"), nullable=False),
        sa.Column("minute", sa.DateTime(timezone=True), nullable=False),
        sa.Column("good", sa.BigInteger, nullable=False),
        sa.Column("total", sa.BigInteger, nullable=False),
        sa.PrimaryKeyConstraint("slo_id", "minute"),
        sa.CheckConstraint("good >= 0 AND good <= total", name="ck_slo_minutes_counts"),
    )
    op.execute("SELECT create_hypertable('slo_minutes', by_range('minute', INTERVAL '7 days'))")
    op.execute("SELECT add_retention_policy('slo_minutes', INTERVAL '90 days')")

    # An SLO's burn rule. Deleting the SLO soft-deletes its rule first, then clears the link.
    op.add_column(
        "alert_rules",
        sa.Column("slo_id", sa.Uuid, sa.ForeignKey("slos.id", ondelete="SET NULL")),
    )
    op.create_check_constraint(
        "ck_alert_rules_slo",
        "alert_rules",
        "(slo_id IS NULL OR kind = 'slo') "
        "AND (kind <> 'slo' OR slo_id IS NOT NULL OR deleted_at IS NOT NULL)",
    )
    op.create_index(
        "uq_alert_rules_slo",
        "alert_rules",
        ["slo_id"],
        unique=True,
        postgresql_where=sa.text("deleted_at IS NULL"),
    )
    op.drop_constraint("ck_alert_rules_kind", "alert_rules")
    op.create_check_constraint(
        "ck_alert_rules_kind",
        "alert_rules",
        KINDS_0023.replace("'log')", "'log', 'slo')", 1)
        + " AND (kind <> 'slo' OR (metric = 'error budget burn' AND duration_seconds = 0))",
    )
    op.drop_constraint("ck_alert_rules_comparator", "alert_rules")
    op.create_check_constraint(
        "ck_alert_rules_comparator",
        "alert_rules",
        "(comparator IN ('above', 'below') AND kind NOT IN ('log', 'slo')) "
        "OR (kind IN ('log', 'slo') AND comparator = 'above') "
        "OR (kind IN ('anomaly', 'absence') AND comparator = 'either')",
    )


def downgrade() -> None:
    slo_rules = "SELECT id FROM alert_rules WHERE kind = 'slo'"
    op.execute(f"DELETE FROM threshold_proposals WHERE rule_id IN ({slo_rules})")  # noqa: S608
    op.execute(f"DELETE FROM alerts WHERE rule_id IN ({slo_rules})")  # noqa: S608
    op.execute(f"DELETE FROM silences WHERE rule_id IN ({slo_rules})")  # noqa: S608
    op.execute("DELETE FROM alert_rules WHERE kind = 'slo'")
    op.drop_constraint("ck_alert_rules_comparator", "alert_rules")
    op.create_check_constraint("ck_alert_rules_comparator", "alert_rules", COMPARATOR_0023)
    op.drop_constraint("ck_alert_rules_kind", "alert_rules")
    op.create_check_constraint("ck_alert_rules_kind", "alert_rules", KINDS_0023)
    op.drop_index("uq_alert_rules_slo", "alert_rules")
    op.drop_constraint("ck_alert_rules_slo", "alert_rules")
    op.drop_column("alert_rules", "slo_id")
    op.drop_table("slo_minutes")
    op.drop_table("slos")
    op.drop_table("uptime_checks")
