"""Embeddings for similar-incident search (ADR 0026).

Each pass embeds incidents, and approved runbook versions, that have no vector for the model
yet. Approving a runbook therefore queues it with no queue of its own; with the job every 5 s
a newly approved runbook is retrievable within 30 s (G5.6).

``python -m infrawatch_worker.embeddings --download`` fetches the model into
``FASTEMBED_CACHE_PATH``; the worker image runs it at build time, so a start never downloads.
"""

import asyncio
import sys
from collections.abc import Callable, Sequence
from functools import cache

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncConnection

from infrawatch_core.embedding import MODEL, incident_text, runbook_text, vector_literal

Embed = Callable[[Sequence[str]], list[list[float]]]
BATCH = 64  # about a second of CPU per pass; a large import drains over several passes

INCIDENTS = text(
    "SELECT i.id, s.name AS service, i.title, i.impact, i.description FROM incidents i "
    "JOIN services s ON s.id = i.service_id WHERE NOT EXISTS (SELECT 1 FROM embeddings e "
    "WHERE e.incident_id = i.id AND e.version_id IS NULL AND e.model = :model) "
    "ORDER BY i.raised_at LIMIT :batch"
)
RUNBOOKS = text(
    "SELECT v.id, v.incident_id, v.root_cause_category, v.root_cause, v.contributing_factors, "
    "v.remediation FROM runbook_versions v WHERE EXISTS (SELECT 1 FROM runbook_reviews r "
    "WHERE r.version_id = v.id AND r.decision = 'approved') AND NOT EXISTS (SELECT 1 "
    "FROM embeddings e WHERE e.version_id = v.id AND e.model = :model) ORDER BY v.id LIMIT :batch"
)
INSERT = text(
    "INSERT INTO embeddings (incident_id, version_id, model, embedding) "
    "VALUES (:incident, :version, :model, CAST(:embedding AS vector)) ON CONFLICT DO NOTHING"
)


@cache
def _model():  # type: ignore[no-untyped-def]  # fastembed ships no type hints
    from fastembed import TextEmbedding  # heavy; only the worker loads it

    return TextEmbedding(MODEL)


def local_model(texts: Sequence[str]) -> list[list[float]]:
    return [vector.tolist() for vector in _model().embed(list(texts))]


async def embed_pending(conn: AsyncConnection, embed: Embed) -> int:
    params = {"model": MODEL, "batch": BATCH}
    incidents = (await conn.execute(INCIDENTS, params)).all()
    runbooks = (await conn.execute(RUNBOOKS, params)).all()
    rows = [
        (i.id, None, incident_text(i.service, i.title, i.impact, i.description)) for i in incidents
    ]
    rows += [
        (
            r.incident_id,
            r.id,
            runbook_text(
                r.root_cause_category, r.root_cause, r.contributing_factors, r.remediation
            ),
        )
        for r in runbooks
    ]
    if not rows:
        return 0
    # The model is CPU-bound: off the event loop, so the other jobs keep their pace.
    vectors = await asyncio.to_thread(embed, [body for _, _, body in rows])
    await conn.execute(
        INSERT,
        [
            {
                "incident": incident,
                "version": version,
                "model": MODEL,
                "embedding": vector_literal(v),
            }
            for (incident, version, _), v in zip(rows, vectors, strict=True)
        ],
    )
    return len(rows)


if __name__ == "__main__":
    if sys.argv[1:] != ["--download"]:
        sys.exit("usage: python -m infrawatch_worker.embeddings --download")
    local_model(["warm up"])
    print(f"Embedding model {MODEL} is ready.")
