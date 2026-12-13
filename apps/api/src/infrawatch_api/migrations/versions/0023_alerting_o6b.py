"""Alerting O6b: editable and deletable rules, log rules, silences, generic webhooks.

A deleted rule keeps its row (past alerts and incidents name it), so names and the one auto
rule per metric are unique among live rules only. A log rule counts matching log lines: its
threshold is a line count and its metric is the fixed 'log lines'. A silence mutes the pages of
the alerts it covers; the alert itself is still made, marked with the silence.

Revision ID: 0023
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0023"
down_revision: str | None = "0022"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

KINDS_0017 = (
    "kind IN ('threshold', 'anomaly', 'absence') "
    "AND (kind = 'threshold') = (threshold IS NOT NULL) AND (kind = 'anomaly' OR NOT auto) "
    "AND (kind <> 'absence' OR duration_seconds > 0)"
)
COMPARATOR_0017 = (
    "comparator IN ('above', 'below') OR (kind IN ('anomaly', 'absence') AND comparator = 'either')"
)


def upgrade() -> None:
    op.add_column("alert_rules", sa.Column("deleted_at", sa.DateTime(timezone=True)))
    op.add_column("alert_rules", sa.Column("log_levels", postgresql.ARRAY(sa.Text)))
    op.add_column("alert_rules", sa.Column("log_query", sa.Text))
    op.drop_constraint("alert_rules_name_key", "alert_rules")
    op.create_index(
        "uq_alert_rules_name",
        "alert_rules",
        ["name"],
        unique=True,
        postgresql_where=sa.text("deleted_at IS NULL"),
    )
    op.drop_index("uq_alert_rules_auto", "alert_rules")
    op.create_index(
        "uq_alert_rules_auto",
        "alert_rules",
        ["service_id", "metric"],
        unique=True,
        postgresql_where=sa.text("auto AND deleted_at IS NULL"),
    )
    op.drop_constraint("ck_alert_rules_kind", "alert_rules")
    op.create_check_constraint(
        "ck_alert_rules_kind",
        "alert_rules",
        "kind IN ('threshold', 'anomaly', 'absence', 'log') "
        "AND (kind IN ('threshold', 'log')) = (threshold IS NOT NULL) "
        "AND (kind = 'anomaly' OR NOT auto) "
        "AND (kind <> 'absence' OR duration_seconds > 0) "
        "AND (kind <> 'log' OR (duration_seconds > 0 AND threshold >= 0 "
        "AND metric = 'log lines' AND (cardinality(log_levels) > 0 OR log_query IS NOT NULL)))",
    )
    op.drop_constraint("ck_alert_rules_comparator", "alert_rules")
    op.create_check_constraint(
        "ck_alert_rules_comparator",
        "alert_rules",
        "(comparator IN ('above', 'below') AND kind <> 'log') "
        "OR (kind = 'log' AND comparator = 'above') "
        "OR (kind IN ('anomaly', 'absence') AND comparator = 'either')",
    )

    op.create_table(
        "silences",
        sa.Column("id", sa.Uuid, primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("service_id", sa.Uuid, sa.ForeignKey("services.id"), nullable=False),
        sa.Column("rule_id", sa.Uuid, sa.ForeignKey("alert_rules.id"), nullable=True),
        # Labels a series must carry to be silenced, as in the explorer's key=value matches.
        sa.Column("match", postgresql.JSONB, nullable=False, server_default="{}"),
        sa.Column("starts_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("ends_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("reason", sa.Text, nullable=False),
        sa.Column("created_by", sa.Uuid, sa.ForeignKey("users.id"), nullable=False),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
        ),
        sa.CheckConstraint("ends_at > starts_at", name="ck_silences_window"),
    )
    op.create_index("ix_silences_service_ends", "silences", ["service_id", "ends_at"])
    op.add_column(
        "alerts", sa.Column("silence_id", sa.Uuid, sa.ForeignKey("silences.id"), nullable=True)
    )

    op.drop_constraint("ck_notification_channels_kind", "notification_channels")
    op.create_check_constraint(
        "ck_notification_channels_kind",
        "notification_channels",
        "kind IN ('slack', 'teams', 'webhook')",
    )
    op.add_column(
        "notification_channels",
        sa.Column("min_severity", sa.Text, nullable=False, server_default="P2"),
    )
    op.create_check_constraint(
        "ck_notification_channels_min_severity",
        "notification_channels",
        "min_severity IN ('P1', 'P2', 'P3', 'P4')",
    )
    # The HMAC signing key of a generic webhook; chat webhooks carry their secret in the URL.
    op.add_column("notification_channels", sa.Column("secret", sa.Text))
    op.create_check_constraint(
        "ck_notification_channels_secret",
        "notification_channels",
        "(kind = 'webhook') = (secret IS NOT NULL)",
    )


def downgrade() -> None:
    op.execute("DELETE FROM notification_channels WHERE kind = 'webhook'")
    op.drop_constraint("ck_notification_channels_secret", "notification_channels")
    op.drop_column("notification_channels", "secret")
    op.drop_constraint("ck_notification_channels_min_severity", "notification_channels")
    op.drop_column("notification_channels", "min_severity")
    op.drop_constraint("ck_notification_channels_kind", "notification_channels")
    op.create_check_constraint(
        "ck_notification_channels_kind", "notification_channels", "kind IN ('slack', 'teams')"
    )

    op.drop_column("alerts", "silence_id")
    op.drop_table("silences")

    logs = "SELECT id FROM alert_rules WHERE kind = 'log'"
    op.execute(f"DELETE FROM threshold_proposals WHERE rule_id IN ({logs})")  # noqa: S608
    op.execute(f"DELETE FROM alerts WHERE rule_id IN ({logs})")  # noqa: S608
    op.execute("DELETE FROM alert_rules WHERE kind = 'log'")
    op.drop_constraint("ck_alert_rules_comparator", "alert_rules")
    op.create_check_constraint("ck_alert_rules_comparator", "alert_rules", COMPARATOR_0017)
    op.drop_constraint("ck_alert_rules_kind", "alert_rules")
    op.create_check_constraint("ck_alert_rules_kind", "alert_rules", KINDS_0017)
    op.drop_index("uq_alert_rules_auto", "alert_rules")
    op.create_index(
        "uq_alert_rules_auto",
        "alert_rules",
        ["service_id", "metric"],
        unique=True,
        postgresql_where=sa.text("auto"),
    )
    # A deleted rule's name may have been reused; the older row gives way.
    op.execute(
        "UPDATE alert_rules SET name = name || ' (deleted ' || id || ')' "
        "WHERE deleted_at IS NOT NULL"
    )
    op.drop_index("uq_alert_rules_name", "alert_rules")
    op.create_unique_constraint("alert_rules_name_key", "alert_rules", ["name"])
    op.drop_column("alert_rules", "log_query")
    op.drop_column("alert_rules", "log_levels")
    op.drop_column("alert_rules", "deleted_at")
