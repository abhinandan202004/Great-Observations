import json
import random
import sys
from datetime import UTC, datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))  # the scripts are run as scripts, not a package

import benchmark
import corpus

from infrawatch_core.runbook import RootCause
from infrawatch_worker.evidence import unusual

NOW = datetime(2026, 12, 18, 12, 0, tzinfo=UTC)
CASES = json.loads(benchmark.CASES.read_text(encoding="utf-8"))["cases"]


def test_every_held_out_metric_reads_as_the_case_intends() -> None:
    # The worker's own check decides: a metric with a peak is unusual, every other is not.
    for case in CASES:
        for metric in case.get("metrics", []):
            points = benchmark.series(metric, NOW, random.Random(case["id"]))  # noqa: S311
            judged = unusual(points, NOW)
            assert (judged is not None) == ("peak" in metric), (case["id"], metric["name"])


def test_the_held_out_set_is_well_formed() -> None:
    assert len(CASES) == 40
    assert len({c["id"] for c in CASES}) == len(CASES)
    assert {c["truth"] for c in CASES} == {c.value for c in RootCause}
    for case in CASES:
        assert case.get("metrics") or case.get("logs"), case["id"]


def test_the_corpus_covers_every_category_and_is_the_same_each_time() -> None:
    rows = corpus.rows()
    assert rows == corpus.rows()
    assert len({r["ref"] for r in rows}) == len(rows)
    per = {c.value: sum(r["root_cause_category"] == c for r in rows) for c in RootCause}
    assert set(per.values()) == {5}
    titles = {r["title"] for r in rows}
    assert not titles & {c["title"] for c in CASES}  # nothing held out is in the history


def test_a_case_scores_top_one_and_top_three() -> None:
    case = {"truth": "data"}
    assert benchmark.Result(case, ranked=["data", "security"]).top1
    hit = benchmark.Result(case, ranked=["security", "configuration", "data"])
    assert hit.top3 and not hit.top1
    assert not benchmark.Result(case, ranked=[]).top3
