import asyncio
from dataclasses import replace
from datetime import UTC, datetime

from infrawatch_core.alerting import Comparator
from infrawatch_core.drafts import Facts, RuleDrafter, RuleFacts, runbook_by_rules, update_by_rules
from infrawatch_core.rca import Cause
from infrawatch_core.runbook import RootCause

FACTS = Facts(
    number=7,
    title="Checkout payments time out",
    service="checkout",
    severity="P2",
    status="investigating",
    impact="Some customers cannot pay",
    description="12 error lines: payment-gateway timed out",
    raised_at=datetime(2026, 12, 15, 9, 30, tzinfo=UTC),
    timeline="2026-12-15 09:30 UTC  Raised by Ana",
    notes=("Failed over to the backup provider",),
    causes=(
        Cause(RootCause.DEPENDENCY_OR_THIRD_PARTY, 0.6, "Errors name a dependency.", ("l1",)),
        Cause(RootCause.CODE_OR_DEPLOY, 0.3, "A deploy shortly before.", ("c1",)),
    ),
)


def test_the_runbook_draft_starts_from_the_timeline_analysis_and_notes() -> None:
    draft = runbook_by_rules(FACTS)

    assert draft.timeline == FACTS.timeline
    assert draft.root_cause_category is RootCause.DEPENDENCY_OR_THIRD_PARTY
    assert draft.root_cause == "Errors name a dependency."
    assert draft.contributing_factors == "A deploy shortly before."
    assert draft.remediation == "Failed over to the backup provider"
    assert draft.workaround == ""  # what only people know is left for them


def test_without_an_analysis_the_runbook_draft_leaves_the_cause_open() -> None:
    draft = runbook_by_rules(replace(FACTS, causes=()))

    assert draft.root_cause_category is None
    assert draft.root_cause == draft.contributing_factors == ""


def test_the_update_is_plain_words_from_status_and_impact_only() -> None:
    draft = update_by_rules(FACTS)

    assert draft.subject == "P2 incident on checkout: Checkout payments time out"
    assert "Some customers cannot pay" in draft.body
    assert "investigating the cause" in draft.body
    assert "2026-12-15 09:30 UTC" in draft.body
    # Nothing from logs, notes or the analysis reaches stakeholders.
    for private in ("payment-gateway", "backup provider", "dependency", "Ana"):
        assert private not in draft.body


def test_rule_based_thresholds_are_the_statistical_proposal() -> None:
    history = [10.0, 11.0, 9.0, 10.0, 12.0, 10.0, 11.0, 9.0, 10.0, 10.0] * 3
    rule = RuleFacts("Latency", "checkout", "latency_p95_ms", Comparator.ABOVE, 50.0, history)

    proposal = asyncio.run(RuleDrafter().propose_threshold(rule))

    assert proposal is not None
    assert proposal.threshold > max(history)
    assert asyncio.run(RuleDrafter().propose_threshold(replace(rule, history=[]))) is None
