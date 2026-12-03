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

from infrawatch_worker.hooks import describe, http_post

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


@pytest.fixture
def sink() -> Iterator[tuple[str, list[Any]]]:
    received: list[Any] = []

    class Handler(BaseHTTPRequestHandler):
        def log_request(self, code: int | str = "-", size: int | str = "-") -> None:
            pass

        def do_POST(self) -> None:
            received.append(json.loads(self.rfile.read(int(self.headers["Content-Length"]))))
            self.send_response(500 if self.path == "/broken" else 200)
            self.send_header("Content-Length", "0")
            self.end_headers()

    server = HTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{server.server_port}", received
    server.shutdown()


def test_a_post_sends_the_payload_and_a_failure_answer_raises(sink: tuple[str, list[Any]]) -> None:
    url, received = sink
    http_post(f"{url}/ok", {"text": "hi"})
    with pytest.raises(HTTPError):
        http_post(f"{url}/broken", {"text": "again"})

    assert received == [{"text": "hi"}, {"text": "again"}]
