# 0023. Rule editing, log rules, silences and signed webhooks

- **Status:** Accepted
- **Date:** 2026-12-12

## Context

Alert rules could only be made in SQL, and edited only in their threshold, duration, severity and on/off. Nothing fired on log lines. There was no way to keep a planned maintenance from paging, and only Slack and Teams could be paged, always for P1 and P2. Teams that run PagerDuty, Opsgenie or their own automation had no way in.

## Decision

- Admins create, edit and delete rules in the web app, through `POST`, `PUT` and `DELETE /alert-rules`. Every change is audited. An edit merges over the stored rule, so a partial body keeps the rest. An automatic anomaly rule may be edited but stays an anomaly rule.
- Deleting is soft (`deleted_at`). Past alerts and incidents still name the rule; rule names, and the one automatic rule per metric, are unique among live rules only.
- A fourth rule kind, **log**, counts a service's log lines that match chosen levels and/or the explorer's text search. It fires when more than N lines fall within its window. Its threshold is that line count, its comparator is `above` and its metric is the fixed `log lines`, so drafts, pages and figures need no new shape. The worker turns per-minute counts into trailing-window totals and judges them like any other series, so a long burst stays one draft.
- A **silence** covers one service, optionally one rule, and optionally series carrying given labels, for at most 7 days. An alert it covers is still made and marked with the silence; only its pages are skipped. Ending a silence early moves its end to now, so its history stays. Production Support and SREs may silence (a `silence_alerts` permission), without being Admins.
- A channel can be a **generic webhook**. It may point at any public https URL; private, loopback, link-local and metadata addresses are refused when the channel is saved and again, after resolving the name, before each post. Each post is our own JSON (`"event": "alert.fired"` and the alert as fields), signed with a per-channel secret: `X-InfraWatch-Signature: sha256=<HMAC-SHA256 of "<timestamp>.<raw body>">` and `X-InfraWatch-Timestamp`. The secret is shown once, when the channel is made.
- Every channel pages for its own **minimum severity** and worse. Existing channels default to P2, so they page exactly as before.

## Consequences

- Rule changes no longer need a database session, and every one is in the audit log.
- A deleted rule's row is never removed; restoring one is a SQL update, not a feature.
- Log rules read `log_entries` every pass, one indexed range scan per rule over its window.
- A silenced alert is visible on Drafts, so a maintenance window hides no evidence.
- The address check resolves the name, and urllib resolves it again to connect: a DNS answer that changes in between is not caught. Webhook URLs come only from Admins; pin the connection to the checked address if that changes.
- Rotating a webhook secret means deleting the channel and adding it again.
- Left out: rules over traces, rules that match labels, recurring silences, "resolved" messages.
