from infrawatch_core.alerting import Comparator
from infrawatch_core.recommend import Recommender, Statistical

HISTORY = [50 + (i % 5) - 2 for i in range(40)]  # median 50; spread floored at 10% of it, 5


def test_the_proposal_sits_well_clear_of_the_history_on_the_rule_side() -> None:
    recommender: Recommender = Statistical()
    above = recommender.propose(Comparator.ABOVE, HISTORY)
    below = recommender.propose(Comparator.BELOW, HISTORY)
    assert above is not None and below is not None
    assert (above.threshold, below.threshold) == (80, 20)
    assert "from 40 samples" in above.basis


def test_a_steady_metric_still_gets_a_proposal_scaled_to_its_level() -> None:
    proposal = Statistical().propose(Comparator.ABOVE, [3.0] * 40)
    assert proposal is not None and proposal.threshold == 4.8


def test_no_proposal_without_enough_history_or_any_scale() -> None:
    assert Statistical().propose(Comparator.ABOVE, HISTORY[:10]) is None
    assert Statistical().propose(Comparator.ABOVE, [0.0] * 40) is None
