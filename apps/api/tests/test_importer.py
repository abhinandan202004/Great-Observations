from datetime import UTC, datetime, timedelta
from typing import Any

import pytest
from pydantic import ValidationError

from infrawatch_api.importer import NOTE, ImportRow, parse, reasons

RAISED = datetime(2026, 1, 5, 9, 0, tzinfo=UTC)


def good(**change: Any) -> dict[str, Any]:
    return {
        "ref": "INC-1",
        "title": "Checkout errors after deploy",
        "impact": "Orders failed",
        "description": "Error rate rose to 30%",
        "severity": "P2",
        "service": "checkout",
        "raised_at": RAISED.isoformat(),
        "closed_at": (RAISED + timedelta(hours=2)).isoformat(),
        "timeline": "09:00 alert; 09:20 rollback",
        "root_cause_category": "code_or_deploy",
        "root_cause": "A release dropped a retry",
        "contributing_factors": "No canary",
        "remediation": "Restore the retry",
        "workaround": "Rollback",
        **change,
    }


def refusal(row: dict[str, Any]) -> str:
    with pytest.raises(ValidationError) as caught:
        ImportRow.model_validate(row)
    return reasons(caught.value)


def test_a_complete_row_is_accepted_and_says_similar_incidents_were_not_recorded() -> None:
    row = ImportRow.model_validate(good())
    assert row.none_similar == NOTE
    assert row.closed_at - row.raised_at == timedelta(hours=2)


def test_rows_are_refused_with_every_reason() -> None:
    assert "severity" in refusal(good(severity="P9"))
    assert "root_cause_category" in refusal(good(root_cause_category="gremlins"))
    assert "empty: root_cause, workaround" in refusal(good(root_cause=" ", workaround=""))
    assert "closed_at is before raised_at" in refusal(
        good(closed_at=RAISED.replace(hour=8).isoformat())
    )
    assert "in the future" in refusal(good(closed_at="2999-01-01T00:00:00Z"))
    assert "timezone" in refusal(good(raised_at="2026-01-05T09:00:00"))
    assert "ref" in refusal({k: v for k, v in good().items() if k != "ref"})


def test_csv_and_json_read_the_same_fields() -> None:
    assert parse('[{"ref": "a"}]', "json") == [{"ref": "a"}]
    assert parse("ref,title\nINC-1,Errors\n", "csv") == [{"ref": "INC-1", "title": "Errors"}]
    with pytest.raises(ValueError, match="list of objects"):
        parse('{"ref": "a"}', "json")
