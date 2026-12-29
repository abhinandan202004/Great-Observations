"""Every route is listed here with its capability, and every role is tried on every listed route."""

from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from infrawatch_api import access
from infrawatch_api.auth import current_user_id
from infrawatch_api.main import create_app
from infrawatch_core.policy import Capability, allows
from infrawatch_core.roles import Role

SINCE = "since=2026-01-01T00:00:00Z"
GATED = {
    ("GET", "/services"): Capability.VIEW_TELEMETRY,
    ("GET", "/services/{service}/metrics"): Capability.VIEW_TELEMETRY,
    ("GET", "/services/{service}/changes"): Capability.VIEW_TELEMETRY,
    ("GET", "/services/{service}/metrics/{metric}"): Capability.VIEW_TELEMETRY,
    # Changing or deleting one also needs its owner or an Admin: tests/test_dashboards.py.
    ("GET", "/dashboards"): Capability.VIEW_TELEMETRY,
    ("POST", "/dashboards"): Capability.VIEW_TELEMETRY,
    ("GET", "/dashboards/{dashboard_id}"): Capability.VIEW_TELEMETRY,
    ("PUT", "/dashboards/{dashboard_id}"): Capability.VIEW_TELEMETRY,
    ("DELETE", "/dashboards/{dashboard_id}"): Capability.VIEW_TELEMETRY,
    ("GET", "/logs"): Capability.VIEW_INCIDENT_DETAIL,
    ("GET", "/logs/histogram"): Capability.VIEW_INCIDENT_DETAIL,
    ("GET", "/logs/facets"): Capability.VIEW_INCIDENT_DETAIL,
    ("GET", "/traces"): Capability.VIEW_TELEMETRY,
    ("GET", "/traces/{trace_id}"): Capability.VIEW_TELEMETRY,
    ("GET", "/apm/services"): Capability.VIEW_TELEMETRY,
    ("GET", "/apm/services/{service}"): Capability.VIEW_TELEMETRY,
    ("GET", "/apm/map"): Capability.VIEW_TELEMETRY,
    ("GET", "/service-flags"): Capability.VIEW_TELEMETRY,
    ("GET", "/hosts"): Capability.VIEW_TELEMETRY,
    ("GET", "/hosts/{name}"): Capability.VIEW_TELEMETRY,
    ("GET", "/host-health"): Capability.VIEW_TELEMETRY,
    ("PUT", "/host-health"): Capability.MANAGE_USERS_TEAMS_RULES,
    ("GET", "/query/metrics"): Capability.VIEW_TELEMETRY,
    ("GET", "/query/labels"): Capability.VIEW_TELEMETRY,
    ("GET", "/access-requests"): Capability.MANAGE_USERS_TEAMS_RULES,
    ("POST", "/access-requests/{request_id}/approve"): Capability.MANAGE_USERS_TEAMS_RULES,
    ("POST", "/access-requests/{request_id}/reject"): Capability.MANAGE_USERS_TEAMS_RULES,
    ("POST", "/users"): Capability.MANAGE_USERS_TEAMS_RULES,
    ("POST", "/incidents"): Capability.RAISE_INCIDENT,
    ("GET", "/incidents"): Capability.VIEW_INCIDENT_STATUS,
    ("GET", "/incidents/{incident_id}"): Capability.VIEW_INCIDENT_STATUS,
    ("POST", "/incidents/{incident_id}/severity"): Capability.CHANGE_SEVERITY,
    ("GET", "/teams"): Capability.VIEW_INCIDENT_DETAIL,
    ("GET", "/sla-policies"): Capability.VIEW_INCIDENT_STATUS,
    ("PUT", "/sla-policies/{severity}"): Capability.MANAGE_USERS_TEAMS_RULES,
    ("GET", "/drafts"): Capability.RAISE_INCIDENT,
    ("POST", "/drafts/{alert_id}/raise"): Capability.RAISE_INCIDENT,
    ("POST", "/drafts/{alert_id}/dismiss"): Capability.RAISE_INCIDENT,
    ("GET", "/alert-rules"): Capability.VIEW_TELEMETRY,
    ("POST", "/alert-rules"): Capability.MANAGE_USERS_TEAMS_RULES,
    ("PUT", "/alert-rules/{rule_id}"): Capability.MANAGE_USERS_TEAMS_RULES,
    ("DELETE", "/alert-rules/{rule_id}"): Capability.MANAGE_USERS_TEAMS_RULES,
    ("GET", "/alerting-settings"): Capability.VIEW_TELEMETRY,
    ("PUT", "/alerting-settings"): Capability.MANAGE_USERS_TEAMS_RULES,
    ("GET", "/threshold-proposals"): Capability.MANAGE_USERS_TEAMS_RULES,
    ("POST", "/alert-rules/{rule_id}/proposals"): Capability.MANAGE_USERS_TEAMS_RULES,
    ("POST", "/threshold-proposals/{proposal_id}/{decision}"): Capability.MANAGE_USERS_TEAMS_RULES,
    ("GET", "/notification-channels"): Capability.MANAGE_USERS_TEAMS_RULES,
    ("POST", "/notification-channels"): Capability.MANAGE_USERS_TEAMS_RULES,
    ("PATCH", "/notification-channels/{channel_id}"): Capability.MANAGE_USERS_TEAMS_RULES,
    ("DELETE", "/notification-channels/{channel_id}"): Capability.MANAGE_USERS_TEAMS_RULES,
    ("POST", "/notification-channels/{channel_id}/test"): Capability.MANAGE_USERS_TEAMS_RULES,
    ("GET", "/servicenow"): Capability.MANAGE_USERS_TEAMS_RULES,
    ("PUT", "/servicenow"): Capability.MANAGE_USERS_TEAMS_RULES,
    ("POST", "/servicenow/{incident_id}/retry"): Capability.MANAGE_USERS_TEAMS_RULES,
    ("GET", "/slos"): Capability.VIEW_TELEMETRY,
    ("GET", "/slos/{slo_id}"): Capability.VIEW_TELEMETRY,
    ("POST", "/slos"): Capability.MANAGE_USERS_TEAMS_RULES,
    ("PUT", "/slos/{slo_id}"): Capability.MANAGE_USERS_TEAMS_RULES,
    ("DELETE", "/slos/{slo_id}"): Capability.MANAGE_USERS_TEAMS_RULES,
    ("GET", "/uptime-checks"): Capability.VIEW_TELEMETRY,
    ("POST", "/uptime-checks"): Capability.MANAGE_USERS_TEAMS_RULES,
    ("PUT", "/uptime-checks/{check_id}"): Capability.MANAGE_USERS_TEAMS_RULES,
    ("DELETE", "/uptime-checks/{check_id}"): Capability.MANAGE_USERS_TEAMS_RULES,
    ("GET", "/silences"): Capability.VIEW_TELEMETRY,
    ("POST", "/silences"): Capability.SILENCE_ALERTS,
    ("POST", "/silences/{silence_id}/expire"): Capability.SILENCE_ALERTS,
    ("GET", "/oncall"): Capability.VIEW_INCIDENT_DETAIL,
    ("GET", "/incidents/{incident_id}/attachments"): Capability.VIEW_INCIDENT_DETAIL,
    ("GET", "/attachments/{attachment_id}/file"): Capability.VIEW_INCIDENT_DETAIL,
    ("GET", "/outbox/undelivered"): Capability.MANAGE_USERS_TEAMS_RULES,
    ("GET", "/incidents/{incident_id}/runbook"): Capability.VIEW_INCIDENT_DETAIL,
    ("GET", "/runbooks/search"): Capability.VIEW_INCIDENT_DETAIL,
    ("GET", "/incidents/{incident_id}/similar"): Capability.VIEW_INCIDENT_DETAIL,
    ("GET", "/incidents/{incident_id}/rca"): Capability.VIEW_INCIDENT_DETAIL,
    ("PUT", "/incidents/{incident_id}/rca/feedback"): Capability.GIVE_AI_FEEDBACK,
    ("GET", "/ai-settings"): Capability.MANAGE_USERS_TEAMS_RULES,
    ("PUT", "/ai-settings"): Capability.MANAGE_USERS_TEAMS_RULES,
    ("GET", "/incidents/{incident_id}/drafts/{kind}"): Capability.VIEW_INCIDENT_DETAIL,
    ("GET", "/incidents/{incident_id}/stakeholder-updates"): Capability.VIEW_INCIDENT_STATUS,
    ("POST", "/alert-rules/{rule_id}/proposals/ai"): Capability.MANAGE_USERS_TEAMS_RULES,
    ("GET", "/alert-rules/{rule_id}/proposals/ai"): Capability.MANAGE_USERS_TEAMS_RULES,
}
# Routes whose answer depends on how the user relates to the incident (caller, team, lead).
# The scoped rules are unit-tested in packages/core and run live in scripts/check-incidents.sh.
SCOPED = {
    ("POST", "/incidents/{incident_id}/status"),
    ("POST", "/incidents/{incident_id}/teams"),
    ("POST", "/incidents/{incident_id}/teams/{team_id}/assignee"),
    ("POST", "/incidents/{incident_id}/teams/{team_id}/checklist"),
    ("POST", "/incidents/{incident_id}/checklist/{item_id}"),
    ("PUT", "/teams/{team_id}/oncall"),
    ("POST", "/incidents/{incident_id}/attachments/snapshot"),
    ("POST", "/incidents/{incident_id}/attachments/logs"),
    ("POST", "/incidents/{incident_id}/attachments/note"),
    ("POST", "/incidents/{incident_id}/attachments/file"),
    ("POST", "/incidents/{incident_id}/runbook"),
    ("POST", "/incidents/{incident_id}/runbook/{version}/review"),
    # A runbook draft follows the runbook's own rule; updates are for Comms or a Commander.
    ("POST", "/incidents/{incident_id}/drafts/{kind}"),
    ("POST", "/incidents/{incident_id}/stakeholder-updates"),
}
# Routes that check something other than a role: the caller's sign-in, or the ingest key.
NOT_ROLE_GATED = {
    ("GET", "/health"),
    ("POST", "/auth/login"),
    ("POST", "/auth/refresh"),
    ("POST", "/auth/logout"),
    ("GET", "/auth/me"),
    ("POST", "/access-requests"),
    ("POST", "/ingest/metrics"),
    ("POST", "/ingest/logs"),
    ("POST", "/ingest/changes"),
    ("POST", "/v1/metrics"),
    ("POST", "/v1/logs"),
    ("POST", "/v1/traces"),
}


def _path(template: str) -> str:
    return (
        template.replace("{service}", "checkout")
        .replace("{metric}", "cpu_percent")
        .replace("{request_id}", "5f0c3a7e-1b2d-4c5e-9f00-0123456789ab")
        .replace("{incident_id}", "5f0c3a7e-1b2d-4c5e-9f00-0123456789ab")
        .replace("{team_id}", "5f0c3a7e-1b2d-4c5e-9f00-0123456789ab")
        .replace("{item_id}", "5f0c3a7e-1b2d-4c5e-9f00-0123456789ab")
        .replace("{severity}", "P2")
        .replace("{alert_id}", "5f0c3a7e-1b2d-4c5e-9f00-0123456789ab")
        .replace("{rule_id}", "5f0c3a7e-1b2d-4c5e-9f00-0123456789ab")
        .replace("{attachment_id}", "5f0c3a7e-1b2d-4c5e-9f00-0123456789ab")
        .replace("{version}", "1")
        .replace("{proposal_id}", "5f0c3a7e-1b2d-4c5e-9f00-0123456789ab")
        .replace("{decision}", "approve")
        .replace("{name}", "demo-host-1")
        .replace("{channel_id}", "5f0c3a7e-1b2d-4c5e-9f00-0123456789ab")
        .replace("{dashboard_id}", "5f0c3a7e-1b2d-4c5e-9f00-0123456789ab")
        .replace("{trace_id}", "4bf92f3577b34da6a3ce929d0e0e4736")
    )


def _url(template: str) -> str:
    query = "" if template == "/services" else f"?{SINCE}"
    return _path(template) + query


def test_every_route_is_listed_in_the_matrix() -> None:
    # The OpenAPI schema lists every operation, including routes inside included routers.
    paths = create_app().openapi()["paths"]
    routes = {(method.upper(), path) for path, operations in paths.items() for method in operations}

    assert routes == set(GATED) | SCOPED | NOT_ROLE_GATED


@pytest.mark.parametrize("role", list(Role))
@pytest.mark.parametrize("template", list(GATED))
def test_each_role_gets_the_matrix_answer(
    role: Role, template: tuple[str, str], monkeypatch: pytest.MonkeyPatch
) -> None:
    method, path_template = template
    app = create_app()
    app.dependency_overrides[current_user_id] = lambda: uuid4()

    async def roles_of(_request: object, _user_id: object) -> frozenset[Role]:
        return frozenset({role})

    monkeypatch.setattr(access, "load_roles", roles_of)
    # Only the status is checked: an allowed request reaches a handler that has no database here.
    response = TestClient(app, raise_server_exceptions=False).request(method, _url(path_template))

    denied = response.status_code == 403
    assert denied != allows([role], GATED[template]), (role, template, response.status_code)


@pytest.mark.parametrize("template", [*GATED, *SCOPED])
def test_no_token_is_refused_before_any_role_check(template: tuple[str, str]) -> None:
    method, path_template = template
    response = TestClient(create_app()).request(method, _url(path_template))

    assert response.status_code == 401
