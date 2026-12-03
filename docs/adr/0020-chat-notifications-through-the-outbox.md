# 0020. Chat notifications through the outbox

- **Status:** Accepted
- **Date:** 2026-12-04

## Context

A fired alert became a draft, and nobody heard until a person raised it as an incident, which then sent email. The prod team expects to be told in Slack or Microsoft Teams the moment something critical happens, as Datadog and Grafana do.

## Decision

- An Admin adds Slack or Teams channels to a team, as incoming-webhook URLs. There is no Slack app or Teams bot.
- A P1 or P2 alert posts to every enabled channel of its service's team the moment it fires. The draft is still created, and a person still raises the incident. P3 and P4 alerts post nothing. A repeat folded into an open alert posts nothing.
- Services in the Unassigned team page the Unassigned team's channels, so that team is the fallback.
- Posts go through the existing outbox ([ADR 0008](0008-job-queue-and-outbox-in-postgresql.md)): the row is written in the same transaction as the alert, and the worker posts it with the same backoff as email. A webhook row carries its channel and a ready-made JSON payload; email rows carry neither.
- Slack gets a `text` message. Teams gets the Workflows webhook format, one Adaptive Card; the older Office 365 connector webhooks are being retired by Microsoft and are not supported.
- Webhook URLs are secrets. Only Admins manage channels, the API shows URLs masked, and the audit log records that a URL changed, never its value.
- A URL must be https on the chat service's own hosts (`hooks.slack.com`; `*.logic.azure.com`, `*.powerplatform.com` or `*.webhook.office.com` for Teams), so a channel cannot be used to reach internal addresses. `WEBHOOK_ALLOW_HOSTS` adds hosts for test sinks only.

## Consequences

- Paging needs no new service and no new dependency: the worker posts with Python's standard library.
- A dead or revoked webhook is retried hourly for as long as it fails, as email is; the channels page shows its last error.
- A team with no channel is not paged; the channels page names such teams.
- Acknowledging or raising from inside Slack or Teams needs an app and a public callback, and is left for later.
