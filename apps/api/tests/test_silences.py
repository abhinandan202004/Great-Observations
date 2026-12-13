from datetime import UTC, datetime, timedelta

import pytest

from infrawatch_api.silences import window_problem

NOW = datetime(2026, 12, 12, 9, 0, tzinfo=UTC)
HOUR = timedelta(hours=1)


@pytest.mark.parametrize(
    ("starts", "ends", "problem"),
    [
        (NOW, NOW + HOUR, None),
        (NOW + HOUR, NOW + 2 * HOUR, None),  # an upcoming maintenance window
        (NOW, NOW + timedelta(days=7), None),
        (NOW, NOW, "end after it starts"),
        (NOW - 2 * HOUR, NOW - HOUR, "end in the future"),
        (NOW, NOW + timedelta(days=7, seconds=1), "at most 7 days"),
    ],
)
def test_a_silence_window_is_checked(starts: datetime, ends: datetime, problem: str | None) -> None:
    found = window_problem(starts, ends, NOW)
    assert found is None if problem is None else problem in (found or "")
