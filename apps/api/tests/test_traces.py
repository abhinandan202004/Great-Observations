from datetime import UTC, datetime, timedelta
from typing import Any
from uuid import uuid4

import pytest
from fastapi import HTTPException
from pydantic import ValidationError

from infrawatch_api.telemetry import LogEntry
from infrawatch_api.traces import window

NOW = datetime(2026, 12, 11, 12, tzinfo=UTC)


def test_a_range_ends_now_unless_given_and_spans_at_most_the_week_kept() -> None:
    assert window(NOW - timedelta(hours=1), NOW) == (NOW - timedelta(hours=1), NOW)
    assert window(NOW - timedelta(days=7), NOW)[0] == NOW - timedelta(days=7)
    with pytest.raises(HTTPException, match="7 days"):
        window(NOW - timedelta(days=8), NOW)
    with pytest.raises(HTTPException, match="before it ends"):
        window(NOW, NOW)
    start, end = window(datetime.now(UTC) - timedelta(minutes=5), None)
    assert end - start == pytest.approx(timedelta(minutes=5), abs=timedelta(seconds=5))


def test_a_log_line_names_its_trace_in_otlp_hex() -> None:
    line: dict[str, Any] = {"id": uuid4(), "time": NOW, "level": "info", "message": "ok"}
    trace, span = "4bf92f3577b34da6a3ce929d0e0e4736", "00f067aa0ba902b7"
    entry = LogEntry(**line, trace_id=trace, span_id=span)
    assert (entry.trace_id, entry.span_id) == (trace, span)
    assert LogEntry(**line).trace_id is None
    bads: list[dict[str, Any]] = [
        {"trace_id": "XYZ"},
        {"trace_id": trace.upper()},
        {"span_id": trace},
    ]
    for bad in bads:
        with pytest.raises(ValidationError):
            LogEntry(**line, **bad)
