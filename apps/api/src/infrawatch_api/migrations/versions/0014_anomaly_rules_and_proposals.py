"""Anomaly rules beside threshold rules, the automatic-anomaly switch, and threshold proposals.

Revision ID: 0014
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0014"
down_revision: str | None = "0013"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        "alert_rules", sa.Column("kind", sa.Text, nullable=False, server_default="threshold")
    )
    # Created by the worker for a metric no rule watches, while automatic anomalies are on.
    op.add_column(
        "alert_rules", sa.Column("auto", sa.Boolean, nullable=False, server_default=sa.false())
    )
    op.alter_column("alert_rules", "threshold", nullable=True)
    op.drop_constraint("ck_alert_rules_comparator", "alert_rules")
    op.create_check_constraint(
        "ck_alert_rules_comparator",
        "alert_rules",
        "comparator IN ('above', 'below') OR (kind = 'anomaly' AND comparator = 'either')",
    )
    op.create_check_constraint(
        "ck_alert_rules_kind",
        "alert_rules",
        "kind IN ('threshold', 'anomaly') AND (kind = 'threshold') = (threshold IS NOT NULL) "
        "AND (kind = 'anomaly' OR NOT auto)",
    )
    op.create_index(
        "uq_alert_rules_auto",
        "alert_rules",
        ["service_id", "metric"],
        unique=True,
        postgresql_where=sa.text("auto"),
    )

    op.create_table(
        "alerting_settings",
        sa.Column("id", sa.Boolean, primary_key=True, server_default=sa.true()),
        sa.Column("auto_anomaly", sa.Boolean, nullable=False, server_default=sa.false()),
        sa.CheckConstraint("id", name="ck_alerting_settings_single_row"),
    )
    op.execute("INSERT INTO alerting_settings DEFAULT VALUES")

    op.create_table(
        "threshold_proposals",
        sa.Column("id", sa.Uuid, primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("rule_id", sa.Uuid, sa.ForeignKey("alert_rules.id"), nullable=False),
        sa.Column("threshold", sa.Float, nullable=False),
        sa.Column("basis", sa.Text, nullable=False),
        sa.Column("recommender", sa.Text, nullable=False),
        sa.Column(
            "proposed_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
        ),
        sa.Column("state", sa.Text, nullable=False, server_default="pending"),
        sa.Column("decided_by", sa.Uuid, sa.ForeignKey("users.id"), nullable=True),
        sa.Column("decided_at", sa.DateTime(timezone=True), nullable=True),
        sa.CheckConstraint(
            "state IN ('pending', 'approved', 'rejected')", name="ck_threshold_proposals_state"
        ),
        sa.CheckConstraint(
            "(state = 'pending') = (decided_by IS NULL)", name="ck_threshold_proposals_decided"
        ),
    )
    # At most one proposal waiting per rule: a fresh one replaces it.
    op.create_index(
        "uq_threshold_proposals_one_pending",
        "threshold_proposals",
        ["rule_id"],
        unique=True,
        postgresql_where=sa.text("state = 'pending'"),
    )


def downgrade() -> None:
    op.drop_table("threshold_proposals")
    op.drop_table("alerting_settings")
    op.drop_index("uq_alert_rules_auto", "alert_rules")
    # Anomaly rules have no threshold, so this stops at NOT NULL while any exist: alert history
    # is never deleted to make a downgrade fit.
    op.drop_constraint("ck_alert_rules_kind", "alert_rules")
    op.drop_constraint("ck_alert_rules_comparator", "alert_rules")
    op.create_check_constraint(
        "ck_alert_rules_comparator", "alert_rules", "comparator IN ('above', 'below')"
    )
    op.alter_column("alert_rules", "threshold", nullable=False)
    op.drop_column("alert_rules", "auto")
    op.drop_column("alert_rules", "kind")
