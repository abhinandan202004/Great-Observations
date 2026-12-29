import json
import threading
from collections.abc import Iterator
from http.server import BaseHTTPRequestHandler, HTTPServer
from types import SimpleNamespace
from typing import Any, ClassVar, cast
from uuid import UUID

import pytest
from sqlalchemy import Row

from infrawatch_worker.servicenow import ServiceNowError, client_from_env, fields, send

INCIDENT = UUID("7a1f0c52-0000-4000-8000-000000000001")
ENV = {
    "SERVICENOW_URL": "https://dev1.service-now.com",
    "SERVICENOW_USER": "sync",
    "SERVICENOW_PASSWORD": "secret",
}


def row(**overrides: object) -> Row[Any]:
    values = {
        "incident_id": INCIDENT,
        "record_id": None,
        "number": 12,
        "title": "Checkout payments fail",
        "impact": "Some orders fail",
        "description": "Timeouts at the provider",
        "severity": "P2",
        "status": "raised",
        "service": "checkout",
    }
    return cast(Row[Any], SimpleNamespace(**(values | overrides)))


class Table:
    """ServiceNow's incident table in memory, answering as the Table API does."""

    def __init__(self, *records: dict[str, Any]) -> None:
        self.records = list(records)
        self.writes: list[str] = []

    def __call__(
        self, method: str, path: str, query: dict[str, str], body: dict[str, Any] | None
    ) -> Any:
        if method == "GET" and not path:
            return self.records  # as when a condition is ignored: everything comes back
        if method == "GET":
            return next(r for r in self.records if path == f"/{r['sys_id']}")
        self.writes.append(method)
        if method == "POST":
            self.records.append({"sys_id": "new", "number": "INC001", **(body or {})})
            return self.records[-1]
        record = next(r for r in self.records if path == f"/{r['sys_id']}")
        record.update(body or {})
        return record


def test_the_record_carries_the_incident() -> None:
    record = fields(row(), "http://web", "Solution provided")
    assert record["short_description"] == "Checkout payments fail"
    assert (record["impact"], record["urgency"], record["state"]) == ("1", "2", "1")
    assert f"http://web/incidents/{INCIDENT}" in record["description"]
    assert "close_code" not in record


def test_resolving_sends_what_servicenow_requires() -> None:
    record = fields(row(status="resolved"), "http://web", "Solution provided")
    assert record["state"] == "6"
    assert record["close_code"] == "Solution provided"
    assert record["close_notes"].startswith("Resolved in InfraWatch")


def test_a_create_whose_reply_was_lost_is_adopted_not_repeated() -> None:
    other = {"sys_id": "x", "number": "INC9", "state": "1", "correlation_id": ""}
    table = Table(other)
    wanted = fields(row(), "http://web", "")
    first = send(table, row(), wanted)
    assert first["sys_id"] == "new"
    assert first["correlation_id"] == str(INCIDENT)
    assert send(table, row(), wanted)["sys_id"] == "new"
    assert table.writes == ["POST", "PATCH"]


def test_a_record_that_ended_there_is_left_alone() -> None:
    table = Table({"sys_id": "a", "number": "INC1", "state": "7", "correlation_id": str(INCIDENT)})
    assert send(table, row(record_id="a", status="mitigating"), {"state": "2"})["state"] == "7"
    assert table.writes == []


def test_no_instance_means_no_client() -> None:
    assert client_from_env({}) is None


@pytest.mark.parametrize(
    "bad", [{"SERVICENOW_PASSWORD": ""}, {"SERVICENOW_URL": "http://dev1.service-now.com"}]
)
def test_a_half_configured_or_unencrypted_instance_stops_the_worker(bad: dict[str, str]) -> None:
    with pytest.raises(ValueError, match="SERVICENOW_URL"):
        client_from_env(ENV | bad)


class Handler(BaseHTTPRequestHandler):
    seen: ClassVar[list[tuple[str, str | None]]] = []

    def do_GET(self) -> None:
        self.seen.append((self.path, self.headers["Authorization"]))
        body = json.dumps({"result": [{"sys_id": "a"}]}).encode()
        if "asleep" in self.path:
            body = b"<html>Your instance is hibernating</html>"
        self.send_response(302 if "moved" in self.path else 200)
        self.send_header("Location", "/elsewhere")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *_: object) -> None:
        pass


@pytest.fixture
def instance() -> Iterator[str]:
    Handler.seen.clear()
    server = HTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{server.server_port}"
    server.shutdown()


def test_calls_reach_the_table_api_signed_in(instance: str) -> None:
    call = client_from_env(ENV | {"SERVICENOW_URL": instance, "WEBHOOK_ALLOW_HOSTS": "127.0.0.1"})
    assert call is not None
    assert call("GET", "", {"sysparm_query": "sys_idINa,b"}, None) == [{"sys_id": "a"}]
    path, authorization = Handler.seen[0]
    assert path == "/api/now/table/incident?sysparm_query=sys_idINa%2Cb"
    assert authorization == "Basic c3luYzpzZWNyZXQ="


def test_a_sleeping_instance_and_a_redirect_are_failures(instance: str) -> None:
    call = client_from_env(ENV | {"SERVICENOW_URL": instance, "WEBHOOK_ALLOW_HOSTS": "127.0.0.1"})
    assert call is not None
    with pytest.raises(ServiceNowError, match="asleep"):
        call("GET", "/asleep", {}, None)
    with pytest.raises(OSError, match="302"):
        call("GET", "/moved", {}, None)
    assert len(Handler.seen) == 2  # the credentials never followed the redirect
