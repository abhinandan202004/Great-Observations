"""Statistical anomaly detection with no manual threshold (context.md section 8.5), pure functions.

Each point is scored against the window before it with a robust z-score: its distance from the
window's median in units of the median absolute deviation, so the faults being looked for barely
move the baseline. An anomaly is the unbroken run of anomalous points ending at the newest one,
and it fires once that run is ``MIN_RUN`` points long.
"""

import math
from bisect import bisect_left
from collections.abc import Sequence
from datetime import datetime, timedelta
from enum import StrEnum
from statistics import fmean, median

Z_LIMIT = 3.5  # Iglewicz and Hoaglin's cut-off for the modified z-score
# Consecutive anomalous points (30 s at the 5 s report interval), so load spikes never fire.
MIN_RUN = 6
MIN_BASELINE = 20  # with less history than this before a point, it is not judged at all
BASELINE = timedelta(minutes=30)
# The spread is at least this share of the median, so wobbles on a very steady metric (a request
# rate of 4.7 to 5.0 per second) are not counted as anomalies just because they are rare.
MIN_RELATIVE_SPREAD = 0.1


class Direction(StrEnum):
    ABOVE = "above"
    BELOW = "below"
    EITHER = "either"


def centre_and_spread(values: Sequence[float]) -> tuple[float, float]:
    """The median, and the spread that stands in for a standard deviation around it."""
    centre = median(values)
    deviations = [abs(v - centre) for v in values]
    # MAD / 0.6745 estimates the standard deviation. A mostly flat baseline (an error rate that is
    # nearly always 0) has a MAD of 0, so fall back to the mean absolute deviation, scaled alike.
    spread = median(deviations) / 0.6745 or fmean(deviations) * 1.2533
    return centre, max(spread, MIN_RELATIVE_SPREAD * abs(centre))


def robust_z(value: float, baseline: Sequence[float]) -> float:
    centre, spread = centre_and_spread(baseline)
    if spread == 0:  # a perfectly flat baseline: any change at all is off the scale
        return 0.0 if value == centre else math.copysign(math.inf, value - centre)
    return (value - centre) / spread


def is_anomalous(direction: Direction, z: float) -> bool:
    if direction is Direction.ABOVE:
        return z > Z_LIMIT
    if direction is Direction.BELOW:
        return z < -Z_LIMIT
    return abs(z) > Z_LIMIT


def anomalous_since(
    direction: Direction, samples: Sequence[tuple[datetime, float]], now: datetime, stale: timedelta
) -> datetime | None:
    """When the current anomaly began, if it has run ``MIN_RUN`` points; otherwise None.

    ``samples`` are in time order. Each point is judged against the samples in the ``BASELINE``
    before it, so the run can only reach back as far as there is history to judge it by. A newest
    sample older than ``stale`` means the data stopped, and silence never fires.
    """
    if not samples or now - samples[-1][0] > stale:
        return None
    times = [t for t, _ in samples]
    start, run = None, 0
    for i in range(len(samples) - 1, -1, -1):
        time, value = samples[i]
        baseline = [v for _, v in samples[bisect_left(times, time - BASELINE, hi=i) : i]]
        if len(baseline) < MIN_BASELINE or not is_anomalous(direction, robust_z(value, baseline)):
            break
        start, run = time, run + 1
    return start if run >= MIN_RUN else None
