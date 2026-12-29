"""Services that have gone quiet (M15, G6.10).

The worker's staleness job keeps one row per service and reason while it applies, and deletes
the row when it clears. ``last_seen`` is when that kind of record last arrived, null for never;
it is kept here because the telemetry itself expires.

Revision ID: 0028
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0028"
down_revision: str | None = "0027"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "service_flags",
        sa.Column(
            "service_id",
            sa.Uuid,
            sa.ForeignKey("services.id", ondelete="CASCADE"),
            primary_key=True,
        ),
        sa.Column("reason", sa.Text, primary_key=True),
        sa.Column("last_seen", sa.DateTime(timezone=True), nullable=True),
        sa.Column(
            "flagged_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
        ),
        sa.CheckConstraint(
            "reason IN ('telemetry', 'change', 'runbook')", name="ck_service_flags_reason"
        ),
    )


def downgrade() -> None:
    op.drop_table("service_flags")
