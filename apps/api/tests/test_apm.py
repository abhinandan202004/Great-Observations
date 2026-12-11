from types import SimpleNamespace

import pytest

from infrawatch_api.apm import Figures, apdex, build_map, figures

MS = 1_000_000


def test_apdex_counts_tolerated_requests_as_half() -> None:
    assert apdex(80, 10, 100) == 0.85
    assert apdex(0, 0, 0) == 1.0  # nobody was disappointed


def test_a_groups_counts_become_rates_percentages_and_milliseconds() -> None:
    row = SimpleNamespace(
        name="checkout",
        requests=600,
        errors=6,
        pct=[20 * MS, 95.5 * MS, 840 * MS],
        satisfied=590,
        tolerating=8,
    )
    got = figures(row, seconds=60)
    assert (got.rate, got.error_percent) == (10.0, 1.0)
    assert (got.p50_ms, got.p95_ms, got.p99_ms) == (20.0, 95.5, 840.0)
    assert got.apdex == pytest.approx((590 + 4) / 600, abs=1e-3)


def test_the_map_has_a_node_per_service_and_database_and_an_edge_per_call() -> None:
    services = [
        Figures(name=n, requests=10, rate=1, error_percent=0, p50_ms=1, p95_ms=1, p99_ms=1, apdex=1)
        for n in ("checkout", "payments")
    ]
    built = build_map(
        services,
        [("checkout", "payments", False, 120, 6), ("payments", "postgresql", True, 120, 0)],
        seconds=60,
    )
    assert [(n.name, n.kind) for n in built.nodes] == [
        ("checkout", "service"),
        ("payments", "service"),
        ("postgresql", "database"),
    ]
    assert [(e.source, e.target, e.rate, e.error_percent) for e in built.edges] == [
        ("checkout", "payments", 2.0, 5.0),
        ("payments", "postgresql", 2.0, 0.0),
    ]
    assert built.nodes[2].rate == 2.0
