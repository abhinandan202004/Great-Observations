"""When a service has gone quiet (G6.10): no telemetry, no change events or no approved runbook
for longer than each should take. Something never recorded counts as stale too."""

from collections.abc import Mapping
from datetime import datetime, timedelta
from enum import StrEnum


class Reason(StrEnum):
    TELEMETRY = "telemetry"
    CHANGE = "change"
    RUNBOOK = "runbook"


LIMITS = {
    Reason.TELEMETRY: timedelta(hours=1),
    Reason.CHANGE: timedelta(days=30),
    Reason.RUNBOOK: timedelta(days=90),
}


def stale(newest: Mapping[Reason, datetime | None], now: datetime) -> list[Reason]:
    """The reasons that apply, given when each was last recorded (None: never)."""
    return [r for r, limit in LIMITS.items() if (at := newest[r]) is None or now - at > limit]
