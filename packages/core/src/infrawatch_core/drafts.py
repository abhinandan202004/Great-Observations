"""AI drafts (G6.6) and AI threshold proposals (G2.5): what they are written from, and the
offline rule-based versions that run without a model.

A draft is only ever a suggestion: the runbook draft fills the form for its writer to edit and
submit, and the stakeholder update is sent only when Comms or an Incident Commander presses Send.
A threshold proposal waits for an Admin's approval like any other (``infrawatch_core.recommend``).
"""

from collections.abc import Sequence
from dataclasses import dataclass
from datetime import datetime
from typing import Protocol

from infrawatch_core.alerting import Comparator
from infrawatch_core.rca import Cause
from infrawatch_core.recommend import Proposal, Statistical
from infrawatch_core.runbook import RootCause

STATUS_WORDS = {
    "raised": "We are aware of the problem and are looking into it.",
    "acknowledged": "Our engineers have picked it up and are looking into it.",
    "investigating": "Our engineers are investigating the cause.",
    "mitigating": "We have found a way to reduce the impact and are applying it.",
    "monitoring": "A fix is in place and we are watching to make sure it holds.",
    "resolved": "The problem is fixed.",
    "closed": "The problem is fixed and the incident is closed.",
}


@dataclass(frozen=True)
class Facts:
    """One incident, as a draft is written from it."""

    number: int
    title: str
    service: str
    severity: str
    status: str
    impact: str
    description: str
    raised_at: datetime
    timeline: str  # the status history, one line per change, as the runbook form suggests it
    notes: tuple[str, ...] = ()  # text of the note and link attachments
    attached: tuple[str, ...] = ()  # titles of everything attached
    causes: tuple[Cause, ...] = ()  # the root-cause analysis, best first; empty in shadow mode


@dataclass(frozen=True)
class RunbookDraft:
    timeline: str
    root_cause_category: RootCause | None
    root_cause: str
    contributing_factors: str
    remediation: str
    workaround: str


@dataclass(frozen=True)
class UpdateDraft:
    subject: str
    body: str


@dataclass(frozen=True)
class RuleFacts:
    """One threshold rule, as a proposal is written from it."""

    name: str
    service: str
    metric: str
    comparator: Comparator
    threshold: float  # now
    history: Sequence[float]  # the metric over the last 24 hours
    firings: int = 0  # times the rule fired in the last 7 days


class Drafter(Protocol):
    """Writes drafts and threshold proposals; the worker stores what it returns."""

    @property
    def name(self) -> str: ...

    @property
    def model(self) -> str | None: ...

    async def draft_runbook(self, facts: Facts) -> RunbookDraft: ...

    async def draft_update(self, facts: Facts) -> UpdateDraft: ...

    async def propose_threshold(self, rule: RuleFacts) -> Proposal | None: ...


def runbook_by_rules(facts: Facts) -> RunbookDraft:
    """The timeline and the analysis as they stand; what only people know is left for them."""
    top = facts.causes[0] if facts.causes else None
    return RunbookDraft(
        timeline=facts.timeline,
        root_cause_category=top.category if top else None,
        root_cause=top.reason if top else "",
        contributing_factors="\n".join(c.reason for c in facts.causes[1:]),
        remediation="\n".join(facts.notes),
        workaround="",
    )


def update_by_rules(facts: Facts) -> UpdateDraft:
    """A plain-language update from status and impact alone: no logs, no names, no guesses."""
    words = STATUS_WORDS.get(facts.status, f"The incident is {facts.status}.")
    return UpdateDraft(
        subject=f"{facts.severity} incident on {facts.service}: {facts.title}"[:150],
        body=(
            f"What is affected: {facts.impact}\n\n"
            f"Where we are: {words}\n\n"
            f"Started: {facts.raised_at:%Y-%m-%d %H:%M} UTC.\n"
            "We will send another update when the status changes."
        ),
    )


class RuleDrafter:
    """Offline and deterministic: templates for drafts, the statistical recommender for rules."""

    name = "rules"
    model = None

    async def draft_runbook(self, facts: Facts) -> RunbookDraft:
        return runbook_by_rules(facts)

    async def draft_update(self, facts: Facts) -> UpdateDraft:
        return update_by_rules(facts)

    async def propose_threshold(self, rule: RuleFacts) -> Proposal | None:
        return Statistical().propose(rule.comparator, rule.history)
