"""Server health: absence rules (a series that stops reporting) and editable health thresholds.

Revision ID: 0017
"""

from collections.abc import Sequence

from alembic import op

revision: str = "0017"
down_revision: str | None = "0016"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

# The same values as infrawatch_core.health.DEFAULT.
DEFAULT_HEALTH = (
    '{"cpu_percent": {"warning": 80, "critical": 95}, '
    '"memory_percent": {"warning": 85, "critical": 95}, '
    '"disk_percent": {"warning": 85, "critical": 95}, '
    '"load_per_core": {"warning": 1.5, "critical": 3}, '
    '"down_after_seconds": 60}'
)


def upgrade() -> None:
    op.drop_constraint("ck_alert_rules_comparator", "alert_rules")
    op.create_check_constraint(
        "ck_alert_rules_comparator",
        "alert_rules",
        "comparator IN ('above', 'below') "
        "OR (kind IN ('anomaly', 'absence') AND comparator = 'either')",
    )
    op.drop_constraint("ck_alert_rules_kind", "alert_rules")
    op.create_check_constraint(
        "ck_alert_rules_kind",
        "alert_rules",
        "kind IN ('threshold', 'anomaly', 'absence') "
        "AND (kind = 'threshold') = (threshold IS NOT NULL) AND (kind = 'anomaly' OR NOT auto) "
        "AND (kind <> 'absence' OR duration_seconds > 0)",
    )
    op.execute(
        "ALTER TABLE alerting_settings "
        f"ADD COLUMN host_health jsonb NOT NULL DEFAULT '{DEFAULT_HEALTH}'"
    )


def downgrade() -> None:
    op.execute("ALTER TABLE alerting_settings DROP COLUMN host_health")
    absence = "SELECT id FROM alert_rules WHERE kind = 'absence'"
    op.execute(f"DELETE FROM alerts WHERE rule_id IN ({absence})")  # noqa: S608
    op.execute("DELETE FROM alert_rules WHERE kind = 'absence'")
    op.drop_constraint("ck_alert_rules_kind", "alert_rules")
    op.create_check_constraint(
        "ck_alert_rules_kind",
        "alert_rules",
        "kind IN ('threshold', 'anomaly') AND (kind = 'threshold') = (threshold IS NOT NULL) "
        "AND (kind = 'anomaly' OR NOT auto)",
    )
    op.drop_constraint("ck_alert_rules_comparator", "alert_rules")
    op.create_check_constraint(
        "ck_alert_rules_comparator",
        "alert_rules",
        "comparator IN ('above', 'below') OR (kind = 'anomaly' AND comparator = 'either')",
    )
