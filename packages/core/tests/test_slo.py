from datetime import UTC, datetime, timedelta

import pytest

from infrawatch_core.slo import attainment, budget_left, burn, burn_ratios

T0 = datetime(2026, 12, 12, 12, 0, tzinfo=UTC)
MIN = timedelta(minutes=1)


def test_attainment_and_budget() -> None:
    assert attainment(0, 0) == 1.0  # no events, nothing failed
    assert attainment(995, 1000) == 0.995
    assert budget_left(0.995, 99.5) == pytest.approx(0.0)  # exactly spent
    assert budget_left(0.999, 99.5) == pytest.approx(0.8)
    assert budget_left(0.99, 99.5) == pytest.approx(-1.0)  # overspent twice over
    assert budget_left(1.0, 99.9) == pytest.approx(1.0)


def test_burn_is_the_bad_share_over_the_allowed_share() -> None:
    assert burn(0, 0, 99.9) == 0  # no traffic burns nothing
    assert burn(999, 1000, 99.9) == pytest.approx(1.0)
    assert burn(900, 1000, 99.9) == pytest.approx(100.0)


def steady(bad_per_minute: int, minutes: int, end: datetime) -> list[tuple[datetime, int, int]]:
    """``minutes`` of 1000 events a minute, ``bad_per_minute`` of them bad, ending at ``end``."""
    return [(end - i * MIN, 1000 - bad_per_minute, 1000) for i in range(minutes)]


def test_a_healthy_service_stays_well_under_firing() -> None:
    ratios = burn_ratios(steady(0, 400, T0), 99.9, T0 - 5 * MIN, T0)
    assert [t for t, _ in ratios] == [T0 - i * MIN for i in range(5, -1, -1)]
    assert all(r == 0 for _, r in ratios)


def test_a_fast_burn_fires_and_stops_soon_after_it_does() -> None:
    # 99.9% allows 1 bad in 1000; 50 bad a minute burns at 50x. After 20 such minutes the hour
    # has burned 50 * 20 / 60 = 16.7x, over the fast pair's 14.4.
    history = steady(0, 400, T0 - 20 * MIN) + steady(50, 20, T0)
    ratios = dict(burn_ratios(history, 99.9, T0 - 25 * MIN, T0))
    assert ratios[T0 - 25 * MIN] == 0
    assert ratios[T0] == pytest.approx(50 * 20 / 60 / 14.4, rel=1e-3)
    # Five clean minutes empty the fast pair's short window, so the alert stops though the hour
    # still burns; the slow pair remembers the burn but stays under its rate.
    healed = history + [(T0 + i * MIN, 1000, 1000) for i in range(1, 6)]
    assert dict(burn_ratios(healed, 99.9, T0, T0 + 5 * MIN))[T0 + 5 * MIN] < 1


def test_either_window_pair_fires_on_its_own() -> None:
    def clean(until: datetime) -> list[tuple[datetime, int, int]]:  # 1000 good events a minute
        return steady(0, 400, until)

    # Fast: 20x for an hour is over 14.4x on both 1h and 5m, but only 3.3x over 6 hours.
    fast = burn_ratios(clean(T0 - 60 * MIN) + steady(20, 60, T0), 99.9, T0, T0)
    assert fast[0][1] == pytest.approx(20 / 14.4, rel=1e-3)
    # Slow: 8x for six hours is under 14.4 but over 6 on both 6h and 30m.
    slow = burn_ratios(clean(T0 - 360 * MIN) + steady(8, 360, T0), 99.9, T0, T0)
    assert slow[0][1] == pytest.approx(8 / 6, rel=1e-3)
    # A short spike alone: 5 minutes at 100x is only 8.3x over the hour and 1.4x over 6 hours.
    spike = burn_ratios(clean(T0 - 5 * MIN) + steady(100, 5, T0), 99.9, T0, T0)
    assert spike[0][1] < 1
