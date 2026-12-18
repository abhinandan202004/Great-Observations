"""The root-cause job (G6.2, G6.8): one prediction per newly raised incident and provider.

An incident is analysed once the embedding job has given it a vector, so the similar runbooks
are part of its evidence. Whatever the provider does, the outcome is stored: its causes, or the
error that stopped it. Nothing here changes the incident.
"""

import json
from dataclasses import asdict
from datetime import datetime

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncConnection

from infrawatch_core.embedding import MODEL
from infrawatch_core.rca import Provider
from infrawatch_worker.evidence import collect

# Imported incidents are history to learn from, not incidents to analyse.
NEXT = text(
    "SELECT i.id FROM incidents i WHERE i.import_ref IS NULL "
    "AND i.raised_at > now() - INTERVAL '1 day' "
    "AND EXISTS (SELECT 1 FROM embeddings e WHERE e.incident_id = i.id "
    "AND e.version_id IS NULL AND e.model = :model) "
    "AND NOT EXISTS (SELECT 1 FROM predictions p WHERE p.incident_id = i.id "
    "AND p.kind = 'rca' AND p.provider = :provider) ORDER BY i.raised_at DESC LIMIT 1"
)
STORE = text(
    "INSERT INTO predictions (incident_id, kind, provider, model, evidence, output, error) "
    "VALUES (:incident, 'rca', :provider, :model, CAST(:evidence AS jsonb), "
    "CAST(:output AS jsonb), :error) ON CONFLICT DO NOTHING"
)


async def analyse_next(conn: AsyncConnection, provider: Provider, now: datetime) -> int:
    incident = (
        await conn.execute(NEXT, {"model": MODEL, "provider": provider.name})
    ).scalar_one_or_none()
    if incident is None:
        return 0
    about, evidence = await collect(conn, incident, now)
    output, error = None, None
    # shortcut: the model call runs inside the job's transaction, which holds one pooled
    # connection but no row locks; give it its own connection if calls start to queue.
    try:
        causes = await provider.rank(about, evidence)
        output = json.dumps({"causes": [asdict(c) for c in causes]})
    except Exception as failure:  # every failure is stored, never raised (G6.8)
        error = f"{type(failure).__name__}: {failure}"[:500]
    await conn.execute(
        STORE,
        {
            "incident": incident,
            "provider": provider.name,
            "model": provider.model,
            "evidence": json.dumps([asdict(e) for e in evidence]),
            "output": output,
            "error": error,
        },
    )
    return 1
