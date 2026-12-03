import asyncio
import importlib
from typing import Any
from uuid import uuid4

import pytest
from pydantic import ValidationError

from infrawatch_api import access, dashboards
from infrawatch_api.dashboards import DashboardIn
from infrawatch_core.roles import Role

CPU = {"s": "demo-host", "m": "cpu_percent", "f": "host.name=$host"}


def board(**panel: Any) -> dict[str, Any]:
    return {
        "title": "Hosts",
        "panels": [{"title": "CPU", "kind": "line", "queries": [CPU]} | panel],
    }


def test_a_dashboard_holds_explorer_queries() -> None:
    parsed = DashboardIn.model_validate(board(kind="gauge", max=100))
    assert parsed.panels[0].queries[0].f == "host.name=$host"
    assert dashboards._panels(parsed) == (
        '[{"title": "CPU", "kind": "gauge", "max": 100.0, "queries": '
        '[{"s": "demo-host", "m": "cpu_percent", "f": "host.name=$host"}]}]'
    )


@pytest.mark.parametrize(
    "panel",
    [
        {"kind": "pie"},
        {"kind": "gauge"},  # a gauge needs its full scale
        {"kind": "gauge", "max": 0},
        {"queries": []},
        {"queries": [CPU] * 6},
        {"queries": [{**CPU, "a": "median"}]},
        {"queries": [{**CPU, "x": 1}]},  # unknown keys are refused, not stored
        {"title": ""},
    ],
)
def test_a_malformed_panel_is_refused(panel: dict[str, Any]) -> None:
    with pytest.raises(ValidationError):
        DashboardIn.model_validate(board(**panel))


def test_at_most_24_panels() -> None:
    many = board()
    many["panels"] = many["panels"] * 25
    with pytest.raises(ValidationError):
        DashboardIn.model_validate(many)


@pytest.mark.parametrize(
    ("roles", "owned", "allowed"),
    [
        ({Role.DEVELOPER}, True, True),
        ({Role.DEVELOPER}, False, False),
        ({Role.ADMIN}, False, True),
        ({Role.DEVELOPER}, None, False),  # a prebuilt dashboard
        ({Role.ADMIN}, None, True),
    ],
)
def test_its_owner_or_an_admin_may_change_a_dashboard(
    roles: set[Role], owned: bool | None, allowed: bool, monkeypatch: pytest.MonkeyPatch
) -> None:
    async def roles_of(_request: object, _user: object) -> frozenset[Role]:
        return frozenset(roles)

    monkeypatch.setattr(access, "load_roles", roles_of)
    user = uuid4()
    owner = None if owned is None else (user if owned else uuid4())

    assert asyncio.run(dashboards._may_edit(None, user, owner)) is allowed  # type: ignore[arg-type]


def test_the_prebuilt_dashboards_are_valid_dashboards() -> None:
    migration = importlib.import_module("infrawatch_api.migrations.versions.0020_dashboards")
    for title, panels in migration.PREBUILT.items():
        DashboardIn.model_validate({"title": title, "panels": panels})
