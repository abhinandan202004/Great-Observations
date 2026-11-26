"""Threshold proposals for static rules (context.md section 8.5). They are proposals only: a rule's
threshold changes when an Admin approves one, never here.

``Recommender`` is the seam where the Phase 2 LLM recommender (G2.5) replaces the statistical one.
"""

from collections.abc import Sequence
from dataclasses import dataclass
from typing import Protocol

from infrawatch_core.alerting import Comparator
from infrawatch_core.anomaly import MIN_BASELINE, centre_and_spread


@dataclass(frozen=True)
class Proposal:
    threshold: float
    basis: str  # why this value, in words, for the person deciding


class Recommender(Protocol):
    @property
    def name(self) -> str: ...  # stored with each proposal, so a later LLM's are told apart

    def propose(self, comparator: Comparator, history: Sequence[float]) -> Proposal | None: ...


@dataclass(frozen=True)
class Statistical:
    """The median of the metric's history, plus or minus ``spreads`` robust standard deviations."""

    # Further out than the anomaly cut-off (3.5): a static rule should sit well clear of normal.
    spreads: float = 6.0
    name: str = "statistical"

    def propose(self, comparator: Comparator, history: Sequence[float]) -> Proposal | None:
        if len(history) < MIN_BASELINE:
            return None
        centre, spread = centre_and_spread(history)
        if spread == 0:  # a history flat at 0 gives no scale to place a threshold on
            return None
        sign = 1 if comparator is Comparator.ABOVE else -1
        return Proposal(
            threshold=round(centre + sign * self.spreads * spread, 2),
            basis=(
                f"median {centre:.4g} {comparator.value} by {self.spreads:g} robust standard "
                f"deviations of {spread:.4g}, from {len(history)} samples"
            ),
        )
