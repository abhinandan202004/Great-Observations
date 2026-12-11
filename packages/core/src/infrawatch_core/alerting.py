"""Static threshold rules with a duration condition (context.md section 8.5), as pure functions."""

from collections.abc import Sequence
from dataclasses import dataclass
from datetime import datetime, timedelta
from enum import StrEnum


class Comparator(StrEnum):
    ABOVE = "above"
    BELOW = "below"


@dataclass(frozen=True)
class Rule:
    comparator: Comparator
    threshold: float
    duration: timedelta


def breaches(rule: Rule, value: float) -> bool:
    if rule.comparator is Comparator.ABOVE:
        return value > rule.threshold
    return value < rule.threshold


def rolling_counts(
    per_minute: Sequence[tuple[datetime, float]], window: timedelta
) -> list[tuple[datetime, float]]:
    """Each minute's total over the trailing window ending at it, for log rules.

    Fed to ``firing_since`` with a zero duration, the breach start is the first minute whose
    window went over the line count, so it holds still while the window stays over.
    """
    totals: list[tuple[datetime, float]] = []
    running, first = 0.0, 0
    for time, count in per_minute:
        running += count
        while per_minute[first][0] <= time - window:
            running -= per_minute[first][1]
            first += 1
        totals.append((time, running))
    return totals


def firing_since(
    rule: Rule, samples: Sequence[tuple[datetime, float]], now: datetime, stale: timedelta
) -> datetime | None:
    """When the current breach began, if it has lasted the rule's duration; otherwise None.

    ``samples`` are in time order. The breach is the unbroken run of breaching samples ending at
    the newest one, so a single normal sample resets it. A newest sample older than ``stale``
    means the data stopped, and silence never fires.
    """
    if not samples or now - samples[-1][0] > stale:
        return None
    start = None
    for time, value in reversed(samples):
        if not breaches(rule, value):
            break
        start = time
    if start is None or samples[-1][0] - start < rule.duration:
        return None
    return start
