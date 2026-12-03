"""Slack and Teams pages: queued with a P1/P2 alert, posted from the outbox with retries."""

import asyncio
import json
import os
import urllib.request
from collections.abc import Callable, Sequence
from datetime import datetime
from typing import Any
from uuid import UUID

from sqlalchemy import Row, text
from sqlalchemy.ext.asyncio import AsyncConnection

from infrawatch_core.chat import ChatKind, Page, pages, payload
from infrawatch_worker.mail import BATCH, retry_delay

Post = Callable[[str, dict[str, Any]], None]


def describe(
    rule: Row[Any], service: str, series: str, samples: Sequence[tuple[datetime, float]]
) -> Page:
    labels = json.loads(series)
    value = samples[-1][1] if samples else None
    if rule.kind == "absence":
        reading = f"no data since {samples[-1][0]:%Y-%m-%d %H:%M} UTC" if samples else "no data"
    elif rule.kind == "anomaly":
        reading = f"{value:g}, unusually {'high' if rule.comparator == 'above' else 'low'}"
    else:
        reading = f"{value:g} ({rule.comparator} {rule.threshold:g})"
    facts = [("Service", service), ("Metric", rule.metric)]
    if labels:
        facts.append(("Series", ", ".join(f"{k}={v}" for k, v in sorted(labels.items()))))
    facts.append(("Reading", reading))
    web = os.environ.get("WEB_URL", "http://localhost:3000")
    return Page(f"{rule.severity} alert: {rule.name}", facts, f"{web}/drafts")


async def queue_alert(
    conn: AsyncConnection,
    alert_id: UUID,
    rule: Row[Any],
    series: str,
    samples: Sequence[tuple[datetime, float]],
) -> int:
    """Queue one post per enabled channel of the service's team; return how many."""
    if not pages(rule.severity):
        return 0
    channels = (
        await conn.execute(
            text(
                "SELECT c.id, c.kind, s.name AS service FROM notification_channels c "
                "JOIN services s ON s.team_id = c.team_id WHERE s.id = :service AND c.enabled"
            ),
            {"service": rule.service_id},
        )
    ).all()
    for channel in channels:
        page = describe(rule, channel.service, series, samples)
        await enqueue(
            conn, f"alert:{alert_id}:channel:{channel.id}", channel.id, channel.kind, page
        )
    return len(channels)


async def enqueue(conn: AsyncConnection, key: str, channel_id: UUID, kind: str, page: Page) -> None:
    body = "\n".join(f"{label}: {value}" for label, value in page.facts) + f"\n\n{page.link}\n"
    await conn.execute(
        text(
            "INSERT INTO outbox (idempotency_key, kind, to_addresses, cc_addresses, subject, "
            "body, channel_id, payload) VALUES (:key, 'chat', '{}', '{}', :subject, :body, "
            ":channel, CAST(:payload AS jsonb)) ON CONFLICT (idempotency_key) DO NOTHING"
        ),
        {
            "key": key,
            "subject": page.title,
            "body": body,
            "channel": channel_id,
            "payload": json.dumps(payload(ChatKind(kind), page)),
        },
    )


def http_post(url: str, body: dict[str, Any]) -> None:
    """POST JSON; any non-2xx answer raises (urllib raises HTTPError for those)."""
    request = urllib.request.Request(  # noqa: S310  # the URL's host was allowlisted when saved
        url,
        data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=10):  # noqa: S310
        pass


async def deliver(conn: AsyncConnection, post: Post) -> int:
    """Post what is due; return how many went out. Rows stay locked until this transaction ends."""
    rows = await conn.execute(
        text(
            "SELECT o.id, o.attempts, o.payload, c.url FROM outbox o "
            "JOIN notification_channels c ON c.id = o.channel_id "
            "WHERE o.sent_at IS NULL AND o.next_attempt_at <= now() "
            "ORDER BY o.id LIMIT :batch FOR UPDATE OF o SKIP LOCKED"
        ),
        {"batch": BATCH},
    )
    sent = 0
    for row in rows.all():
        try:
            await asyncio.to_thread(post, row.url, row.payload)
        except OSError as error:  # URLError and HTTPError are OSErrors, as are timeouts
            await conn.execute(
                text(
                    "UPDATE outbox SET attempts = attempts + 1, last_error = :error, "
                    "next_attempt_at = now() + :delay WHERE id = :id"
                ),
                {"id": row.id, "error": str(error)[:500], "delay": retry_delay(row.attempts + 1)},
            )
            continue
        await conn.execute(
            text(
                "UPDATE outbox SET attempts = attempts + 1, sent_at = now(), last_error = NULL "
                "WHERE id = :id"
            ),
            {"id": row.id},
        )
        sent += 1
    return sent
