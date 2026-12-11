"""Collects the demo app's request metrics, logs, traces and change events and posts them to
the API. Traces go as OTLP JSON to ``/v1/traces``, the path OpenTelemetry senders use.

shortcut: unsent telemetry waits in bounded in-memory queues (about 28 minutes of metrics,
3 minutes of logs, 4 of spans) and is lost on restart; use an on-disk buffer like the agent's if the
demo app's own data ever has to survive one.
"""

import hashlib
import hmac
import json
import logging
import math
import os
import time
from collections import defaultdict, deque
from dataclasses import dataclass
from datetime import UTC, datetime
from itertools import islice
from typing import Any
from uuid import uuid4

import httpx2

SERVICE = "checkout"
PAYMENTS = "payments"
BATCH_SIZE = 500
SERVER, CLIENT = 2, 3  # OTLP span kinds
ERROR = 2  # OTLP status code
QUERY_NS = 15_000_000  # the card lookup's share of a payment

Span = dict[str, Any]  # OTLP JSON

log = logging.getLogger("infrawatch_demo_app")


def summarise(window: list[tuple[float, bool]], seconds: float) -> dict[str, float]:
    """Request rate, error rate and p95 latency for one window of (latency_ms, ok) results."""
    if not window:
        return {"request_rate_per_s": 0.0, "error_rate_percent": 0.0}
    latencies = sorted(latency for latency, _ in window)
    errors = sum(1 for _, ok in window if not ok)
    return {
        "request_rate_per_s": len(window) / seconds,
        "error_rate_percent": 100 * errors / len(window),
        "latency_p95_ms": latencies[math.ceil(0.95 * len(latencies)) - 1],
    }


def sign(body: bytes, secret: str) -> str:
    return "sha256=" + hmac.new(secret.encode(), body, hashlib.sha256).hexdigest()


def now() -> str:
    return datetime.now(UTC).isoformat()


@dataclass(frozen=True)
class Checkout:
    """One checkout's timings in Unix nanoseconds: the handler, and its call to payments."""

    started: int
    pay_started: int
    pay_ended: int
    ended: int
    ok: bool
    trace_id: str
    span_id: str  # the checkout server span, which the checkout's log line names


def new_ids() -> tuple[str, str]:
    """A trace id and its root span's id, as OTLP writes them: lowercase hex."""
    return os.urandom(16).hex(), os.urandom(8).hex()


def _attrs(**values: str) -> list[dict[str, object]]:
    return [{"key": k.replace("_", "."), "value": {"stringValue": v}} for k, v in values.items()]


def trace_spans(c: Checkout) -> dict[str, list[Span]]:
    """The checkout as four spans across two services, keyed by service: checkout POST /checkout
    > checkout POST /pay > payments POST /pay > payments SELECT cards. A failed payment marks
    every span but the card lookup as an error."""
    pay_client, pay_server, query = (os.urandom(8).hex() for _ in range(3))
    failed = {"code": ERROR, "message": "payment-gateway returned an error"}
    # The card lookup is the payment's first share, before any slowness the payment adds.
    query_end = c.pay_started + min(c.pay_ended - c.pay_started, QUERY_NS)

    def span(
        span_id: str, parent: str, name: str, kind: int, start: int, end: int, **attrs: str
    ) -> Span:
        return {
            "traceId": c.trace_id,
            "spanId": span_id,
            "parentSpanId": parent,
            "name": name,
            "kind": kind,
            "startTimeUnixNano": str(start),
            "endTimeUnixNano": str(end),
            "status": failed if not c.ok and name != "SELECT cards" else {},
            "attributes": _attrs(**attrs),
        }

    return {
        SERVICE: [
            span(
                c.span_id, "", "POST /checkout", SERVER, c.started, c.ended, http_route="/checkout"
            ),
            span(
                pay_client,
                c.span_id,
                "POST /pay",
                CLIENT,
                c.pay_started,
                c.pay_ended,
                peer_service=PAYMENTS,
            ),
        ],
        PAYMENTS: [
            span(
                pay_server,
                pay_client,
                "POST /pay",
                SERVER,
                c.pay_started,
                c.pay_ended,
                http_route="/pay",
            ),
            span(
                query,
                pay_server,
                "SELECT cards",
                CLIENT,
                c.pay_started,
                query_end,
                db_system="postgresql",
            ),
        ],
    }


def resource_spans(spans: list[tuple[str, Span]]) -> dict[str, Any]:
    """Queued (service, span) pairs as one OTLP export request, with a resource per service."""
    by_service: dict[str, list[Span]] = defaultdict(list)
    for service, one in spans:
        by_service[service].append(one)
    return {
        "resourceSpans": [
            {
                "resource": {"attributes": _attrs(service_name=service)},
                "scopeSpans": [{"scope": {"name": "infrawatch-demo-app"}, "spans": found}],
            }
            for service, found in by_service.items()
        ]
    }


class Reporter:
    def __init__(self, webhook_secret: str) -> None:
        self.webhook_secret = webhook_secret
        self.window: list[tuple[float, bool]] = []
        self.window_started = time.monotonic()
        self.samples: deque[dict[str, object]] = deque(maxlen=1000)
        self.logs: deque[dict[str, object]] = deque(maxlen=5000)
        self.changes: deque[dict[str, object]] = deque(maxlen=100)
        self.spans: deque[tuple[str, Span]] = deque(maxlen=5000)

    def record(self, checkout: Checkout, correlation_id: str) -> None:
        ok = checkout.ok
        latency_ms = (checkout.ended - checkout.started) / 1e6
        self.window.append((latency_ms, ok))
        for service, spans in trace_spans(checkout).items():
            self.spans.extend((service, one) for one in spans)
        if not ok:
            level, message = "error", "checkout failed: payment-gateway returned an error"
        elif latency_ms > 500:
            level, message = "warning", f"checkout slow: payment-gateway took {latency_ms:.0f} ms"
        else:
            level, message = "info", f"checkout completed in {latency_ms:.0f} ms"
        self.logs.append(
            {
                "id": str(uuid4()),
                "time": now(),
                "level": level,
                "message": message,
                "correlation_id": correlation_id,
                "trace_id": checkout.trace_id,
                "span_id": checkout.span_id,
            }
        )

    def change(self, kind: str, summary: str) -> None:
        self.changes.append(
            {
                "id": str(uuid4()),
                "time": now(),
                "service": SERVICE,
                "kind": kind,
                "summary": summary,
            }
        )

    async def flush(self, client: httpx2.AsyncClient) -> None:
        """Close the current window and deliver everything queued, oldest first."""
        # Measured, not assumed: a slow delivery makes the next window longer than the interval.
        ended = time.monotonic()
        seconds = max(ended - self.window_started, 0.001)
        window, self.window, self.window_started = self.window, [], ended
        sampled_at = now()
        self.samples.extend(
            {"time": sampled_at, "metric": metric, "value": value}
            for metric, value in summarise(window, seconds).items()
        )
        try:
            while self.changes:
                body = json.dumps(self.changes[0]).encode()
                headers = {
                    "X-Signature-256": sign(body, self.webhook_secret),
                    "Content-Type": "application/json",
                }
                await self._post(client, "/ingest/changes", content=body, headers=headers)
                self.changes.popleft()
            for path, field, queue in (
                ("/ingest/metrics", "samples", self.samples),
                ("/ingest/logs", "entries", self.logs),
            ):
                while queue:
                    batch = list(islice(queue, BATCH_SIZE))
                    await self._post(client, path, json={"service": SERVICE, field: batch})
                    for _ in batch:
                        queue.popleft()
            while self.spans:
                spans = list(islice(self.spans, BATCH_SIZE))
                await self._post(client, "/v1/traces", json=resource_spans(spans))
                for _ in spans:
                    self.spans.popleft()
        except httpx2.HTTPError as error:
            log.warning("Delivery failed (%s); will retry with the next window", error)

    @staticmethod
    async def _post(client: httpx2.AsyncClient, path: str, **kwargs: object) -> None:
        """Post once. Raises on a failure worth retrying."""
        response = await client.post(path, **kwargs)  # type: ignore[arg-type]
        if response.status_code == 422:
            # Malformed data can never succeed; drop it so it does not block the queue.
            log.error("Dropped data rejected by the API on %s: %s", path, response.text[:300])
            return
        response.raise_for_status()
