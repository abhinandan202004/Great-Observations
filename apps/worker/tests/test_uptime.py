import threading
import time
from collections.abc import Iterator
from http.server import BaseHTTPRequestHandler, HTTPServer
from types import SimpleNamespace
from typing import Any, cast

import pytest
from sqlalchemy import Row

from infrawatch_worker.uptime import http_probe


@pytest.fixture
def site() -> Iterator[str]:
    class Handler(BaseHTTPRequestHandler):
        def log_request(self, code: int | str = "-", size: int | str = "-") -> None:
            pass

        def do_GET(self) -> None:
            if self.path == "/slow":
                time.sleep(2)
            code = {"/broken": 500, "/moved": 302}.get(self.path, 200)
            body = b"status: all good"
            self.send_response(code)
            if code == 302:
                self.send_header("Location", "/elsewhere")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

    server = HTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{server.server_port}"
    server.shutdown()


def check(url: str, **overrides: object) -> Row[Any]:
    fields = {"url": url, "expected_status": "2xx", "body_contains": None, "timeout_seconds": 5}
    return cast(Row[Any], SimpleNamespace(**(fields | overrides)))


def test_a_2xx_answer_is_up_and_timed(site: str) -> None:
    result = http_probe(check(f"{site}/health"))
    assert result.up and result.status == 200 and result.error is None
    assert result.ms is not None and result.ms >= 0


def test_an_unexpected_status_is_down_with_the_status_named(site: str) -> None:
    result = http_probe(check(f"{site}/broken"))
    assert not result.up and result.status == 500
    assert result.error == "HTTP 500, expected 2xx"


def test_a_redirect_is_not_followed_so_3xx_can_be_expected(site: str) -> None:
    assert http_probe(check(f"{site}/moved", expected_status="3xx")).up
    assert http_probe(check(f"{site}/moved")).status == 302


def test_the_body_must_contain_the_text_when_one_is_set(site: str) -> None:
    assert http_probe(check(f"{site}/health", body_contains="all good")).up
    missing = http_probe(check(f"{site}/health", body_contains="degraded"))
    assert not missing.up and "does not contain" in (missing.error or "")


def test_a_timeout_or_refused_connection_is_down_without_a_status(site: str) -> None:
    slow = http_probe(check(f"{site}/slow", timeout_seconds=1))
    assert not slow.up and slow.status is None and slow.error
    closed = http_probe(check("http://127.0.0.1:1/"))
    assert not closed.up and closed.status is None


def test_a_metadata_address_is_refused_before_anything_is_sent() -> None:
    result = http_probe(check("http://169.254.169.254/latest/meta-data"))
    assert not result.up and result.error and result.error.startswith("refused:")
