"""Alert pages to Slack, Teams and generic webhooks: queued as an alert fires, posted from the
outbox with retries. Each channel is paged for its own minimum severity and worse."""

import asyncio
import hashlib
import hmac
import json
import os
import socket
import time
import urllib.request
from collections.abc import Callable, Sequence
from datetime import datetime
from typing import Any
from urllib.parse import urlsplit
from uuid import UUID

from sqlalchemy import Row, text
from sqlalchemy.ext.asyncio import AsyncConnection

from infrawatch_core.chat import ChatKind, Page, at_least, payload, public_address
from infrawatch_worker.mail import BATCH, retry_delay

Post = Callable[[str, bytes, dict[str, str]], None]


class RefusedAddressError(OSError):
    """A webhook host resolved to a private or local address; nothing was sent."""


def describe(
    rule: Row[Any], service: str, series: str, samples: Sequence[tuple[datetime, float]]
) -> Page:
    labels = json.loads(series)
    value = samples[-1][1] if samples else None
    if rule.kind == "log":
        minutes = rule.duration_seconds // 60
        reading = (
            f"{value:g} matching lines in the last {minutes} min (more than {rule.threshold:g})"
        )
    elif rule.kind == "slo":
        # The value is the burn over the alert's limit: 1 is the line it fires above.
        reading = f"the error budget is burning {value:.1f}x faster than the alert allows"
    elif rule.kind == "absence":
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
    data = {
        "severity": rule.severity,
        "rule": rule.name,
        "kind": rule.kind,
        "service": service,
        "metric": rule.metric,
        "series": labels,
        "value": value,
        "reading": reading,
        "at": samples[-1][0].isoformat() if samples else None,
    }
    return Page(f"{rule.severity} alert: {rule.name}", facts, f"{web}/drafts", data)


async def queue_alert(
    conn: AsyncConnection,
    alert_id: UUID,
    rule: Row[Any],
    series: str,
    samples: Sequence[tuple[datetime, float]],
) -> int:
    """Queue one post per enabled channel of the service's team that wants this severity."""
    channels = (
        await conn.execute(
            text(
                "SELECT c.id, c.kind, c.min_severity, s.name AS service "
                "FROM notification_channels c JOIN services s ON s.team_id = c.team_id "
                "WHERE s.id = :service AND c.enabled"
            ),
            {"service": rule.service_id},
        )
    ).all()
    wanted = [c for c in channels if at_least(rule.severity, c.min_severity)]
    for channel in wanted:
        page = describe(rule, channel.service, series, samples)
        await enqueue(
            conn, f"alert:{alert_id}:channel:{channel.id}", channel.id, channel.kind, page
        )
    return len(wanted)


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


def signature(secret: str, timestamp: str, data: bytes) -> str:
    """``sha256=<hex>`` over ``<timestamp>.<body>``, so a captured post cannot be replayed later
    under a new timestamp."""
    signed = timestamp.encode() + b"." + data
    return "sha256=" + hmac.new(secret.encode(), signed, hashlib.sha256).hexdigest()


def check_address(url: str, allowed: frozenset[str]) -> None:
    """Refuse a webhook whose host resolves to anything but public addresses.

    shortcut: urllib resolves the name again when it connects, so a DNS answer that changes in
    between (rebinding) is not caught; pin the connection to the checked address if webhook URLs
    ever come from someone other than an Admin.
    """
    parts = urlsplit(url)
    host = parts.hostname or ""
    if host in allowed:  # a test sink the operator named
        return
    port = parts.port or (443 if parts.scheme == "https" else 80)
    addresses = {info[4][0] for info in socket.getaddrinfo(host, port, type=socket.SOCK_STREAM)}
    private = sorted(a for a in addresses if not public_address(str(a)))
    if private:
        raise RefusedAddressError(f"{host} resolves to a private or local address ({private[0]})")


def http_post(url: str, data: bytes, headers: dict[str, str]) -> None:
    """POST the bytes as given; any non-2xx answer raises (urllib raises HTTPError for those)."""
    request = urllib.request.Request(  # noqa: S310  # the URL's host was checked when saved
        url, data=data, headers={"Content-Type": "application/json", **headers}, method="POST"
    )
    with urllib.request.urlopen(request, timeout=10):  # noqa: S310
        pass


def _send(post: Post, row: Row[Any], allowed: frozenset[str]) -> None:
    data = json.dumps(row.payload).encode()
    headers: dict[str, str] = {}
    if row.kind == ChatKind.WEBHOOK:
        check_address(row.url, allowed)
        timestamp = str(int(time.time()))
        headers = {
            "X-InfraWatch-Timestamp": timestamp,
            "X-InfraWatch-Signature": signature(row.secret, timestamp, data),
        }
    post(row.url, data, headers)


async def deliver(conn: AsyncConnection, post: Post) -> int:
    """Post what is due; return how many went out. Rows stay locked until this transaction ends."""
    allowed = frozenset(h for h in os.environ.get("WEBHOOK_ALLOW_HOSTS", "").split(",") if h)
    rows = await conn.execute(
        text(
            "SELECT o.id, o.attempts, o.payload, c.url, c.kind, c.secret FROM outbox o "
            "JOIN notification_channels c ON c.id = o.channel_id "
            "WHERE o.sent_at IS NULL AND o.next_attempt_at <= now() "
            "ORDER BY o.id LIMIT :batch FOR UPDATE OF o SKIP LOCKED"
        ),
        {"batch": BATCH},
    )
    sent = 0
    for row in rows.all():
        try:
            await asyncio.to_thread(_send, post, row, allowed)
        except OSError as error:  # URLError, HTTPError, timeouts and refused addresses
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
