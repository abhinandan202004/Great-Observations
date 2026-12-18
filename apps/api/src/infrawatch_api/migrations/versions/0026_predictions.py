"""AI predictions, feedback on them, and the shadow-mode switch (M12, ADR 0025 and 0027).

The worker writes a prediction with the evidence it was given, and either the provider's output
or the error that stopped it, never both. The API only reads them. ``ai_settings`` holds one row:
``shadow`` shows predictions to Admins alone until the accuracy gate is met.

Revision ID: 0026
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0026"
down_revision: str | None = "0025"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "predictions",
        sa.Column("id", sa.Uuid, primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column(
            "incident_id",
            sa.Uuid,
            sa.ForeignKey("incidents.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("kind", sa.Text, nullable=False),
        sa.Column("provider", sa.Text, nullable=False),
        sa.Column("model", sa.Text, nullable=True),  # null for the rule-based provider
        sa.Column("evidence", postgresql.JSONB, nullable=False),
        sa.Column("output", postgresql.JSONB, nullable=True),
        sa.Column("error", sa.Text, nullable=True),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
        ),
        sa.CheckConstraint(
            "kind IN ('rca', 'runbook_draft', 'comms_draft', 'threshold')",
            name="ck_predictions_kind",
        ),
        sa.CheckConstraint("(output IS NULL) <> (error IS NULL)", name="ck_predictions_outcome"),
    )
    # One root-cause analysis per incident and provider; drafts (M13) may be asked for again.
    op.create_index(
        "uq_predictions_rca",
        "predictions",
        ["incident_id", "provider"],
        unique=True,
        postgresql_where=sa.text("kind = 'rca'"),
    )

    op.create_table(
        "prediction_feedback",
        sa.Column(
            "prediction_id",
            sa.Uuid,
            sa.ForeignKey("predictions.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("user_id", sa.Uuid, sa.ForeignKey("users.id"), nullable=False),
        sa.Column("category", sa.Text, nullable=False),  # which ranked cause the vote is about
        sa.Column("vote", sa.Text, nullable=False),
        sa.Column("comment", sa.Text, nullable=False, server_default=""),
        sa.Column(
            "updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
        ),
        sa.PrimaryKeyConstraint("prediction_id", "user_id", "category"),
        sa.CheckConstraint("vote IN ('up', 'down')", name="ck_prediction_feedback_vote"),
    )

    op.create_table(
        "ai_settings",
        sa.Column("id", sa.Boolean, primary_key=True, server_default=sa.true()),
        sa.Column("mode", sa.Text, nullable=False, server_default="shadow"),
        sa.CheckConstraint("id", name="ck_ai_settings_single_row"),
        sa.CheckConstraint("mode IN ('shadow', 'live')", name="ck_ai_settings_mode"),
    )
    op.execute("INSERT INTO ai_settings DEFAULT VALUES")


def downgrade() -> None:
    op.drop_table("ai_settings")
    op.drop_table("prediction_feedback")
    op.drop_table("predictions")
