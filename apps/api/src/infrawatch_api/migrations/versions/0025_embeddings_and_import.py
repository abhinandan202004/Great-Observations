"""Embeddings for similar-incident search, and imported incidents (M11, ADR 0026).

One row per incident and per approved runbook version, per model: ``version_id`` is null for
the incident's own text. The worker fills the table; the API only reads it.
``incidents.import_ref`` is the source system's id for an imported incident, so an import
run twice stores each incident once.

Revision ID: 0025
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0025"
down_revision: str | None = "0024"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column("incidents", sa.Column("import_ref", sa.Text, nullable=True, unique=True))
    op.execute(
        "CREATE TABLE embeddings ("
        " incident_id uuid NOT NULL REFERENCES incidents (id) ON DELETE CASCADE,"
        " version_id bigint REFERENCES runbook_versions (id) ON DELETE CASCADE,"
        " model text NOT NULL,"
        " embedding vector(384) NOT NULL,"
        " created_at timestamptz NOT NULL DEFAULT now(),"
        " CONSTRAINT uq_embeddings UNIQUE NULLS NOT DISTINCT (incident_id, version_id, model))"
    )
    op.execute(
        "CREATE INDEX ix_embeddings_cosine ON embeddings USING hnsw (embedding vector_cosine_ops)"
    )


def downgrade() -> None:
    op.drop_table("embeddings")
    op.drop_column("incidents", "import_ref")
