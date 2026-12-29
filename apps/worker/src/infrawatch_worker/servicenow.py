"""Two-way ServiceNow synchronisation through the Table API (M16, G7, ADR 0028).

The API adds a link row as an incident is raised; this job does every call. It compares states
instead of replaying changes, so sending again after a failure repeats nothing. The incident's id
is the record's ``correlation_id``, looked up before a create: a create whose reply was lost is
found again, not repeated.
"""

import asyncio
import base64
import json
import os
import urllib.request
from collections.abc import Callable, Mapping
from datetime import datetime, timedelta
from http.client import HTTPException
from typing import Any
from urllib.error import HTTPError
from urllib.parse import quote, urlencode, urlsplit
from uuid import UUID

from sqlalchemy import Row, text
from sqlalchemy.ext.asyncio import AsyncConnection

from infrawatch_core.lifecycle import Move, Severity, Status, classify
from infrawatch_core.oncall import current_shift
from infrawatch_core.servicenow import ENDED, PRIORITY, moves, state_for
from infrawatch_worker.escalation import rotations
from infrawatch_worker.events import publish
from infrawatch_worker.mail import BATCH, retry_delay

Record = dict[str, Any]
# (method, path below the incident table, query, body) -> the answer's "result"
Call = Callable[[str, str, dict[str, str], Record | None], Any]

FIELDS = "sys_id,number,state,correlation_id"
READ_BATCH = 100
MAX_DELAY = timedelta(minutes=5)  # an instance that is back should catch up soon

DUE = text(
    "SELECT l.incident_id, l.record_id, l.sent_status, l.sent_severity, l.attempts, "
    "i.number, i.title, i.impact, i.description, i.severity, i.status, s.name AS service "
    "FROM servicenow_links l JOIN incidents i ON i.id = l.incident_id "
    "JOIN services s ON s.id = i.service_id "
    "WHERE l.next_attempt_at <= :now AND (l.record_id IS NULL "
    "OR l.sent_status IS DISTINCT FROM i.status OR l.sent_severity IS DISTINCT FROM i.severity) "
    # A record that ended there is left alone until the incident closes here too.
    "AND (i.status = 'closed' OR l.remote_state IS NULL OR l.remote_state NOT IN ('7', '8')) "
    "ORDER BY l.next_attempt_at, i.number LIMIT :batch FOR UPDATE OF l SKIP LOCKED"
)
SENT = text(
    "UPDATE servicenow_links SET record_id = :record, record_number = :number, "
    "sent_status = :status, sent_severity = :severity, remote_state = :state, attempts = 0, "
    "last_error = NULL WHERE incident_id = :incident"
)
SAME = text(
    "UPDATE servicenow_links SET sent_status = :status, last_error = NULL "
    "WHERE incident_id = :incident"
)
FAILED = text(
    "UPDATE servicenow_links SET attempts = attempts + 1, last_error = :error, "
    "next_attempt_at = :next WHERE incident_id = :incident"
)
# Links with nothing waiting to go out: where both sides changed, ours is sent first.
WATCHED = text(
    "SELECT l.incident_id, l.record_id, l.remote_state FROM servicenow_links l "
    "JOIN incidents i ON i.id = l.incident_id "
    "WHERE l.record_id IS NOT NULL AND i.status <> 'closed' AND (l.sent_status = i.status "
    "OR l.remote_state IN ('7', '8')) ORDER BY i.number"
)


class ServiceNowError(OSError):
    """The instance answered, but not with what the Table API promises."""


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    """urllib would send the credentials on to wherever a redirect points."""

    def redirect_request(self, *_: Any) -> None:
        return None


def client_from_env(env: Mapping[str, str]) -> Call | None:
    """The Table API caller, or None when no instance is configured; raises on a bad setting."""
    base = env.get("SERVICENOW_URL", "").rstrip("/")
    if not base:
        return None
    user, password = env.get("SERVICENOW_USER", ""), env.get("SERVICENOW_PASSWORD", "")
    if not (user and password):
        raise ValueError("SERVICENOW_URL also needs SERVICENOW_USER and SERVICENOW_PASSWORD")
    parts = urlsplit(base)
    stand_ins = env.get("WEBHOOK_ALLOW_HOSTS", "").split(",")
    if parts.scheme != "https" and not (parts.scheme == "http" and parts.hostname in stand_ins):
        raise ValueError("SERVICENOW_URL must start with https://")
    credentials = base64.b64encode(f"{user}:{password}".encode()).decode()
    headers = {
        "Authorization": f"Basic {credentials}",
        "Accept": "application/json",
        "Content-Type": "application/json",
    }
    opener = urllib.request.build_opener(_NoRedirect)

    def call(method: str, path: str, query: dict[str, str], body: Record | None) -> Any:
        url = f"{base}/api/now/table/incident{path}?{urlencode(query, quote_via=quote)}"
        data = json.dumps(body).encode() if body is not None else None
        request = urllib.request.Request(  # noqa: S310  # the scheme is checked above
            url, data=data, headers=headers, method=method
        )
        try:
            with opener.open(request, timeout=10) as response:
                return json.loads(response.read())["result"]
        except (ValueError, KeyError, TypeError) as error:
            # A sleeping developer instance answers 200 with a web page.
            raise ServiceNowError(
                "The answer was not from the Table API; the instance may be asleep"
            ) from error
        except HTTPException as error:
            raise ServiceNowError(f"The connection broke: {error!r}") from error

    return call


def fields(row: Row[Any], web: str, close_code: str) -> Record:
    """The record as it should be now."""
    status = Status(row.status)
    impact, urgency = PRIORITY[Severity(row.severity)]
    link = f"{web}/incidents/{row.incident_id}"
    record: Record = {
        "short_description": row.title,
        "description": (
            f"{row.description}\n\nImpact: {row.impact}\nService: {row.service}\n"
            f"InfraWatch incident #{row.number}: {link}"
        ),
        "impact": impact,
        "urgency": urgency,
        "state": state_for(status).value,
    }
    if status in (Status.RESOLVED, Status.CLOSED):  # ServiceNow requires both to resolve
        record["close_code"] = close_code
        record["close_notes"] = f"{status.value.capitalize()} in InfraWatch: {link}"
    return record


def send(call: Call, row: Row[Any], wanted: Record) -> Record:
    """Create the record or bring it up to date; return it as ServiceNow now has it."""
    key = str(row.incident_id)
    if row.record_id:
        found = call("GET", f"/{row.record_id}", {"sysparm_fields": FIELDS}, None)
    else:
        query = {
            "sysparm_query": f"correlation_id={key}",
            "sysparm_fields": FIELDS,
            "sysparm_limit": "1",
        }
        # ServiceNow ignores a condition it does not understand, so the match is checked here.
        matches = [r for r in call("GET", "", query, None) if r.get("correlation_id") == key]
        if not matches:
            body = {**wanted, "correlation_id": key, "correlation_display": "InfraWatch"}
            return dict(call("POST", "", {"sysparm_fields": FIELDS}, body))
        found = matches[0]
    if found["state"] in ENDED:
        return dict(found)
    return dict(call("PATCH", f"/{found['sys_id']}", {"sysparm_fields": FIELDS}, wanted))


async def _push(conn: AsyncConnection, call: Call, now: datetime) -> tuple[int, str | None]:
    """Send what changed here; return how many went out and why the pass stopped, if it did."""
    web = os.environ.get("WEB_URL", "http://localhost:3000")
    close_code = os.environ.get("SERVICENOW_CLOSE_CODE") or "Solution provided"
    sent = 0
    for row in (await conn.execute(DUE, {"now": now, "batch": BATCH})).all():
        if (
            row.record_id
            and row.sent_severity == row.severity
            and state_for(Status(row.sent_status)) is state_for(Status(row.status))
        ):
            # The same state to ServiceNow: sending it could undo an On Hold set there.
            await conn.execute(SAME, {"incident": row.incident_id, "status": row.status})
            continue
        wanted = fields(row, web, close_code)
        try:
            record = await asyncio.to_thread(send, call, row, wanted)
            done = {"record": record["sys_id"], "number": record["number"]}
        except (OSError, KeyError, TypeError, ValueError) as error:
            delay = min(retry_delay(row.attempts + 1), MAX_DELAY)
            message = _explain(error)
            await conn.execute(
                FAILED, {"incident": row.incident_id, "error": message, "next": now + delay}
            )
            if isinstance(error, HTTPError) and error.code < 500 and error.code not in (401, 429):
                continue  # about this record only
            return sent, message  # the instance itself: the rest would only wait for timeouts
        ended = record["state"] in ENDED
        await conn.execute(
            SENT,
            {
                **done,
                "incident": row.incident_id,
                "status": row.status,
                "severity": row.severity,
                # What we asked for, so a state ServiceNow changed on its own still counts as news.
                "state": record["state"] if ended else wanted["state"],
            },
        )
        sent += 1
    return sent, None


def _explain(error: Exception) -> str:
    """The error in words, with ServiceNow's own message where it sent one."""
    if isinstance(error, HTTPError):
        try:
            told = json.loads(error.read())["error"]["message"]
        except (OSError, ValueError, KeyError, TypeError):
            told = error.reason
        return f"HTTP {error.code}: {told}"[:500]
    return str(error)[:500] or type(error).__name__


def _read(call: Call, ids: list[str]) -> dict[str, str]:
    """Each record's state by its id."""
    query = {
        "sysparm_query": f"sys_idIN{','.join(ids)}",
        "sysparm_fields": FIELDS,
        "sysparm_limit": str(len(ids)),
    }
    return {r["sys_id"]: r["state"] for r in call("GET", "", query, None)}


async def _apply(conn: AsyncConnection, incident: UUID, state: str, now: datetime) -> int:
    """Bring one ServiceNow change in, as far as the lifecycle here allows."""
    current = (
        await conn.execute(
            text(
                "SELECT i.status, l.sent_status FROM incidents i "
                "JOIN servicenow_links l ON l.incident_id = i.id WHERE i.id = :id FOR UPDATE OF i"
            ),
            {"id": incident},
        )
    ).one()
    status = Status(current.status)
    # Changed here meanwhile: theirs is only noted, and ours goes out on the next pass.
    ours_first = current.status != current.sent_status
    steps = [] if ours_first else moves(status, state)
    for target in steps:
        await _move(conn, incident, status, target)
        status = target
    await conn.execute(
        text(
            "UPDATE servicenow_links SET remote_state = :state, sent_status = :status "
            "WHERE incident_id = :id"
        ),
        {
            "id": incident,
            "state": state,
            "status": current.sent_status if ours_first else status.value,
        },
    )
    if not steps:
        return 0
    await publish(conn, incident, "status")
    if status is Status.RESOLVED:
        await _email_resolved(conn, incident, now)
    return 1


async def _move(conn: AsyncConnection, incident: UUID, current: Status, target: Status) -> None:
    """One status change with its event and audit entry, as the API writes them."""
    move = classify(current, target)
    reopening = move is Move.REOPEN
    reason = "Reopened in ServiceNow" if reopening else None
    await conn.execute(
        text("UPDATE incidents SET status = :status WHERE id = :id"),
        {"id": incident, "status": target.value},
    )
    await conn.execute(
        text(
            "INSERT INTO status_events "
            "(incident_id, actor_id, from_status, to_status, reason, reopens) "
            "SELECT CAST(:id AS uuid), u.id, CAST(:from AS text), CAST(:to AS text), "
            "CAST(:reason AS text), CASE WHEN CAST(:reopening AS boolean) THEN "
            "(SELECT max(e.id) FROM status_events e "
            "WHERE e.incident_id = CAST(:id AS uuid) AND e.to_status = 'resolved') END "
            "FROM users u WHERE u.email = 'servicenow@infrawatch.invalid'"
        ),
        {
            "id": incident,
            "from": current.value,
            "to": target.value,
            "reason": reason,
            "reopening": reopening,
        },
    )
    detail = {"from": current.value, "to": target.value, "reason": reason or ""}
    await conn.execute(
        text(
            "INSERT INTO audit_log (actor_id, action, target_type, target_id, detail) "
            "SELECT u.id, CAST(:action AS text), 'incident', CAST(:target AS text), "
            "CAST(:detail AS jsonb) "
            "FROM users u WHERE u.email = 'servicenow@infrawatch.invalid'"
        ),
        {
            "action": f"incident.{move.value}",
            "target": str(incident),
            "detail": json.dumps(detail),
        },
    )


async def _email_resolved(conn: AsyncConnection, incident: UUID, now: datetime) -> None:
    """The team email the API queues when an incident resolves (infrawatch_api.notifications)."""
    row = (
        await conn.execute(
            text(
                "SELECT i.number, i.title, i.impact, i.severity, s.name AS service "
                "FROM incidents i JOIN services s ON s.id = i.service_id WHERE i.id = :id"
            ),
            {"id": incident},
        )
    ).one()
    teams = (
        await conn.execute(
            text(
                "SELECT t.id, t.group_email FROM team_tasks tt JOIN teams t ON t.id = tt.team_id "
                "WHERE tt.incident_id = :id ORDER BY t.name"
            ),
            {"id": incident},
        )
    ).all()
    found, emails = await rotations(conn)
    shifts = [current_shift(found[t.id], now) for t in teams if t.id in found]
    web = os.environ.get("WEB_URL", "http://localhost:3000")
    await conn.execute(
        text(
            "INSERT INTO outbox (idempotency_key, kind, incident_id, to_addresses, cc_addresses, "
            "subject, body) VALUES (:key || ':' || txid_current(), 'incident.resolved', :incident, "
            "CAST(:to AS text[]), CAST(:cc AS text[]), :subject, :body)"
        ),
        {
            "key": f"incident.resolved:{incident}",
            "incident": incident,
            "to": [t.group_email for t in teams],
            "cc": sorted({emails[shift.member] for shift in shifts if shift}),
            "subject": f"[InfraWatch] {row.severity} #{row.number} Resolved: {row.title}",
            "body": (
                f"{row.title}\n\nSeverity: {row.severity}\nStatus: resolved, in ServiceNow\n"
                f"Service: {row.service}\nImpact: {row.impact}\n\n{web}/incidents/{incident}\n"
            ),
        },
    )


async def sync(conn: AsyncConnection, call: Call | None, now: datetime) -> int:
    """One pass, out then in; return how many incidents changed on either side."""
    if call is None or not await conn.scalar(text("SELECT enabled FROM servicenow_settings")):
        return 0
    count, problem = await _push(conn, call, now)
    watched = (await conn.execute(WATCHED)).all()
    states: dict[str, str] = {}
    if problem is None:
        try:
            for start in range(0, len(watched), READ_BATCH):
                ids = [w.record_id for w in watched[start : start + READ_BATCH]]
                states |= await asyncio.to_thread(_read, call, ids)
        except (OSError, KeyError, TypeError, ValueError) as error:
            problem = _explain(error)
    # Incident rows are locked only from here on, when every call to ServiceNow is done.
    for link in watched:
        state = states.get(link.record_id)
        if state is not None and state != link.remote_state:
            count += await _apply(conn, link.incident_id, state, now)
    await conn.execute(
        text(
            "UPDATE servicenow_settings SET last_error = CAST(:error AS text), "
            "checked_at = CASE WHEN CAST(:error AS text) IS NULL "
            "THEN CAST(:now AS timestamptz) ELSE checked_at END"
        ),
        {"error": problem, "now": now},
    )
    return count
