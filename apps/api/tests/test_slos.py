from types import SimpleNamespace

import pytest

from infrawatch_api.audit import change
from infrawatch_api.slos import objective, state


def slo(**fields: object) -> SimpleNamespace:
    base = {"kind": "availability", "operation": None, "latency_ms": None, "check": None}
    return SimpleNamespace(**(base | {"target": 99.5, "window_days": 28} | fields))


def test_the_objective_says_the_promise_in_words() -> None:
    assert objective(slo()) == "99.5% of all requests succeed, over 28 days"
    assert (
        objective(slo(kind="latency", operation="POST /checkout", latency_ms=500, target=95.0))
        == "95% of POST /checkout requests are answered within 500 ms, over 28 days"
    )
    assert (
        objective(slo(kind="uptime", check="demo-app health", target=99.9, window_days=7))
        == "99.9% of probes of demo-app health succeed, over 7 days"
    )


@pytest.mark.parametrize(
    ("events", "left", "ratio", "expected"),
    [
        (0, 1.0, 0.0, "No events yet"),
        (500, -0.2, 0.0, "Budget spent"),
        (500, 0.0, 0.0, "Budget spent"),
        (500, 0.6, 1.4, "Burning fast"),
        (500, 0.6, 0.4, "Healthy"),
    ],
)
def test_the_state_reads_spent_before_burning(
    events: int, left: float, ratio: float, expected: str
) -> None:
    assert state(events, left, ratio) == expected


def test_an_audit_change_names_only_what_changed() -> None:
    before = {"name": "Up", "target": 99.5, "window_days": 28}
    after = {"name": "Up", "target": 99.9, "window_days": 28}
    assert change(before, after) == {"from": '{"target": 99.5}', "to": '{"target": 99.9}'}
    assert change(None, after) == {"to": '{"name": "Up", "target": 99.9, "window_days": 28}'}
    assert set(change(before, None)) == {"from"}
