import asyncio

from infrawatch_core.rca import Cause, Evidence, Kind, RuleBased, checked, rank_by_rules
from infrawatch_core.runbook import RootCause as R

DEPLOY = Evidence("c1", Kind.CHANGE, "deploy 4 min before: checkout v2.4.1", tag="deploy")
FLAG = Evidence("c2", Kind.CHANGE, "flag new-pricing on", tag="feature_flag")
SLOW = Evidence(
    "l1", Kind.LOG, "warning x120: checkout slow: payment-gateway took N ms", "warning", 120
)
CPU = Evidence("m1", Kind.METRIC, "cpu_percent rose to 97", tag="cpu_percent", weight=9.1)
ERRORS = Evidence("a1", Kind.ALERT, "error_rate_percent fired", tag="error_rate_percent")
PAST = Evidence("r1", Kind.RUNBOOK, "#12 timeouts", tag="dependency_or_third_party", weight=0.9)


def categories(causes: list[Cause]) -> list[R]:
    return [c.category for c in causes]


def test_a_deploy_outranks_the_dependency_it_broke() -> None:
    causes = rank_by_rules([ERRORS, SLOW, DEPLOY])
    assert categories(causes) == [R.CODE_OR_DEPLOY, R.DEPENDENCY_OR_THIRD_PARTY]
    assert causes[0].evidence == ("c1",)
    assert causes[0].reason == "A deploy shortly before the incident."
    assert 0 < causes[1].confidence < causes[0].confidence < 1


def test_each_signal_names_its_category() -> None:
    assert categories(rank_by_rules([FLAG])) == [R.CONFIGURATION]
    assert categories(rank_by_rules([CPU])) == [R.CAPACITY_OR_INFRASTRUCTURE]
    assert categories(rank_by_rules([SLOW])) == [R.DEPENDENCY_OR_THIRD_PARTY]
    assert categories(rank_by_rules([PAST])) == [R.DEPENDENCY_OR_THIRD_PARTY]


def test_no_signal_means_no_cause() -> None:
    quiet = Evidence("l2", Kind.LOG, "error x3: card declined", "error", 3)
    assert rank_by_rules([ERRORS, quiet]) == []


def test_runbooks_vote_by_similarity_and_reasons_are_not_repeated() -> None:
    other = Evidence("r2", Kind.RUNBOOK, "#9 bad config", tag="configuration", weight=0.6)
    causes = rank_by_rules(
        [PAST, other, Evidence("r3", Kind.RUNBOOK, "#7", tag=PAST.tag, weight=0.8)]
    )
    assert categories(causes) == [R.DEPENDENCY_OR_THIRD_PARTY, R.CONFIGURATION]
    assert causes[0].evidence == ("r1", "r3")
    assert causes[0].reason == "Similar past incidents had this root cause."


def test_checked_drops_unsent_citations_duplicates_and_extras() -> None:
    sent = [DEPLOY, SLOW, CPU, FLAG]
    causes = [
        Cause(R.SECURITY, 0.9, "made up", ("x9",)),
        Cause(R.DATA, 0.8, "cites nothing", ()),
        Cause(R.CODE_OR_DEPLOY, 1.4, "deploy", ("c1",)),
        Cause(R.CODE_OR_DEPLOY, 0.5, "again", ("c1",)),
        Cause(R.DEPENDENCY_OR_THIRD_PARTY, 0.4, "gateway", ("l1",)),
        Cause(R.CAPACITY_OR_INFRASTRUCTURE, 0.3, "cpu", ("m1",)),
        Cause(R.CONFIGURATION, -0.2, "flag", ("c2",)),
    ]
    kept = checked(causes, sent)
    assert categories(kept) == [
        R.CODE_OR_DEPLOY,
        R.DEPENDENCY_OR_THIRD_PARTY,
        R.CAPACITY_OR_INFRASTRUCTURE,
    ]
    assert kept[0].confidence == 1.0
    assert checked([Cause(R.CONFIGURATION, -0.2, "flag", ("c2",))], sent)[0].confidence == 0.0


def test_the_rule_based_provider_is_offline_and_named() -> None:
    provider = RuleBased()
    assert (provider.name, provider.model) == ("rules", None)
    assert categories(asyncio.run(provider.rank("Checkout errors", [DEPLOY]))) == [R.CODE_OR_DEPLOY]
