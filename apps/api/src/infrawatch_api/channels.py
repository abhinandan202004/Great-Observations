"""Slack, Teams and generic webhook channels per team: alerts at or above each channel's
minimum severity are posted to them as they fire.

Webhook URLs are secrets, so only Admins see this, and only masked. A generic webhook also gets a
signing secret, shown once when the channel is made.
"""

import json
import os
import secrets
from datetime import datetime
from typing import Annotated
from uuid import UUID, uuid4

from fastapi import APIRouter, Depends, HTTPException, Request, status
from pydantic import BaseModel, Field
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncConnection

from infrawatch_api.access import require
from infrawatch_api.audit import record
from infrawatch_core.chat import ChatKind, Page, mask, payload, url_problem
from infrawatch_core.lifecycle import Severity
from infrawatch_core.policy import Capability

router = APIRouter(tags=["alerting"])
ADMIN = Depends(require(Capability.MANAGE_USERS_TEAMS_RULES))

LIST = (
    "SELECT c.id, c.team_id, t.name AS team, c.name, c.kind, c.url, c.enabled, c.min_severity, "
    "last.sent_at AS last_sent_at, last.last_error FROM notification_channels c "
    "JOIN teams t ON t.id = c.team_id LEFT JOIN LATERAL (SELECT o.sent_at, o.last_error "
    "FROM outbox o WHERE o.channel_id = c.id ORDER BY o.id DESC LIMIT 1) last ON true"
)


class Channel(BaseModel):
    id: UUID
    team_id: UUID
    team: str
    name: str
    kind: ChatKind
    url: str  # masked
    enabled: bool
    min_severity: Severity  # pages for this severity and worse
    last_sent_at: datetime | None
    last_error: str | None  # the newest post's error, while it is still being retried


class NewChannel(Channel):
    secret: str | None  # a webhook's signing secret: in this answer only, never again


class ChannelIn(BaseModel):
    team_id: UUID
    name: str = Field(min_length=1, max_length=80)
    kind: ChatKind
    url: str = Field(min_length=1, max_length=2000)
    min_severity: Severity = Severity.P2


class ChannelChange(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=80)
    enabled: bool | None = None
    min_severity: Severity | None = None
    url: str | None = Field(default=None, min_length=1, max_length=2000)


def _check_url(kind: ChatKind, url: str) -> None:
    extra = frozenset(h for h in os.environ.get("WEBHOOK_ALLOW_HOSTS", "").split(",") if h)
    problem = url_problem(kind, url, extra)
    if problem:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, problem)


def _pages_for(minimum: Severity) -> str:
    return (
        "P1 alerts, as they fire"
        if minimum is Severity.P1
        else (f"P1 to {minimum} alerts, as they fire")
    )


async def _one(conn: AsyncConnection, channel_id: UUID) -> Channel:
    row = (await conn.execute(text(f"{LIST} WHERE c.id = :id"), {"id": channel_id})).first()
    if row is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "No such channel.")
    return Channel.model_validate({**row._mapping, "url": mask(row.url)})


@router.get("/notification-channels", dependencies=[ADMIN])
async def list_channels(request: Request) -> list[Channel]:
    async with request.app.state.engine.connect() as conn:
        rows = await conn.execute(text(f"{LIST} ORDER BY t.name, c.name"))
        return [Channel.model_validate({**r._mapping, "url": mask(r.url)}) for r in rows]


@router.post("/notification-channels", status_code=status.HTTP_201_CREATED)
async def add_channel(
    body: ChannelIn, request: Request, actor: Annotated[UUID, ADMIN]
) -> NewChannel:
    _check_url(body.kind, body.url)
    secret = secrets.token_urlsafe(32) if body.kind is ChatKind.WEBHOOK else None
    async with request.app.state.engine.begin() as conn:
        if (
            await conn.scalar(text("SELECT 1 FROM teams WHERE id = :id"), {"id": body.team_id})
            is None
        ):
            raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, "No such team.")
        try:
            channel_id = await conn.scalar(
                text(
                    "INSERT INTO notification_channels "
                    "(team_id, name, kind, url, min_severity, secret) "
                    "VALUES (:team_id, :name, :kind, :url, :min_severity, :secret) RETURNING id"
                ),
                {**body.model_dump(), "secret": secret},
            )
        except IntegrityError as error:
            raise HTTPException(
                status.HTTP_409_CONFLICT, "That team already has a channel with this name."
            ) from error
        await record(
            conn,
            actor_id=actor,
            action="channel.create",
            target_type="notification_channel",
            target_id=str(channel_id),
            detail={
                "team_id": str(body.team_id),
                "name": body.name,
                "kind": body.kind,
                "min_severity": body.min_severity,
            },
        )
        channel = await _one(conn, channel_id)
        return NewChannel.model_validate({**channel.model_dump(), "secret": secret})


@router.patch("/notification-channels/{channel_id}")
async def change_channel(
    channel_id: UUID, body: ChannelChange, request: Request, actor: Annotated[UUID, ADMIN]
) -> Channel:
    changes = body.model_dump(exclude_none=True)
    async with request.app.state.engine.begin() as conn:
        kind = await conn.scalar(
            text("SELECT kind FROM notification_channels WHERE id = :id FOR UPDATE"),
            {"id": channel_id},
        )
        if kind is None:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "No such channel.")
        if body.url is not None:
            _check_url(ChatKind(kind), body.url)
        if changes:
            columns = ", ".join(f"{column} = :{column}" for column in changes)  # model fields only
            try:
                await conn.execute(
                    text(f"UPDATE notification_channels SET {columns} WHERE id = :id"),  # noqa: S608
                    {**changes, "id": channel_id},
                )
            except IntegrityError as error:
                raise HTTPException(
                    status.HTTP_409_CONFLICT, "That team already has a channel with this name."
                ) from error
            await record(
                conn,
                actor_id=actor,
                action="channel.update",
                target_type="notification_channel",
                target_id=str(channel_id),
                # The URL is a secret: the log says it changed, never what to.
                detail={k: ("changed" if k == "url" else str(v)) for k, v in changes.items()},
            )
        return await _one(conn, channel_id)


@router.delete("/notification-channels/{channel_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_channel(channel_id: UUID, request: Request, actor: Annotated[UUID, ADMIN]) -> None:
    async with request.app.state.engine.begin() as conn:
        name = await conn.scalar(
            text("DELETE FROM notification_channels WHERE id = :id RETURNING name"),
            {"id": channel_id},
        )
        if name is None:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "No such channel.")
        await record(
            conn,
            actor_id=actor,
            action="channel.delete",
            target_type="notification_channel",
            target_id=str(channel_id),
            detail={"name": name},
        )


@router.post("/notification-channels/{channel_id}/test", status_code=status.HTTP_202_ACCEPTED)
async def test_channel(
    channel_id: UUID, request: Request, actor: Annotated[UUID, ADMIN]
) -> Channel:
    """Queue a test post; the worker sends it within seconds, and the list shows how it went."""
    async with request.app.state.engine.begin() as conn:
        channel = await _one(conn, channel_id)
        web = os.environ.get("WEB_URL", "http://localhost:3000")
        page = Page(
            "Test from InfraWatch",
            [
                ("Team", channel.team),
                ("Channel", channel.name),
                ("Pages", _pages_for(channel.min_severity)),
            ],
            f"{web}/admin/channels",
            {"test": True, "team": channel.team, "channel": channel.name},
        )
        await conn.execute(
            text(
                "INSERT INTO outbox (idempotency_key, kind, to_addresses, cc_addresses, subject, "
                "body, channel_id, payload) VALUES (:key, 'chat', '{}', '{}', :subject, '', "
                ":channel, CAST(:payload AS jsonb))"
            ),
            {
                "key": f"test:{channel_id}:{uuid4()}",
                "subject": page.title,
                "channel": channel_id,
                "payload": json.dumps(payload(channel.kind, page)),
            },
        )
        await record(
            conn,
            actor_id=actor,
            action="channel.test",
            target_type="notification_channel",
            target_id=str(channel_id),
        )
        return channel
