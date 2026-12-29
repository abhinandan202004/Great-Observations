from itertools import pairwise, product

import pytest

from infrawatch_core.lifecycle import ACTIVE, Move, Severity, Status, classify
from infrawatch_core.servicenow import ENDED, PRIORITY, State, moves, state_for


@pytest.mark.parametrize(("current", "state"), list(product(Status, State)))
def test_every_remote_change_only_makes_moves_the_lifecycle_allows(
    current: Status, state: State
) -> None:
    for here, there in pairwise([current, *moves(current, state)]):
        assert classify(here, there) in (Move.FORWARD, Move.REOPEN)


@pytest.mark.parametrize("current", list(Status))
def test_servicenow_never_closes_an_incident(current: Status) -> None:
    for state in State:
        assert Status.CLOSED not in moves(current, state)
    for state in ENDED | {State.NEW, State.ON_HOLD}:
        assert moves(current, state) == []


@pytest.mark.parametrize("status", list(Status))
def test_our_own_state_echoed_back_changes_nothing(status: Status) -> None:
    assert moves(status, state_for(status)) == []


def test_work_started_there_acknowledges_or_reopens_here() -> None:
    assert moves(Status.RAISED, State.IN_PROGRESS) == [Status.ACKNOWLEDGED]
    assert moves(Status.RESOLVED, State.IN_PROGRESS) == [Status.INVESTIGATING]
    assert moves(Status.CLOSED, State.IN_PROGRESS) == []


def test_resolved_there_steps_through_the_rest_of_the_lifecycle() -> None:
    assert moves(Status.RAISED, State.RESOLVED) == [*ACTIVE[1:], Status.RESOLVED]
    assert moves(Status.MONITORING, State.RESOLVED) == [Status.RESOLVED]


def test_an_unknown_state_is_ignored() -> None:
    assert moves(Status.RAISED, "42") == []


def test_every_severity_has_its_own_priority() -> None:
    assert len({PRIORITY[s] for s in Severity}) == len(Severity)
