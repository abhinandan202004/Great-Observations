"""Span indexes for trace search and the service map (O5).

Root spans by time list the newest traces; (trace_id, parent_span_id) finds a client span's
child in another service, which is what draws the map's edges. A single trace is already read
through the primary key, which leads with trace_id.

Revision ID: 0022
"""

from collections.abc import Sequence

from alembic import op

revision: str = "0022"
down_revision: str | None = "0021"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.execute(
        "CREATE INDEX ix_spans_roots ON spans (start_time DESC) WHERE parent_span_id IS NULL"
    )
    op.execute("CREATE INDEX ix_spans_parent ON spans (trace_id, parent_span_id)")


def downgrade() -> None:
    op.execute("DROP INDEX ix_spans_parent")
    op.execute("DROP INDEX ix_spans_roots")
