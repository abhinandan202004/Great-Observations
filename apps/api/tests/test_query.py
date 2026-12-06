from datetime import UTC, datetime, timedelta

import pytest
from fastapi import HTTPException

from infrawatch_api.query import matches, plan, statement

NOW = datetime(2026, 12, 3, 12, tzinfo=UTC)


def ago(**span: float) -> datetime:
    return NOW - timedelta(**span)


@pytest.mark.parametrize(
    ("start", "picked"),
    [
        (ago(minutes=15), ("raw", 5)),  # 3 s per point, raised to the 5 s floor
        (ago(hours=6), ("1m", 120)),  # 72 s per point reads the minute rollup, in whole minutes
        (ago(days=7), ("1m", 2040)),
        (ago(days=90), ("1h", 28800)),  # 7.2 h per point reads the hour rollup, whole hours
    ],
)
def test_about_300_points_and_the_step_picks_the_source(
    start: datetime, picked: tuple[str, int]
) -> None:
    assert plan(start, NOW, None, "avg") == picked


def test_a_given_step_rounds_up_to_the_sources_resolution() -> None:
    assert plan(ago(hours=6), NOW, 90, "avg") == ("1m", 120)
    assert plan(ago(days=30), NOW, 5000, "max") == ("1h", 7200)
    assert plan(ago(minutes=5), NOW, 1, "avg") == ("raw", 5)


def test_p95_reads_raw_samples_for_at_most_a_day() -> None:
    assert plan(ago(hours=24), NOW, None, "p95")[0] == "raw"
    with pytest.raises(HTTPException, match="24 hours"):
        plan(ago(hours=25), NOW, None, "p95")


@pytest.mark.parametrize(
    ("start", "end", "step", "reason"),
    [
        (NOW, NOW, None, "start before it ends"),
        (ago(days=400), NOW, None, "at most a year"),
        (ago(days=7), NOW, 60, "more than 2000 points"),
    ],
)
def test_refuses_ranges_it_cannot_serve(
    start: datetime, end: datetime, step: int | None, reason: str
) -> None:
    with pytest.raises(HTTPException, match=reason) as refused:
        plan(start, end, step, "avg")
    assert refused.value.status_code == 422


def test_filters_parse_as_labels_to_contain() -> None:
    assert matches(["host.name=demo-host-1", " mountpoint = / "]) == {
        "host.name": "demo-host-1",
        "mountpoint": "/",
    }
    with pytest.raises(HTTPException):
        matches(["host.name"])
    with pytest.raises(HTTPException):
        matches(["=x"])
    with pytest.raises(HTTPException):
        matches([f"k{i}=v" for i in range(11)])


def test_the_statement_reads_the_chosen_source_and_aggregate() -> None:
    raw = statement("raw", "p95", rate=False)
    assert "FROM metric_samples" in raw and "percentile_cont(0.95)" in raw
    hourly = statement("1h", "avg", rate=False)
    assert "FROM metrics_1h" in hourly and "sum(sum) / sum(count)" in hourly
    rated = statement("1m", "sum", rate=True)
    assert "last(last, bucket)" in rated and "lag(last)" in rated and "WHERE v >= 0" in rated
    # rollup rows know their newest sample, so the minute still filling divides by real time
    assert "max(seen) AS seen" in rated and "lag(seen)" in rated
