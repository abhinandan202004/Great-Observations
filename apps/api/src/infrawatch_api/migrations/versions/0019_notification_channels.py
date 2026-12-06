"""Slack and Teams channels per team, delivered through the outbox.

An outbox row with a channel is a webhook post of its ``payload``; one without is an email.

Revision ID: 0019
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0019"
down_revision: str | None = "0018"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "notification_channels",
        sa.Column("id", sa.Uuid, primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column(
            "team_id", sa.Uuid, sa.ForeignKey("teams.id", ondelete="CASCADE"), nullable=False
        ),
        sa.Column("name", sa.Text, nullable=False),
        sa.Column("kind", sa.Text, nullable=False),
        sa.Column("url", sa.Text, nullable=False),  # a secret: the API only ever shows it masked
        sa.Column("enabled", sa.Boolean, nullable=False, server_default=sa.true()),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
        ),
        sa.UniqueConstraint("team_id", "name", name="uq_notification_channels_team_name"),
        sa.CheckConstraint("kind IN ('slack', 'teams')", name="ck_notification_channels_kind"),
    )
    op.add_column(
        "outbox",
        sa.Column(
            "channel_id",
            sa.Uuid,
            sa.ForeignKey("notification_channels.id", ondelete="CASCADE"),
            nullable=True,
        ),
    )
    op.add_column("outbox", sa.Column("payload", postgresql.JSONB, nullable=True))
    op.create_check_constraint(
        "ck_outbox_webhook_payload", "outbox", "(channel_id IS NULL) = (payload IS NULL)"
    )
    op.create_index("ix_outbox_channel", "outbox", ["channel_id", "id"])


def downgrade() -> None:
    op.execute("DELETE FROM outbox WHERE channel_id IS NOT NULL")
    op.drop_index("ix_outbox_channel", "outbox")
    op.drop_constraint("ck_outbox_webhook_payload", "outbox")
    op.drop_column("outbox", "payload")
    op.drop_column("outbox", "channel_id")
    op.drop_table("notification_channels")
