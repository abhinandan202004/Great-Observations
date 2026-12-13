"""``python -m infrawatch_api.importer <file> --as <admin email>``: load past incidents (G6.9).

Each row is one past incident and its approved runbook, from a sanitised export of another
system: JSON (a list of objects) or CSV (one column per field), read from a file or, with
``-``, from standard input. Every row is checked with the API's own rules; a bad row is
rejected with its reasons and the others still load. ``ref`` is the source system's id, so
importing the same file twice stores each incident once. Imported incidents are closed, send no
email, and are embedded by the worker for similar-incident search within seconds.

Fields: ref, title, impact, description, severity, service, raised_at, closed_at, timeline,
root_cause_category, root_cause, contributing_factors, remediation, workaround.
"""

import argparse
import asyncio
import csv
import io
import json
import os
import sys
from datetime import UTC, datetime
from typing import Any, Self
from uuid import UUID

from pydantic import AwareDatetime, Field, ValidationError, model_validator
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncConnection, AsyncEngine, create_async_engine

from infrawatch_api.audit import record
from infrawatch_api.incidents import RaiseIn
from infrawatch_api.runbooks import RunbookIn
from infrawatch_core.roles import Role
from infrawatch_core.runbook import Runbook, missing

NOTE = "Imported; similar incidents were not recorded."


class ImportRow(RaiseIn, RunbookIn):
    ref: str = Field(min_length=1, max_length=200)
    raised_at: AwareDatetime
    closed_at: AwareDatetime
    none_similar: str = Field(default=NOTE, max_length=2000)

    @model_validator(mode="after")
    def _in_order(self) -> Self:
        if self.closed_at < self.raised_at:
            raise ValueError("closed_at is before raised_at")
        if self.closed_at > datetime.now(UTC):
            raise ValueError("closed_at is in the future")
        gaps = missing(
            Runbook(
                self.timeline,
                self.root_cause,
                self.contributing_factors,
                self.remediation,
                self.workaround,
                [],
                self.none_similar,
            )
        )
        if gaps:
            raise ValueError(f"empty: {', '.join(gaps)}")
        return self


def parse(raw: str, form: str) -> list[dict[str, Any]]:
    if form == "csv":
        return list(csv.DictReader(io.StringIO(raw)))
    rows = json.loads(raw)
    if not isinstance(rows, list) or not all(isinstance(row, dict) for row in rows):
        raise ValueError("JSON input must be a list of objects")
    return rows


def reasons(error: ValidationError) -> str:
    return "; ".join(
        f"{'.'.join(str(p) for p in e['loc']) or 'row'}: {e['msg'].removeprefix('Value error, ')}"
        for e in error.errors()
    )


async def _store(conn: AsyncConnection, row: ImportRow, actor: UUID) -> str | None:
    """Insert one incident and its approved runbook; the reason it was refused, otherwise."""
    if (
        await conn.execute(
            text("SELECT 1 FROM incidents WHERE import_ref = :ref"), {"ref": row.ref}
        )
    ).first():
        return "already imported"
    service = (
        await conn.execute(
            text("SELECT id, team_id FROM services WHERE name = :name"), {"name": row.service}
        )
    ).first()
    if service is None:
        return f"unknown service {row.service!r}"
    incident_id = (
        await conn.execute(
            text(
                "INSERT INTO incidents (title, impact, description, severity, service_id, "
                "caller_id, status, raised_at, import_ref) VALUES (:title, :impact, "
                ":description, :severity, :service, :actor, 'closed', :raised_at, :ref) "
                "RETURNING id"
            ),
            {
                **row.model_dump(include={"title", "impact", "description", "raised_at", "ref"}),
                "severity": row.severity.value,
                "service": service.id,
                "actor": actor,
            },
        )
    ).scalar_one()
    await conn.execute(
        text(
            "INSERT INTO status_events (incident_id, time, actor_id, from_status, to_status, "
            "reason) VALUES (:id, :raised, :actor, NULL, 'raised', NULL), "
            "(:id, :closed, :actor, 'raised', 'closed', 'Imported')"
        ),
        {"id": incident_id, "raised": row.raised_at, "closed": row.closed_at, "actor": actor},
    )
    await conn.execute(
        text("INSERT INTO team_tasks (incident_id, team_id) VALUES (:id, :team)"),
        {"id": incident_id, "team": service.team_id},
    )
    version_id = (
        await conn.execute(
            text(
                "INSERT INTO runbook_versions (incident_id, version, author_id, created_at, "
                "timeline, root_cause_category, root_cause, contributing_factors, remediation, "
                "workaround, similar_incident_ids, none_similar) VALUES (:id, 1, :actor, :closed, "
                ":timeline, :category, :root_cause, :contributing_factors, :remediation, "
                ":workaround, '{}', :none_similar) RETURNING id"
            ),
            {
                **row.model_dump(
                    include={
                        "timeline",
                        "root_cause",
                        "contributing_factors",
                        "remediation",
                        "workaround",
                        "none_similar",
                    }
                ),
                "id": incident_id,
                "actor": actor,
                "closed": row.closed_at,
                "category": row.root_cause_category.value,
            },
        )
    ).scalar_one()
    # Approved in the source system; the importing Admin vouches for it here.
    await conn.execute(
        text(
            "INSERT INTO runbook_reviews (version_id, decision, reviewer_id, reviewed_at, comment) "
            "VALUES (:version, 'approved', :actor, :closed, 'Approved before import')"
        ),
        {"version": version_id, "actor": actor, "closed": row.closed_at},
    )
    await record(
        conn,
        actor_id=actor,
        action="incident.import",
        target_type="incident",
        target_id=str(incident_id),
        detail={"ref": row.ref, "service": row.service, "category": row.root_cause_category.value},
    )
    return None


async def run(engine: AsyncEngine, rows: list[dict[str, Any]], admin: str) -> list[str]:
    """Import every row; one report line per row."""
    async with engine.connect() as conn:
        actor = (
            await conn.execute(
                text(
                    "SELECT u.id FROM users u JOIN user_roles r ON r.user_id = u.id "
                    "WHERE u.email = :email AND r.role = :admin"
                ),
                {"email": admin, "admin": Role.ADMIN.value},
            )
        ).scalar_one_or_none()
    if actor is None:
        raise SystemExit(f"{admin} is not an Admin")
    report = []
    for number, raw in enumerate(rows, start=1):
        label = f"row {number} ({raw.get('ref') or 'no ref'})"
        try:
            row = ImportRow.model_validate(raw)
        except ValidationError as error:
            report.append(f"{label}: rejected: {reasons(error)}")
            continue
        async with engine.begin() as conn:  # one transaction per row: a bad one spoils no other
            refused = await _store(conn, row, actor)
        report.append(f"{label}: " + (f"rejected: {refused}" if refused else "accepted"))
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    parser.add_argument("file", help="a .json or .csv file, or - for standard input")
    parser.add_argument("--as", dest="admin", required=True, help="the importing Admin's email")
    parser.add_argument("--format", choices=["json", "csv"], help="default: from the file name")
    args = parser.parse_args()
    form = args.format or ("csv" if args.file.endswith(".csv") else "json")
    if args.file == "-":
        raw = sys.stdin.read()
    else:
        with open(args.file, encoding="utf-8-sig", newline="") as source:
            raw = source.read()
    try:
        rows = parse(raw, form)
    except (ValueError, csv.Error) as error:
        raise SystemExit(f"Cannot read {args.file}: {error}") from error

    async def go() -> list[str]:
        engine = create_async_engine(os.environ["DATABASE_URL"])
        try:
            return await run(engine, rows, args.admin)
        finally:
            await engine.dispose()

    report = asyncio.run(go())
    print("\n".join(report))
    accepted = sum(line.endswith(": accepted") for line in report)
    print(f"{accepted} accepted, {len(report) - accepted} rejected.")


if __name__ == "__main__":
    main()
