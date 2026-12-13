"""Service level objectives: attainment, error budget and burn rate.

An SLO counts good events over total events. Its target (a percentage) leaves an error budget of
``100 - target`` percent of events allowed to be bad over the window. The burn rate is how fast
that budget is being spent: 1 spends exactly the budget over the window, 14.4 spends 2% of a
30-day budget in an hour.

The alert follows the Google SRE workbook's multi-window, multi-burn-rate method: it fires on a
fast burn (14.4x over both the last hour and the last 5 minutes) or a slow one (6x over both the
last 6 hours and the last 30 minutes). The short window lets the alert stop soon after the burn
does.
"""

from collections.abc import Sequence
from datetime import datetime, timedelta

MINUTE = timedelta(minutes=1)
# (long window, short window, burn rate) pairs; either pair burning fires the alert.
WINDOWS = ((60, 5, 14.4), (360, 30, 6.0))
LONGEST = max(long for long, _, _ in WINDOWS)  # minutes of history a burn ratio needs


def attainment(good: int, total: int) -> float:
    """The share of events that were good; 1 when there were none to fail."""
    return good / total if total else 1.0


def budget_left(achieved: float, target: float) -> float:
    """The share of the error budget not yet spent; below 0 once overspent."""
    return 1 - (1 - achieved) / (1 - target / 100)


def burn(good: int, total: int, target: float) -> float:
    """The bad share of events over the share the budget allows; 0 with no events."""
    return (1 - attainment(good, total)) / (1 - target / 100)


def burn_ratios(
    minutes: Sequence[tuple[datetime, int, int]], target: float, since: datetime, until: datetime
) -> list[tuple[datetime, float]]:
    """Per minute from ``since`` to ``until`` (minute starts), how close the burn is to firing.

    ``minutes`` are ``(minute start, good, total)`` in any order; a missing minute had no events.
    A ratio over 1 means a window pair burns faster than its rate allows, so the alert fires.
    """
    counts = {time: (good, total) for time, good, total in minutes}
    start = since - (LONGEST - 1) * MINUTE
    span = int((until - start) / MINUTE) + 1
    # Running sums of good and total events, so each window is one subtraction.
    good_sum, total_sum = [0], [0]
    for i in range(span):
        good, total = counts.get(start + i * MINUTE, (0, 0))
        good_sum.append(good_sum[-1] + good)
        total_sum.append(total_sum[-1] + total)

    def window_burn(end: int, length: int) -> float:  # the ``length`` minutes ending at ``end``
        first = max(end + 1 - length, 0)
        return burn(
            good_sum[end + 1] - good_sum[first], total_sum[end + 1] - total_sum[first], target
        )

    ratios = []
    for i in range(LONGEST - 1, span):
        ratio = max(
            min(window_burn(i, long), window_burn(i, short)) / rate for long, short, rate in WINDOWS
        )
        ratios.append((start + i * MINUTE, round(ratio, 4)))
    return ratios
