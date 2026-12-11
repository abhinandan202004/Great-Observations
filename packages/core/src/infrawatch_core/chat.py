"""Chat notifications: which alerts page, which webhook URLs are allowed, and the message bodies.

Slack takes an incoming-webhook ``text`` message. Teams takes the Workflows webhook format: a
``message`` with one Adaptive Card attachment (the old Office 365 connector format is retired).
A generic webhook takes our own JSON, signed by the worker with the channel's secret.
"""

import ipaddress
from dataclasses import dataclass, field
from enum import StrEnum
from typing import Any
from urllib.parse import urlsplit

from infrawatch_core.lifecycle import Severity


class ChatKind(StrEnum):
    SLACK = "slack"
    TEAMS = "teams"
    WEBHOOK = "webhook"


SEVERITIES = tuple(Severity)  # most severe first

# Exact host for Slack; Teams Workflows webhooks live under these domains.
SLACK_HOSTS = frozenset({"hooks.slack.com"})
TEAMS_SUFFIXES = (".logic.azure.com", ".powerplatform.com", ".webhook.office.com")


def at_least(severity: str, minimum: str) -> bool:
    """Whether an alert of ``severity`` pages a channel that wants ``minimum`` or worse."""
    return SEVERITIES.index(Severity(severity)) <= SEVERITIES.index(Severity(minimum))


def public_address(address: str) -> bool:
    """An address on the open internet: not loopback, private, link-local or cloud metadata."""
    return ipaddress.ip_address(address).is_global


def _looks_public(host: str) -> bool:
    try:
        return public_address(host)
    except ValueError:  # a name: the worker checks what it resolves to before each post
        return "." in host and not host.endswith((".localhost", ".local", ".internal"))


def url_problem(kind: ChatKind, url: str, extra_hosts: frozenset[str] = frozenset()) -> str | None:
    """Why the URL may not be used, or None: https only, to the chat services' own hosts, or,
    for a generic webhook, to any host on the open internet."""
    parts = urlsplit(url)
    host = (parts.hostname or "").lower()
    # Test sinks are named by the operator, so plain http is allowed for them only.
    if host in extra_hosts and parts.scheme in {"http", "https"}:
        return None
    if parts.scheme != "https":
        return "The webhook URL must start with https://."
    if parts.username or parts.password:
        return "The webhook URL must not contain a user name or password."
    if kind is ChatKind.WEBHOOK:
        if _looks_public(host):
            return None
        return "A webhook URL must point at a public host, not a private or local address."
    if kind is ChatKind.SLACK and host in SLACK_HOSTS:
        return None
    if kind is ChatKind.TEAMS and host.endswith(TEAMS_SUFFIXES):
        return None
    if kind is ChatKind.SLACK:
        return "A Slack webhook URL starts with https://hooks.slack.com/."
    return (
        "A Teams webhook URL comes from a Teams workflow, on logic.azure.com or powerplatform.com."
    )


def mask(url: str) -> str:
    """Enough to recognise the webhook, not enough to use it."""
    parts = urlsplit(url)
    return f"{parts.scheme}://{parts.hostname}/…{url[-4:]}"


@dataclass(frozen=True)
class Page:
    title: str  # "P1 alert: High CPU"
    facts: list[tuple[str, str]]  # label, value
    link: str
    # The same alert as fields, for a generic webhook: event, severity, rule, service, ...
    data: dict[str, Any] = field(default_factory=dict)


def payload(kind: ChatKind, page: Page) -> dict[str, Any]:
    if kind is ChatKind.WEBHOOK:
        return {"event": "alert.fired", "title": page.title, **page.data, "link": page.link}
    if kind is ChatKind.SLACK:
        lines = [f"*{page.title}*", *(f"{label}: {value}" for label, value in page.facts)]
        lines.append(f"<{page.link}|Open in InfraWatch>")
        return {"text": "\n".join(lines)}
    card = {
        "$schema": "http://adaptivecards.io/schemas/adaptive-card.json",
        "type": "AdaptiveCard",
        "version": "1.4",
        "body": [
            {
                "type": "TextBlock",
                "text": page.title,
                "weight": "Bolder",
                "size": "Medium",
                "wrap": True,
            },
            {
                "type": "FactSet",
                "facts": [{"title": label, "value": value} for label, value in page.facts],
            },
        ],
        "actions": [{"type": "Action.OpenUrl", "title": "Open in InfraWatch", "url": page.link}],
    }
    return {
        "type": "message",
        "attachments": [
            {"contentType": "application/vnd.microsoft.card.adaptive", "content": card}
        ],
    }
