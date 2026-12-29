"""ServiceNow synchronisation (M16, G7, ADR 0028).

One link per synchronised incident. The worker compares what it last sent and last saw with how
things are now, so the link row is the queue: a failed call leaves it due again. ``enabled`` is
off until an Admin turns the synchronisation on.

Revision ID: 0029
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0029"
down_revision: str | None = "0028"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "servicenow_settings",
        sa.Column("id", sa.Boolean, primary_key=True, server_default=sa.true()),
        sa.Column("enabled", sa.Boolean, nullable=False, server_default=sa.false()),
        # How the worker's latest look at ServiceNow went.
        sa.Column("checked_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("last_error", sa.Text, nullable=True),
        sa.CheckConstraint("id", name="ck_servicenow_settings_single_row"),
    )
    op.execute("INSERT INTO servicenow_settings DEFAULT VALUES")
    op.create_table(
        "servicenow_links",
        sa.Column(
            "incident_id",
            sa.Uuid,
            sa.ForeignKey("incidents.id", ondelete="CASCADE"),
            primary_key=True,
        ),
        sa.Column("record_id", sa.Text, nullable=True),  # ServiceNow's sys_id
        sa.Column("record_number", sa.Text, nullable=True),
        sa.Column("sent_status", sa.Text, nullable=True),
        sa.Column("sent_severity", sa.Text, nullable=True),
        sa.Column("remote_state", sa.Text, nullable=True),
        sa.Column("attempts", sa.Integer, nullable=False, server_default="0"),
        sa.Column(
            "next_attempt_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.Column("last_error", sa.Text, nullable=True),
    )
    # Every status event names its actor, so ServiceNow's changes need one. With no password and
    # no role it can neither sign in nor do anything through the API.
    op.execute(
        "INSERT INTO users (email, display_name) "
        "VALUES ('servicenow@infrawatch.invalid', 'ServiceNow') ON CONFLICT (email) DO NOTHING"
    )


def downgrade() -> None:
    # The user stays: status events may name it.
    op.drop_table("servicenow_links")
    op.drop_table("servicenow_settings")
