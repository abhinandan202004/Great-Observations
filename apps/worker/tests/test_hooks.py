import hashlib
import hmac
import json
import threading
from collections.abc import Iterator
from datetime import UTC, datetime
from http.server import BaseHTTPRequestHandler, HTTPServer
from types import SimpleNamespace
from typing import Any, cast
from urllib.error import HTTPError

import pytest
from sqlalchemy import Row

from infrawatch_worker.hooks import (
    RefusedAddressError,
    _send,
    check_address,
    describe,
    http_post,
    signature,
)

NOW = datetime(2026, 12, 4, 9, 30, tzinfo=UTC)


def rule(**overrides: object) -> Row[Any]:
    fields = {
        "name": "High CPU",
        "severity": "P1",
        "metric": "cpu_percent",
        "kind": "threshold",
        "comparator": "above",
        "threshold": 90.0,
    }
    return cast(Row[Any], SimpleNamespace(**(fields | overrides)))


def test_a_threshold_page_names_the_series_and_its_reading(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("WEB_URL", "http://web")
    page = describe(rule(), "demo-host", '{"host.name": "web-1"}', [(NOW, 97.5)])

    assert page.title == "P1 alert: High CPU"
    assert page.facts == [
        ("Service", "demo-host"),
        ("Metric", "cpu_percent"),
        ("Series", "host.name=web-1"),
        ("Reading", "97.5 (above 90)"),
    ]
    assert page.link == "http://web/drafts"


def test_absence_and_anomaly_pages_say_what_happened() -> None:
    absent = describe(rule(kind="absence"), "demo-host", "{}", [(NOW, 3.0)])
    odd = describe(rule(kind="anomaly", comparator="below"), "demo-host", "{}", [(NOW, 3.0)])

    assert absent.facts[-1] == ("Reading", "no data since 2026-12-04 09:30 UTC")
    assert odd.facts[-1] == ("Reading", "3, unusually low")
    assert ("Series", "") not in absent.facts  # a series without labels names none


def test_an_slo_page_says_how_much_faster_the_budget_burns_than_allowed() -> None:
    page = describe(rule(kind="slo", metric="error budget burn"), "checkout", "{}", [(NOW, 2.25)])
    assert page.facts[-1] == (
        "Reading",
        "the error budget is burning 2.2x faster than the alert allows",
    )


def test_a_log_page_counts_lines_and_a_webhook_gets_the_alert_as_fields() -> None:
    log = rule(kind="log", metric="log lines", threshold=0.0, duration_seconds=300)
    page = describe(log, "checkout", "{}", [(NOW, 7.0)])

    assert page.facts[-1] == ("Reading", "7 matching lines in the last 5 min (more than 0)")
    assert page.data == {
        "severity": "P1",
        "rule": "High CPU",
        "kind": "log",
        "service": "checkout",
        "metric": "log lines",
        "series": {},
        "value": 7.0,
        "reading": "7 matching lines in the last 5 min (more than 0)",
        "at": "2026-12-04T09:30:00+00:00",
    }


@pytest.fixture
def sink() -> Iterator[tuple[str, list[Any]]]:
    received: list[Any] = []

    class Handler(BaseHTTPRequestHandler):
        def log_request(self, code: int | str = "-", size: int | str = "-") -> None:
            pass

        def do_POST(self) -> None:
            data = self.rfile.read(int(self.headers["Content-Length"]))
            received.append((json.loads(data), data, self.headers))  # names match in any case
            self.send_response(500 if self.path == "/broken" else 200)
            self.send_header("Content-Length", "0")
            self.end_headers()

    server = HTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{server.server_port}", received
    server.shutdown()


def test_a_post_sends_the_payload_and_a_failure_answer_raises(sink: tuple[str, list[Any]]) -> None:
    url, received = sink
    http_post(f"{url}/ok", b'{"text": "hi"}', {})
    with pytest.raises(HTTPError):
        http_post(f"{url}/broken", b'{"text": "again"}', {})

    assert [body for body, _, _ in received] == [{"text": "hi"}, {"text": "again"}]
    assert received[0][2]["Content-Type"] == "application/json"


def test_a_webhook_post_is_signed_over_the_exact_bytes_sent(sink: tuple[str, list[Any]]) -> None:
    url, received = sink
    row = SimpleNamespace(
        kind="webhook",
        url=f"{url}/hook",
        secret="s3cret",  # noqa: S106  # a test key
        payload={"b": 1, "a": 2},
    )
    _send(http_post, cast(Row[Any], row), frozenset({"127.0.0.1"}))

    (body, data, headers) = received[0]
    assert body == {"b": 1, "a": 2}
    timestamp = headers["X-InfraWatch-Timestamp"]
    expected = hmac.new(b"s3cret", timestamp.encode() + b"." + data, hashlib.sha256).hexdigest()
    assert headers["X-InfraWatch-Signature"] == f"sha256={expected}"
    assert signature("s3cret", timestamp, data) == f"sha256={expected}"
    # A chat post carries no signature: its URL is the secret.
    _send(http_post, cast(Row[Any], SimpleNamespace(**{**vars(row), "kind": "slack"})), frozenset())
    assert "X-InfraWatch-Signature" not in received[1][2]


def test_a_webhook_that_resolves_to_a_private_address_is_refused_before_sending(
    sink: tuple[str, list[Any]],
) -> None:
    url, received = sink
    with pytest.raises(RefusedAddressError, match="private or local address"):
        check_address(f"{url}/hook", frozenset())
    row = SimpleNamespace(kind="webhook", url=f"{url}/hook", secret="s", payload={})  # noqa: S106  # a test key
    with pytest.raises(RefusedAddressError):
        _send(http_post, cast(Row[Any], row), frozenset())
    assert received == []  # nothing left the worker
    check_address(f"{url}/hook", frozenset({"127.0.0.1"}))  # an operator's test sink is allowed
