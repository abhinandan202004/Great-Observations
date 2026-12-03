import pytest

from infrawatch_core.chat import ChatKind, Page, mask, pages, payload, url_problem

PAGE = Page("P1 alert: High CPU", [("Service", "checkout"), ("Host", "web-1")], "http://web/drafts")


def test_only_p1_and_p2_page() -> None:
    assert [pages(s) for s in ("P1", "P2", "P3", "P4")] == [True, True, False, False]


@pytest.mark.parametrize(
    ("kind", "url"),
    [
        (ChatKind.SLACK, "https://hooks.slack.com/services/T0/B0/x"),
        (ChatKind.TEAMS, "https://prod-12.westus.logic.azure.com:443/workflows/abc"),
        (ChatKind.TEAMS, "https://default1.environment.api.powerplatform.com/powerautomate/x"),
    ],
)
def test_the_chat_services_own_hosts_are_allowed(kind: ChatKind, url: str) -> None:
    assert url_problem(kind, url) is None


@pytest.mark.parametrize(
    ("kind", "url"),
    [
        (ChatKind.SLACK, "http://hooks.slack.com/services/x"),  # not https
        (ChatKind.SLACK, "https://hooks.slack.com.evil.example/x"),
        (ChatKind.SLACK, "https://user:pw@hooks.slack.com/x"),
        (ChatKind.SLACK, "https://prod.logic.azure.com/x"),  # a Teams host for a Slack channel
        (ChatKind.TEAMS, "https://169.254.169.254/latest/meta-data"),
        (ChatKind.TEAMS, "https://evillogic.azure.com/x"),
        (ChatKind.TEAMS, "https://api:8000/admin"),
    ],
)
def test_anything_else_is_refused(kind: ChatKind, url: str) -> None:
    assert url_problem(kind, url) is not None


def test_a_named_test_sink_may_use_http() -> None:
    assert url_problem(ChatKind.SLACK, "http://hook-sink:9000/s", frozenset({"hook-sink"})) is None
    assert url_problem(ChatKind.SLACK, "http://other:9000/s", frozenset({"hook-sink"})) is not None


def test_a_masked_url_keeps_the_host_and_last_four() -> None:
    assert (
        mask("https://hooks.slack.com/services/T0/B0/secretXYZW") == "https://hooks.slack.com/…XYZW"
    )


def test_slack_gets_text_with_a_link() -> None:
    text = payload(ChatKind.SLACK, PAGE)["text"]
    assert text.startswith("*P1 alert: High CPU*\nService: checkout\nHost: web-1")
    assert text.endswith("<http://web/drafts|Open in InfraWatch>")


def test_teams_gets_one_adaptive_card() -> None:
    body = payload(ChatKind.TEAMS, PAGE)
    (attachment,) = body["attachments"]
    card = attachment["content"]
    assert body["type"] == "message"
    assert attachment["contentType"] == "application/vnd.microsoft.card.adaptive"
    assert card["body"][1]["facts"][1] == {"title": "Host", "value": "web-1"}
    assert card["actions"][0]["url"] == "http://web/drafts"
