"""A server's health from its newest readings: ok, warning, critical, or down when silent."""

from collections.abc import Mapping
from dataclasses import dataclass
from datetime import datetime, timedelta
from enum import StrEnum


class Health(StrEnum):
    OK = "ok"
    WARNING = "warning"
    CRITICAL = "critical"
    DOWN = "down"


@dataclass(frozen=True)
class Limit:
    warning: float
    critical: float


@dataclass(frozen=True)
class Thresholds:
    cpu_percent: Limit
    memory_percent: Limit
    disk_percent: Limit  # the fullest of the host's filesystems
    load_per_core: Limit  # one-minute load average over the CPU count
    down_after: timedelta


DEFAULT = Thresholds(
    cpu_percent=Limit(80, 95),
    memory_percent=Limit(85, 95),
    disk_percent=Limit(85, 95),
    load_per_core=Limit(1.5, 3.0),
    down_after=timedelta(seconds=60),
)

LABELS = {
    "cpu_percent": ("CPU", "%"),
    "memory_percent": ("Memory", "%"),
    "disk_percent": ("Disk", "%"),
    "load_per_core": ("Load per core", ""),
}


def assess(
    latest: Mapping[str, float],
    cores: int | None,
    last_seen: datetime,
    now: datetime,
    limits: Thresholds = DEFAULT,
) -> tuple[Health, list[str]]:
    """The host's health and the reasons for it, worst first.

    ``latest`` holds the newest cpu_percent, memory_percent, disk_percent and load1 readings;
    any that are missing are not judged. A host silent for longer than ``down_after`` is down.
    """
    silent = now - last_seen
    if silent > limits.down_after:
        return Health.DOWN, [f"No data for {int(silent.total_seconds())} s"]
    readings = {
        k: latest[k] for k in ("cpu_percent", "memory_percent", "disk_percent") if k in latest
    }
    if "load1" in latest and cores:
        readings["load_per_core"] = latest["load1"] / cores
    found: list[tuple[Health, str]] = []
    for key, value in readings.items():
        limit: Limit = getattr(limits, key)
        label, unit = LABELS[key]
        if value >= limit.critical:
            found.append(
                (
                    Health.CRITICAL,
                    f"{label} {value:.1f}{unit}, critical from {limit.critical:g}{unit}",
                )
            )
        elif value >= limit.warning:
            found.append(
                (Health.WARNING, f"{label} {value:.1f}{unit}, warning from {limit.warning:g}{unit}")
            )
    found.sort(key=lambda f: f[0] != Health.CRITICAL)
    return (found[0][0] if found else Health.OK), [reason for _, reason in found]
