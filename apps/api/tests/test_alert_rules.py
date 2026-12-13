from typing import Any

import pytest

from infrawatch_api.drafts import LOG_LINES, AlertRuleIn, normalise, rule_problem
from infrawatch_core.anomaly import Direction


def rule(**fields: Any) -> AlertRuleIn:
    base: dict[str, Any] = {
        "name": "r",
        "service": "checkout",
        "metric": "cpu_percent",
        "duration_seconds": 300,
        "severity": "P2",
    }
    return normalise(AlertRuleIn.model_validate({**base, **fields}))


def test_each_kind_takes_only_what_it_uses() -> None:
    assert rule_problem(rule(kind="threshold", threshold=90)) is None
    assert rule_problem(rule(kind="anomaly", comparator="either")) is None
    assert rule_problem(rule(kind="absence")) is None
    assert rule_problem(rule(kind="log", threshold=0, log_levels=["error"])) is None

    absent = rule(kind="absence", comparator="above", log_levels=["error"], log_query="x")
    assert (absent.comparator, absent.log_levels, absent.log_query) == (Direction.EITHER, [], None)
    log = rule(kind="log", threshold=5, comparator="below", log_query="  timeout  ")
    assert (log.metric, log.comparator, log.log_query) == (LOG_LINES, Direction.ABOVE, "timeout")


@pytest.mark.parametrize(
    ("fields", "problem"),
    [
        ({"kind": "threshold"}, "needs a threshold"),
        ({"kind": "threshold", "threshold": 1, "comparator": "either"}, "not either"),
        ({"kind": "anomaly", "threshold": 1}, "takes no threshold"),
        ({"kind": "absence", "duration_seconds": 0}, "how long"),
        ({"kind": "log", "log_levels": ["error"]}, "number of lines"),
        ({"kind": "log", "threshold": -1, "log_levels": ["error"]}, "number of lines"),
        ({"kind": "log", "threshold": 3, "log_query": "   "}, "level or text"),
        ({"kind": "log", "threshold": 3, "log_query": "x", "duration_seconds": 30}, "one minute"),
    ],
)
def test_a_rule_that_cannot_run_is_refused_in_words(fields: dict[str, Any], problem: str) -> None:
    assert problem in (rule_problem(rule(**fields)) or "")
