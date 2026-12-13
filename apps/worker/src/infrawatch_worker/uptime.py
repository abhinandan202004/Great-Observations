"""Uptime checks: probe each due check's URL and record the answer as metric samples.

``uptime_up`` (1 or 0) and ``uptime_response_ms`` are written under the check's service with the
label ``check.name``, so the explorer, dashboards and alert rules read them like any metric.
The newest result is also kept on the check, for the uptime list.
"""

import asyncio
import http.client
import json
import socket
import time
import urllib.error
import urllib.request
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any
from urllib.parse import urlsplit

from sqlalchemy import Row, text
from sqlalchemy.ext.asyncio import AsyncConnection

from infrawatch_core.uptime import probe_address_ok, status_ok

BATCH = 50
BODY_LIMIT = 64 * 1024


@dataclass(frozen=True)
class Result:
    up: bool
    status: int | None  # None when no HTTP answer came back
    ms: float | None
    error: str | None


Probe = Callable[[Row[Any]], Result]


class _NoRedirects(urllib.request.HTTPRedirectHandler):
    """A redirect is reported as itself, so a check expecting 3xx can see it."""

    def redirect_request(self, *args: Any, **kwargs: Any) -> None:
        return None


_OPENER = urllib.request.build_opener(_NoRedirects)


def _check_address(url: str) -> None:
    """Refuse a host that resolves to link-local or metadata addresses.

    shortcut: urllib resolves the name again to connect, so a DNS answer that changes in between
    (rebinding) is not caught; pin the connection to the checked address if checks ever come from
    someone other than an Admin.
    """
    parts = urlsplit(url)
    port = parts.port or (443 if parts.scheme == "https" else 80)
    infos = socket.getaddrinfo(parts.hostname or "", port, type=socket.SOCK_STREAM)
    refused = sorted({str(i[4][0]) for i in infos if not probe_address_ok(str(i[4][0]))})
    if refused:
        raise OSError(f"refused: {parts.hostname} resolves to {refused[0]}")


def http_probe(check: Row[Any]) -> Result:
    """One GET of the check's URL, judged by its expected status and body text."""
    started = time.monotonic()
    try:
        _check_address(check.url)
        request = urllib.request.Request(  # noqa: S310  # http(s) only, checked when saved
            check.url, headers={"User-Agent": "InfraWatch-Uptime/1"}
        )
        try:
            response = _OPENER.open(request, timeout=check.timeout_seconds)
        except urllib.error.HTTPError as answer:  # 3xx (not followed), 4xx and 5xx
            response = answer
        with response:
            status = response.getcode() or 0
            body = response.read(BODY_LIMIT) if check.body_contains else b""
    except (OSError, ValueError, http.client.HTTPException) as error:  # refused, DNS, timeout, TLS
        return Result(False, None, None, str(getattr(error, "reason", error))[:300])
    ms = round((time.monotonic() - started) * 1000, 1)
    if not status_ok(check.expected_status, status):
        return Result(False, status, ms, f"HTTP {status}, expected {check.expected_status}")
    if check.body_contains and check.body_contains.encode() not in body:
        return Result(False, status, ms, f"the body does not contain {check.body_contains!r}")
    return Result(True, status, ms, None)


async def probe_due(conn: AsyncConnection, probe: Probe = http_probe) -> int:
    """Probe every check that is due, at once; return how many were probed."""
    checks = (
        await conn.execute(
            text(
                "SELECT id, name, service_id, url, expected_status, body_contains, "
                "timeout_seconds FROM uptime_checks WHERE enabled AND (last_checked_at IS NULL "
                "OR last_checked_at + make_interval(secs => interval_seconds) <= now()) "
                "ORDER BY last_checked_at NULLS FIRST LIMIT :batch FOR UPDATE SKIP LOCKED"
            ),
            {"batch": BATCH},
        )
    ).all()
    results = await asyncio.gather(*(asyncio.to_thread(probe, check) for check in checks))
    for check, result in zip(checks, results, strict=True):
        samples = [("uptime_up", 1.0 if result.up else 0.0)]
        if result.ms is not None:
            samples.append(("uptime_response_ms", result.ms))
        for metric, value in samples:
            await conn.execute(
                text(
                    "INSERT INTO metric_samples (time, service_id, metric, value, attrs) "
                    "VALUES (clock_timestamp(), :service, :metric, :value, CAST(:attrs AS jsonb)) "
                    "ON CONFLICT DO NOTHING"
                ),
                {
                    "service": check.service_id,
                    "metric": metric,
                    "value": value,
                    "attrs": json.dumps({"check.name": check.name}),
                },
            )
        await conn.execute(
            text(
                "UPDATE uptime_checks SET last_checked_at = clock_timestamp(), last_up = :up, "
                "last_status = :status, last_ms = :ms, last_error = :error WHERE id = :id"
            ),
            {
                "id": check.id,
                "up": result.up,
                "status": result.status,
                "ms": result.ms,
                "error": result.error,
            },
        )
    return len(checks)
