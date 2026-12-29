"""How an InfraWatch incident maps to a ServiceNow one, and back (ADR 0028), as pure functions.

InfraWatch's lifecycle wins: a ServiceNow change may acknowledge, resolve or reopen an incident
here, but never close it, because closing needs an approved runbook.
"""

from enum import StrEnum

from infrawatch_core.lifecycle import ACTIVE, Severity, Status


class State(StrEnum):
    """The ``state`` values of ServiceNow's incident table, as its Table API writes them."""

    NEW = "1"
    IN_PROGRESS = "2"
    ON_HOLD = "3"
    RESOLVED = "6"
    CLOSED = "7"
    CANCELLED = "8"


ENDED = frozenset({State.CLOSED, State.CANCELLED})

# Impact and urgency; ServiceNow works out the priority from them, P1 to P4 with its own matrix.
PRIORITY = {
    Severity.P1: ("1", "1"),
    Severity.P2: ("1", "2"),
    Severity.P3: ("2", "2"),
    Severity.P4: ("2", "3"),
}


def state_for(status: Status) -> State:
    if status is Status.RAISED:
        return State.NEW
    if status is Status.RESOLVED:
        return State.RESOLVED
    if status is Status.CLOSED:
        return State.CLOSED
    return State.IN_PROGRESS


def moves(current: Status, state: str) -> list[Status]:
    """The statuses to step through here after ServiceNow changed to ``state``; often none."""
    if state == State.IN_PROGRESS:
        if current is Status.RAISED:
            return [Status.ACKNOWLEDGED]
        if current is Status.RESOLVED:
            return [Status.INVESTIGATING]
    if state == State.RESOLVED and current in ACTIVE:
        return [*ACTIVE[ACTIVE.index(current) + 1 :], Status.RESOLVED]
    return []
