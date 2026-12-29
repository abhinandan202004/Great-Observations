"""A stand-in for ServiceNow's incident Table API, for scripts/check-servicenow.sh only.

It keeps records in memory and answers the few calls the worker makes. POST /_mode with ``ok``,
``down`` (every call fails) or ``lose`` (the next create is stored but its reply never arrives)
rehearses the failures a real instance cannot be asked for.
"""

import json
import re
from http.server import BaseHTTPRequestHandler, HTTPServer
from typing import Any
from urllib.parse import parse_qs, urlsplit
from uuid import uuid4

TABLE = "/api/now/table/incident"
records: dict[str, dict[str, Any]] = {}
mode = "ok"


class Handler(BaseHTTPRequestHandler):
    def answer(self, status: int, body: object = None) -> None:
        data = json.dumps(body).encode() if body is not None else b""
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def refuse(self, status: int, message: str) -> None:
        self.answer(status, {"error": {"message": message, "detail": None}, "status": "failure"})

    def handle_call(self) -> None:
        global mode
        url = urlsplit(self.path)
        body = self.rfile.read(int(self.headers["Content-Length"] or 0))
        if url.path == "/_mode":
            mode = body.decode()
            return self.answer(200, mode)
        if mode == "down":
            return self.refuse(503, "The stand-in is down")
        if not (self.headers["Authorization"] or "").startswith("Basic "):
            return self.refuse(401, "User Not Authenticated")
        key = url.path.removeprefix(TABLE).strip("/")
        if not url.path.startswith(TABLE) or (key and key not in records):
            return self.refuse(404, "No Record found")
        if self.command == "POST":
            record = {"sys_id": uuid4().hex, "number": f"INC{len(records) + 1:07}", "state": "1"}
            records[record["sys_id"]] = record | json.loads(body)
            if mode == "lose":
                mode = "ok"
                self.close_connection = True
                return None
            return self.answer(201, {"result": records[record["sys_id"]]})
        if self.command == "PATCH":
            change = json.loads(body)
            if change.get("state") == "6" and not (records[key] | change).get("close_code"):
                return self.refuse(403, "Data Policy Exception: Resolution code is mandatory")
            records[key].update(change)
        if self.command == "DELETE":
            del records[key]
            return self.answer(204)
        if key:
            return self.answer(200, {"result": records[key]})
        found = list(records.values())
        query = parse_qs(url.query).get("sysparm_query", [""])[0]
        if match := re.fullmatch(r"correlation_id=(.+)", query):
            found = [r for r in found if r.get("correlation_id") == match[1]]
        elif match := re.fullmatch(r"sys_idIN(.+)", query):
            found = [r for r in found if r["sys_id"] in match[1].split(",")]
        return self.answer(200, {"result": found})

    do_GET = do_POST = do_PATCH = do_DELETE = handle_call  # noqa: N815


if __name__ == "__main__":
    HTTPServer(("", 9100), Handler).serve_forever()
