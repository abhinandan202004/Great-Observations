"""AI drafts and AI threshold proposals on request, and stakeholder updates (M13, G6.6, G2.5).

``ai_requests`` is the queue between the API and the worker, and holds the answer: a person asks
for a runbook draft, a stakeholder-update draft or a threshold proposal; the worker writes the
draft (or, for a threshold, the proposal's id) into ``output``, or the error that stopped it,
never both. A draft is never saved as a runbook or sent by itself. ``stakeholder_updates`` keeps
every update a person sent, with the draft it started from, if any.

Revision ID: 0027
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0027"
down_revision: str | None = "0026"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "ai_requests",
        sa.Column("id", sa.Uuid, primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("kind", sa.Text, nullable=False),
        sa.Column(
            "incident_id",
            sa.Uuid,
            sa.ForeignKey("incidents.id", ondelete="CASCADE"),
            nullable=True,
        ),
        sa.Column(
            "rule_id", sa.Uuid, sa.ForeignKey("alert_rules.id", ondelete="CASCADE"), nullable=True
        ),
        sa.Column("requested_by", sa.Uuid, sa.ForeignKey("users.id"), nullable=False),
        sa.Column(
            "requested_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
        ),
        # What the draft is written from, as the API saw it when asked: kept for the record.
        sa.Column("input", postgresql.JSONB, nullable=False, server_default="{}"),
        sa.Column("provider", sa.Text, nullable=True),  # set with the answer
        sa.Column("model", sa.Text, nullable=True),
        sa.Column("output", postgresql.JSONB, nullable=True),
        sa.Column("error", sa.Text, nullable=True),
        sa.Column("answered_at", sa.DateTime(timezone=True), nullable=True),
        sa.CheckConstraint(
            "kind IN ('runbook_draft', 'update_draft', 'threshold')", name="ck_ai_requests_kind"
        ),
        sa.CheckConstraint(
            "(kind = 'threshold') = (rule_id IS NOT NULL) "
            "AND (kind = 'threshold') = (incident_id IS NULL)",
            name="ck_ai_requests_subject",
        ),
        # Waiting: neither; answered: exactly one of output and error.
        sa.CheckConstraint(
            "(answered_at IS NULL AND output IS NULL AND error IS NULL) OR "
            "(answered_at IS NOT NULL AND (output IS NULL) <> (error IS NULL))",
            name="ck_ai_requests_answer",
        ),
    )
    op.create_index(
        "ix_ai_requests_waiting",
        "ai_requests",
        ["requested_at"],
        postgresql_where=sa.text("answered_at IS NULL"),
    )
    op.create_index("ix_ai_requests_incident", "ai_requests", ["incident_id", "kind"])

    op.create_table(
        "stakeholder_updates",
        sa.Column("id", sa.Uuid, primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column(
            "incident_id",
            sa.Uuid,
            sa.ForeignKey("incidents.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("subject", sa.Text, nullable=False),
        sa.Column("body", sa.Text, nullable=False),
        sa.Column(
            "draft_id",
            sa.Uuid,
            sa.ForeignKey("ai_requests.id", ondelete="SET NULL"),
            nullable=True,
        ),
        sa.Column("sent_by", sa.Uuid, sa.ForeignKey("users.id"), nullable=False),
        sa.Column(
            "sent_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
        ),
    )
    op.create_index("ix_stakeholder_updates_incident", "stakeholder_updates", ["incident_id"])


def downgrade() -> None:
    op.drop_table("stakeholder_updates")
    op.drop_table("ai_requests")
