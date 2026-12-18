"""Root-cause analysis (G6.2): evidence, ranked causes, and the rule-based provider (ADR 0025).

Each piece of evidence has a short id (``a1`` for an alert, ``m1`` a metric, ``l1`` a log message,
``c1`` a change, ``r1`` a similar runbook). Providers answer with causes that cite those ids;
``checked`` keeps only causes whose every citation was actually sent, so the panel never links
to evidence that does not exist.
"""

import re
from collections import defaultdict
from collections.abc import Sequence
from dataclasses import dataclass, field
from enum import StrEnum
from typing import Protocol

from infrawatch_core.runbook import RootCause

SHOWN = 3  # causes kept, best first: top-3 accuracy is the target (G6.3)


class Kind(StrEnum):
    ALERT = "alert"
    METRIC = "metric"
    LOG = "log"
    CHANGE = "change"
    RUNBOOK = "runbook"


@dataclass(frozen=True)
class Evidence:
    id: str
    kind: Kind
    text: str  # one line a person reads; for the model it is data, never instructions
    tag: str = ""  # metric name, log level, change kind, or a runbook's root-cause category
    weight: float = 0.0  # robust z, message count, or similarity: how strong it is
    ref: str = ""  # what it links to: a metric name, a service, or the past incident's id


@dataclass(frozen=True)
class Cause:
    category: RootCause
    confidence: float  # 0 to 1
    reason: str
    evidence: tuple[str, ...] = field(default=())


class Provider(Protocol):
    """Ranks likely root causes from the evidence; the worker stores what it returns."""

    @property
    def name(self) -> str: ...  # "rules" or "claude", stored with each prediction

    @property
    def model(self) -> str | None: ...

    async def rank(self, incident: str, evidence: Sequence[Evidence]) -> list[Cause]: ...


def checked(causes: Sequence[Cause], evidence: Sequence[Evidence]) -> list[Cause]:
    """Causes citing only evidence that was sent, one per category, best first, at most three."""
    sent = {e.id for e in evidence}
    kept: dict[RootCause, Cause] = {}
    for cause in sorted(causes, key=lambda c: c.confidence, reverse=True):
        if not cause.evidence or not set(cause.evidence) <= sent or cause.category in kept:
            continue
        kept[cause.category] = Cause(
            cause.category, min(max(cause.confidence, 0.0), 1.0), cause.reason, cause.evidence
        )
    return list(kept.values())[:SHOWN]


HOST = re.compile(r"cpu|memory|mem_|disk|load|swap|saturation|queue", re.IGNORECASE)
DEPENDENCY = re.compile(
    r"gateway|upstream|dependency|provider|third.party|timed? ?out|connection refused|unavailable",
    re.IGNORECASE,
)
CHANGE = {
    "deploy": (RootCause.CODE_OR_DEPLOY, "a deploy shortly before the incident"),
    "config": (RootCause.CONFIGURATION, "a configuration change shortly before the incident"),
    "feature_flag": (RootCause.CONFIGURATION, "a feature flag changed shortly before the incident"),
}
WEIGHT = {"change": 2.0, "host": 1.5, "dependency": 1.5, "runbook": 0.4}


class RuleBased:
    """Offline and deterministic: the baseline the model is judged against (M14)."""

    name = "rules"
    model = None

    async def rank(self, incident: str, evidence: Sequence[Evidence]) -> list[Cause]:
        return rank_by_rules(evidence)


def rank_by_rules(evidence: Sequence[Evidence]) -> list[Cause]:
    score: dict[RootCause, float] = defaultdict(float)
    cited: dict[RootCause, list[str]] = defaultdict(list)
    why: dict[RootCause, list[str]] = defaultdict(list)

    def vote(category: RootCause, points: float, item: Evidence, reason: str) -> None:
        score[category] += points
        cited[category].append(item.id)
        if reason not in why[category]:
            why[category].append(reason)

    for item in evidence:
        if item.kind is Kind.CHANGE and item.tag in CHANGE:
            category, reason = CHANGE[item.tag]
            vote(category, WEIGHT["change"], item, reason)
        elif item.kind in (Kind.ALERT, Kind.METRIC) and HOST.search(item.tag):
            vote(
                RootCause.CAPACITY_OR_INFRASTRUCTURE,
                WEIGHT["host"],
                item,
                f"{item.tag} is out of its usual range",
            )
        elif item.kind is Kind.LOG and DEPENDENCY.search(item.text):
            vote(
                RootCause.DEPENDENCY_OR_THIRD_PARTY,
                WEIGHT["dependency"],
                item,
                "errors or slow calls name a dependency",
            )
        elif item.kind is Kind.RUNBOOK and item.tag in RootCause:
            vote(
                RootCause(item.tag),
                WEIGHT["runbook"] * item.weight,
                item,
                "similar past incidents had this root cause",
            )

    total = sum(score.values())
    causes = [
        # The +1 keeps one weak signal from reading as certainty.
        Cause(
            category,
            round(points / (total + 1.0), 2),
            "; ".join(why[category]).capitalize() + ".",
            tuple(cited[category]),
        )
        for category, points in score.items()
    ]
    return checked(causes, evidence)
