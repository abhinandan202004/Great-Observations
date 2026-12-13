"""Similar incidents (G6.1): the closest past incidents by their text and approved runbooks.

The worker embeds every incident and approved runbook version (ADR 0026); this only reads.
An earlier incident scores by its own text or by any approved runbook of its, whichever is
closer, so a recorded root cause makes an old incident easier to find. Only resolved and
closed incidents count as past: open ones have no answer to offer yet.
"""

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Request, status
from pydantic import BaseModel
from sqlalchemy import text

from infrawatch_api.access import require
from infrawatch_core.embedding import MODEL
from infrawatch_core.policy import Capability
from infrawatch_core.runbook import RootCause

router = APIRouter(tags=["similar"])
SHOWN = 5
CANDIDATES = 50  # nearest vectors taken from the index before they are grouped by incident

SIMILAR = text(
    "WITH me AS (SELECT e.embedding, i.raised_at FROM embeddings e "
    "JOIN incidents i ON i.id = e.incident_id WHERE e.incident_id = :id "
    "AND e.version_id IS NULL AND e.model = :model), "
    "near AS (SELECT o.incident_id, 1 - (o.embedding <=> (SELECT embedding FROM me)) AS score "
    "FROM embeddings o JOIN incidents p ON p.id = o.incident_id WHERE o.model = :model "
    "AND o.incident_id <> :id AND p.status IN ('resolved', 'closed') "
    "ORDER BY o.embedding <=> (SELECT embedding FROM me) LIMIT :candidates) "
    "SELECT i.id, i.number, i.title, i.status, max(n.score) AS score, "
    "(SELECT v.root_cause_category FROM runbook_versions v JOIN runbook_reviews r "
    "ON r.version_id = v.id AND r.decision = 'approved' WHERE v.incident_id = i.id "
    "ORDER BY v.version DESC LIMIT 1) AS category "
    "FROM near n JOIN incidents i ON i.id = n.incident_id "
    "WHERE i.raised_at <= (SELECT raised_at FROM me) "
    "GROUP BY i.id ORDER BY score DESC LIMIT :shown"
)


class SimilarIncident(BaseModel):
    id: UUID
    number: int
    title: str
    status: str
    score: float  # cosine similarity, 0 to 1 in practice
    category: RootCause | None  # the approved runbook's root cause, if one exists


class SimilarOut(BaseModel):
    ready: bool  # false until the worker has embedded this incident, a few seconds after raise
    incidents: list[SimilarIncident]


@router.get(
    "/incidents/{incident_id}/similar",
    dependencies=[Depends(require(Capability.VIEW_INCIDENT_DETAIL))],
)
async def similar_incidents(incident_id: UUID, request: Request) -> SimilarOut:
    async with request.app.state.engine.connect() as conn:
        ready = (
            await conn.execute(
                text(
                    "SELECT EXISTS (SELECT 1 FROM embeddings WHERE incident_id = i.id "
                    "AND version_id IS NULL AND model = :model) FROM incidents i WHERE i.id = :id"
                ),
                {"id": incident_id, "model": MODEL},
            )
        ).scalar_one_or_none()
        if ready is None:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "Incident not found")
        if not ready:
            return SimilarOut(ready=False, incidents=[])
        rows = await conn.execute(
            SIMILAR,
            {"id": incident_id, "model": MODEL, "candidates": CANDIDATES, "shown": SHOWN},
        )
        return SimilarOut(
            ready=True,
            incidents=[
                SimilarIncident.model_validate({**row._mapping, "score": round(row.score, 3)})
                for row in rows
            ],
        )
