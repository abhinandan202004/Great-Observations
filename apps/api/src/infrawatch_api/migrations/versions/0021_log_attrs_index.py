"""Log attributes are searchable: the logs explorer filters on ``attrs @> {...}``.

Revision ID: 0021
"""

from collections.abc import Sequence

from alembic import op

revision: str = "0021"
down_revision: str | None = "0020"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.execute("CREATE INDEX ix_log_entries_attrs ON log_entries USING gin (attrs jsonb_path_ops)")


def downgrade() -> None:
    op.execute("DROP INDEX ix_log_entries_attrs")
