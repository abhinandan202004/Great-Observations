from datetime import UTC, datetime, timedelta
from uuid import UUID

import pytest
from fastapi import HTTPException

from infrawatch_api.logs import bucket_seconds, filters, parse_cursor, top, where

NOW = datetime(2026, 12, 11, 12, tzinfo=UTC)
LINE = UUID("5f0c3a7e-1b2d-4c5e-9f00-0123456789ab")


def test_a_cursor_reads_back_the_line_it_names() -> None:
    assert parse_cursor(f"{NOW.isoformat()},{LINE}") == (NOW, LINE)
    assert parse_cursor(f"2026-12-11T12:00:00Z,{LINE}") == (NOW, LINE)


@pytest.mark.parametrize(
    "bad", ["", "2026-12-11T12:00:00Z", f"2026-12-11T12:00:00,{LINE}", "2026-12-11T12:00:00Z,x"]
)
def test_a_cursor_needs_a_zoned_time_and_a_line_id(bad: str) -> None:
    with pytest.raises(HTTPException, match="cursor"):
        parse_cursor(bad)


def test_only_the_filters_given_reach_the_query() -> None:
    clause, params = where(filters(NOW))
    assert clause == "l.time >= :since"
    assert params == {"since": NOW}

    clause, params = where(
        filters(
            NOW,
            NOW + timedelta(hours=1),
            service=["checkout", ""],
            level=["error"],
            q=" abc123 ",
            match=["host.name=web-1"],
        )
    )
    assert "s.name = ANY" in clause and "l.level = ANY" in clause and "l.trace_id = :q" in clause
    assert params["services"] == ["checkout"]
    assert params["q"] == "abc123"
    assert params["match"] == '{"host.name": "web-1"}'


def test_filters_refuse_a_backwards_range_and_a_malformed_match() -> None:
    with pytest.raises(HTTPException, match="before it ends"):
        filters(NOW, NOW)
    with pytest.raises(HTTPException, match="key=value"):
        filters(NOW, match=["no-equals"])


@pytest.mark.parametrize(
    ("span", "step"),
    [(timedelta(minutes=15), 15), (timedelta(hours=1), 60), (timedelta(seconds=30), 1)],
)
def test_about_sixty_bars_in_whole_seconds(span: timedelta, step: int) -> None:
    assert bucket_seconds(NOW - span, NOW) == step


def test_facet_values_rank_by_count_then_name() -> None:
    ranked = top({"b": 2, "a": 2, "c": 5, "d": 1}, n=3)
    assert [(c.value, c.count) for c in ranked] == [("c", 5), ("a", 2), ("b", 2)]
