from datetime import UTC, datetime, timedelta

from infrawatch_core.health import DEFAULT, Health, assess

NOW = datetime(2026, 12, 1, 12, 0, tzinfo=UTC)
CALM = {"cpu_percent": 20.0, "memory_percent": 40.0, "disk_percent": 50.0, "load1": 0.5}


def test_a_calm_host_is_ok_with_no_reasons() -> None:
    assert assess(CALM, 4, NOW, NOW) == (Health.OK, [])


def test_a_silent_host_is_down_whatever_its_last_readings() -> None:
    status, reasons = assess(CALM, 4, NOW - timedelta(seconds=61), NOW)

    assert status is Health.DOWN
    assert reasons == ["No data for 61 s"]
    assert assess(CALM, 4, NOW - DEFAULT.down_after, NOW)[0] is Health.OK


def test_the_worst_reading_sets_the_status_and_is_listed_first() -> None:
    status, reasons = assess({**CALM, "memory_percent": 88.0, "disk_percent": 97.5}, 4, NOW, NOW)

    assert status is Health.CRITICAL
    assert reasons == ["Disk 97.5%, critical from 95%", "Memory 88.0%, warning from 85%"]


def test_load_is_judged_per_core_and_only_when_the_cores_are_known() -> None:
    busy = {**CALM, "load1": 8.0}

    assert assess(busy, 4, NOW, NOW)[0] is Health.WARNING  # 2.0 per core
    assert assess(busy, 2, NOW, NOW)[0] is Health.CRITICAL  # 4.0 per core
    assert assess(busy, None, NOW, NOW)[0] is Health.OK


def test_missing_readings_are_not_judged() -> None:
    assert assess({}, None, NOW, NOW) == (Health.OK, [])
