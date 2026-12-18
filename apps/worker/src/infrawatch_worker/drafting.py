"""Answers what people asked the AI for (M13): runbook drafts, stakeholder-update drafts and
threshold proposals, oldest first.

A draft is stored on its request for the person who asked, and the incident page hears of it;
it is never saved as a runbook or sent from here (G6.6). A threshold proposal joins the waiting
proposals like the statistical recommender's, and changes the rule only when an Admin approves
it (G2.5). Whatever the provider does, the outcome is stored: the answer, or the error.
"""

import json
from dataclasses import asdict
from datetime import UTC, datetime, timedelta
from typing import Any
from uuid import UUID

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncConnection

from infrawatch_core.alerting import Comparator
from infrawatch_core.drafts import Facts, RuleFacts
from infrawatch_core.rca import Cause
from infrawatch_core.runbook import RootCause
from infrawatch_worker.events import publish
from infrawatch_worker.llm import AI

HISTORY = timedelta(hours=24)  # as the statistical recommender reads it
FIRINGS = timedelta(days=7)

NEXT = text(
    "SELECT * FROM ai_requests WHERE answered_at IS NULL ORDER BY requested_at "
    "LIMIT 1 FOR UPDATE SKIP LOCKED"
)
ANSWER = text(
    "UPDATE ai_requests SET provider = :provider, model = :model, "
    "output = CAST(:output AS jsonb), error = :error, answered_at = now() WHERE id = :id"
)
RULE = text(
    "SELECT r.*, s.name AS service FROM alert_rules r JOIN services s ON s.id = r.service_id "
    "WHERE r.id = :id AND r.deleted_at IS NULL"
)
PROPOSE = text(
    "INSERT INTO threshold_proposals (rule_id, threshold, basis, recommender) "
    "VALUES (:rule, :threshold, :basis, :recommender) "
    "ON CONFLICT (rule_id) WHERE state = 'pending' DO UPDATE SET "
    "threshold = excluded.threshold, basis = excluded.basis, "
    "recommender = excluded.recommender, proposed_at = now() RETURNING id"
)
AUDIT = text(
    "INSERT INTO audit_log (actor_id, action, target_type, target_id, detail) "
    "VALUES (:actor, 'threshold_proposal.create', 'alert_rule', :rule, CAST(:detail AS jsonb))"
)


def facts_from(stored: dict[str, Any]) -> Facts:
    """The facts the API stored with the request, back into their type."""
    return Facts(
        number=stored["number"],
        title=stored["title"],
        service=stored["service"],
        severity=stored["severity"],
        status=stored["status"],
        impact=stored["impact"],
        description=stored["description"],
        raised_at=datetime.fromisoformat(stored["raised_at"]),
        timeline=stored["timeline"],
        notes=tuple(stored.get("notes", ())),
        attached=tuple(stored.get("attached", ())),
        causes=tuple(
            Cause(RootCause(c["category"]), c["confidence"], c["reason"], tuple(c["evidence"]))
            for c in stored.get("causes", ())
        ),
    )


async def _propose(conn: AsyncConnection, ai: AI, rule_id: UUID, asked_by: UUID) -> dict[str, Any]:
    rule = (await conn.execute(RULE, {"id": rule_id})).first()
    if rule is None or rule.kind != "threshold":
        raise LookupError("The rule was deleted, or no longer has a threshold.")
    now = datetime.now(UTC)
    history = await conn.scalars(
        text(
            "SELECT value FROM metric_samples WHERE service_id = :service "
            "AND metric = :metric AND time > :since"
        ),
        {"service": rule.service_id, "metric": rule.metric, "since": now - HISTORY},
    )
    firings = await conn.scalar(
        text("SELECT count(*) FROM alerts WHERE rule_id = :id AND fired_at > :since"),
        {"id": rule_id, "since": now - FIRINGS},
    )
    proposal = await ai.propose_threshold(
        RuleFacts(
            rule.name,
            rule.service,
            rule.metric,
            Comparator(rule.comparator),
            rule.threshold,
            history.all(),
            firings or 0,
        )
    )
    if proposal is None:
        raise LookupError("Not enough varied history in the last 24 hours to propose a threshold.")
    recommender = f"llm:{ai.model}" if ai.model else "statistical"
    proposal_id = await conn.scalar(
        PROPOSE,
        {
            "rule": rule_id,
            "threshold": proposal.threshold,
            "basis": proposal.basis,
            "recommender": recommender,
        },
    )
    await conn.execute(
        AUDIT,
        {
            "actor": asked_by,  # the Admin who asked; the proposal still waits for a decision
            "rule": str(rule_id),
            "detail": json.dumps(
                {
                    "threshold": str(proposal.threshold),
                    "basis": proposal.basis,
                    "recommender": recommender,
                }
            ),
        },
    )
    return {"proposal_id": str(proposal_id), **asdict(proposal)}


async def answer_next(conn: AsyncConnection, ai: AI) -> int:
    asked = (await conn.execute(NEXT)).first()
    if asked is None:
        return 0
    output, error = None, None
    # shortcut: the model call runs inside the job's transaction, holding one pooled connection
    # and this request's row lock; give it its own connection if requests start to queue.
    try:
        if asked.kind == "threshold":
            output = await _propose(conn, ai, asked.rule_id, asked.requested_by)
        elif asked.kind == "runbook_draft":
            output = asdict(await ai.draft_runbook(facts_from(asked.input)))
        else:
            output = asdict(await ai.draft_update(facts_from(asked.input)))
    except Exception as failure:  # every failure is stored, never raised (G6.8)
        error = f"{type(failure).__name__}: {failure}"[:500]
    await conn.execute(
        ANSWER,
        {
            "id": asked.id,
            "provider": ai.name,
            "model": ai.model,
            "output": json.dumps(output) if output is not None else None,
            "error": error,
        },
    )
    if asked.incident_id is not None:
        await publish(conn, asked.incident_id, "ai_draft")
    return 1
