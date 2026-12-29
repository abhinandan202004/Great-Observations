"""The ServiceNow synchronisation as an Admin sees it (M16, G7.3): on or off, and what is stuck."""

import os
from datetime import datetime
from typing import Annotated, Literal
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Request, status
from pydantic import BaseModel
from sqlalchemy import text

from infrawatch_api.access import require
from infrawatch_api.audit import change, record
from infrawatch_core.policy import Capability

router = APIRouter(tags=["servicenow"])
ADMIN = Depends(require(Capability.MANAGE_USERS_TEAMS_RULES))

# Each link is in one of these: ended there but not here, failing, not sent yet, or in step.
LINKS = (
    "SELECT i.id AS incident_id, i.number, i.title, i.status, l.record_id, l.record_number, "
    "l.last_error, l.next_attempt_at, CASE "
    "WHEN l.remote_state IN ('7', '8') AND i.status <> 'closed' THEN 'ended_there' "
    "WHEN l.sent_status = i.status AND l.sent_severity = i.severity THEN 'synced' "
    "WHEN l.last_error IS NOT NULL THEN 'failing' ELSE 'waiting' END AS sync "
    "FROM servicenow_links l JOIN incidents i ON i.id = l.incident_id"
)


class Issue(BaseModel):
    incident_id: UUID
    number: int
    title: str
    status: str
    record_number: str | None
    record_url: str | None
    sync: Literal["ended_there", "failing"]
    last_error: str | None
    next_attempt_at: datetime


class ServiceNow(BaseModel):
    instance: str | None  # null: none is configured
    enabled: bool
    checked_at: datetime | None  # the last time both directions worked
    last_error: str | None
    synced: int
    waiting: int
    issues: list[Issue]


class EnabledIn(BaseModel):
    enabled: bool


def _instance() -> str | None:
    return os.environ.get("SERVICENOW_URL", "").rstrip("/") or None


async def _load(request: Request) -> ServiceNow:
    instance = _instance()
    async with request.app.state.engine.connect() as conn:
        settings = (
            await conn.execute(
                text("SELECT enabled, checked_at, last_error FROM servicenow_settings")
            )
        ).one()
        links = (await conn.execute(text(f"{LINKS} ORDER BY i.number DESC"))).all()
    return ServiceNow(
        instance=instance,
        enabled=settings.enabled,
        checked_at=settings.checked_at,
        last_error=settings.last_error,
        synced=sum(link.sync == "synced" for link in links),
        waiting=sum(link.sync == "waiting" for link in links),
        issues=[
            Issue(
                **{k: v for k, v in link._mapping.items() if k != "record_id"},
                record_url=f"{instance}/incident.do?sys_id={link.record_id}"
                if instance and link.record_id
                else None,
            )
            for link in links
            if link.sync in ("ended_there", "failing")
        ],
    )


@router.get("/servicenow", dependencies=[ADMIN])
async def get_servicenow(request: Request) -> ServiceNow:
    return await _load(request)


@router.put("/servicenow")
async def set_servicenow(
    body: EnabledIn, request: Request, actor: Annotated[UUID, ADMIN]
) -> ServiceNow:
    """Incidents raised while it is on are synchronised, from then until they close."""
    if body.enabled and _instance() is None:
        raise HTTPException(
            status.HTTP_409_CONFLICT,
            "Set SERVICENOW_URL, SERVICENOW_USER and SERVICENOW_PASSWORD first",
        )
    async with request.app.state.engine.begin() as conn:
        before = await conn.scalar(text("SELECT enabled FROM servicenow_settings FOR UPDATE"))
        await conn.execute(
            text("UPDATE servicenow_settings SET enabled = :enabled"), body.model_dump()
        )
        await record(
            conn,
            actor_id=actor,
            action="servicenow.update",
            target_type="servicenow",
            target_id="enabled",
            detail=change({"enabled": before}, body.model_dump()),
        )
    return await _load(request)


@router.post("/servicenow/{incident_id}/retry")
async def retry(incident_id: UUID, request: Request, actor: Annotated[UUID, ADMIN]) -> ServiceNow:
    """Send this incident on the worker's next pass instead of waiting out its delay."""
    async with request.app.state.engine.begin() as conn:
        found = await conn.scalar(
            text(
                "UPDATE servicenow_links SET next_attempt_at = now() WHERE incident_id = :id "
                "RETURNING incident_id"
            ),
            {"id": incident_id},
        )
        if found is None:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "This incident is not synchronised")
        await record(
            conn,
            actor_id=actor,
            action="servicenow.retry",
            target_type="incident",
            target_id=str(incident_id),
        )
    return await _load(request)
