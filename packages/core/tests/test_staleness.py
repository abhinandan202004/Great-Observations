from datetime import UTC, datetime, timedelta

from infrawatch_core.staleness import LIMITS, Reason, stale

NOW = datetime(2026, 12, 24, 12, tzinfo=UTC)


def test_each_reason_applies_only_past_its_own_limit() -> None:
    at_the_limit = {reason: NOW - limit for reason, limit in LIMITS.items()}
    assert stale(at_the_limit, NOW) == []
    for reason in Reason:
        past = at_the_limit | {reason: at_the_limit[reason] - timedelta(seconds=1)}
        assert stale(past, NOW) == [reason]


def test_never_recorded_is_stale() -> None:
    assert stale(dict.fromkeys(Reason), NOW) == list(Reason)
