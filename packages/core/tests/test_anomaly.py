import math
from datetime import UTC, datetime, timedelta

from infrawatch_core.anomaly import (
    MIN_RUN,
    Direction,
    anomalous_since,
    centre_and_spread,
    is_anomalous,
    robust_z,
)

T0 = datetime(2026, 11, 27, 9, 0, tzinfo=UTC)
STALE = timedelta(seconds=30)
# A noisy but steady latency around 50 ms: 40 points, 5 s apart.
NORMAL = [50 + (i % 5) - 2 for i in range(40)]


def series(*values: float, step: int = 5) -> list[tuple[datetime, float]]:
    return [(T0 + timedelta(seconds=i * step), v) for i, v in enumerate(values)]


def end(samples: list[tuple[datetime, float]]) -> datetime:
    return samples[-1][0]


def test_a_sustained_jump_fires_from_its_first_point_with_no_threshold_set() -> None:
    samples = series(*NORMAL, *[800, 820, 790] * 2)
    assert anomalous_since(Direction.ABOVE, samples, end(samples), STALE) == samples[40][0]


def test_a_run_shorter_than_the_minimum_does_not_fire() -> None:
    samples = series(*NORMAL, *[800] * (MIN_RUN - 1))
    assert anomalous_since(Direction.ABOVE, samples, end(samples), STALE) is None


def test_one_normal_point_ends_the_run() -> None:
    samples = series(*NORMAL, *[800] * MIN_RUN, 50)
    assert anomalous_since(Direction.EITHER, samples, end(samples), STALE) is None


def test_ordinary_noise_never_fires() -> None:
    samples = series(*NORMAL, *NORMAL)
    assert anomalous_since(Direction.EITHER, samples, end(samples), STALE) is None


def test_direction_decides_which_side_counts() -> None:
    drop = series(*NORMAL, *[1] * MIN_RUN)
    assert anomalous_since(Direction.ABOVE, drop, end(drop), STALE) is None
    assert anomalous_since(Direction.BELOW, drop, end(drop), STALE) == drop[40][0]
    assert anomalous_since(Direction.EITHER, drop, end(drop), STALE) == drop[40][0]


def test_too_little_history_is_not_judged() -> None:
    samples = series(*NORMAL[:10], *[800] * MIN_RUN)
    assert anomalous_since(Direction.ABOVE, samples, end(samples), STALE) is None


def test_stale_or_missing_data_does_not_fire() -> None:
    samples = series(*NORMAL, *[800] * MIN_RUN)
    assert anomalous_since(Direction.ABOVE, samples, end(samples) + STALE * 2, STALE) is None
    assert anomalous_since(Direction.ABOVE, [], T0, STALE) is None


def test_points_older_than_the_baseline_window_are_not_used() -> None:
    # A high level 40 minutes back must not make today's normal level look like a drop.
    later = [(t + timedelta(minutes=40), v) for t, v in series(*NORMAL)]
    samples = [*series(*[500] * 40), *later]
    assert anomalous_since(Direction.EITHER, samples, end(samples), STALE) is None


def test_wobbles_on_a_very_steady_metric_are_not_anomalies() -> None:
    rate = series(*[4.8 + (i % 3) / 10 for i in range(40)], *[4.4] * MIN_RUN)  # MAD 0.1
    assert anomalous_since(Direction.EITHER, rate, end(rate), STALE) is None
    stopped = series(*[4.8 + (i % 3) / 10 for i in range(40)], *[1.0] * MIN_RUN)
    assert anomalous_since(Direction.EITHER, stopped, end(stopped), STALE) == stopped[40][0]


def test_a_mostly_flat_baseline_falls_back_to_the_mean_deviation() -> None:
    baseline = [0.0] * 30 + [1.0]
    centre, spread = centre_and_spread(baseline)
    assert centre == 0 and spread > 0
    assert is_anomalous(Direction.ABOVE, robust_z(20, baseline))


def test_a_perfectly_flat_baseline_flags_any_change() -> None:
    assert robust_z(0, [0.0] * 30) == 0
    assert robust_z(1, [0.0] * 30) == math.inf
    assert robust_z(-1, [0.0] * 30) == -math.inf
