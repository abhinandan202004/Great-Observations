# 0024. SLOs, error budgets and uptime checks

- **Status:** Accepted
- **Date:** 2026-12-12

## Context

InfraWatch could say a service was slow or failing right now, but not whether it kept its promise over a month, how much room for failure was left, or whether an endpoint answered at all. Spans are kept 7 days and raw metrics 30, shorter than the windows such promises run over.

## Decision

- **Uptime checks.** The worker probes HTTP(S) URLs every 30 s, 1 min or 5 min, judging the status (2xx, 3xx or one code) and, optionally, a string in the body. Redirects are not followed. Checks may target internal hosts such as `http://api:8000/health`. Link-local and cloud-metadata addresses are refused when the check is saved and again, after resolving the name, before each probe. Only Admins manage checks.
- Each probe is written as ordinary metric samples, `uptime_up` (1 or 0) and `uptime_response_ms`, labelled `check.name` under the check's service. Charts, dashboards, threshold and absence rules work on uptime with nothing new.
- **SLOs** have three kinds. Each counts good events over total events:
  - **availability:** server spans of a service, or of one operation, that did not fail;
  - **latency:** the same spans, answered within N ms;
  - **uptime:** probes of one check that succeeded.
  Targets are from 50% up to, but not including, 100%. Windows roll over 7, 28 or 30 days.
- The worker copies each SLO's good and total counts per minute into `slo_minutes` (a hypertable kept 90 days), recounting the last 5 minutes on each pass for late spans. Every figure and alert reads only those counts, so an SLO outlives the raw data behind it. A new SLO starts from what the raw data still holds, at most 7 days. Changing what an SLO counts discards its counts and starts again.
- **Burn alerts** follow the Google SRE workbook's multi-window, multi-burn-rate method. They fire while the budget burns over 14.4× over both the last hour and the last 5 minutes, or over 6× over both the last 6 hours and the last 30 minutes.
- Each SLO owns one alert rule of a fifth kind, `slo`, named "<SLO> budget burn" (P2 by default, and it can be switched off). Its series is the burn divided by the allowed rate, so it fires above 1. Drafts, pages, silences and repeat folding work unchanged. The rule is created, changed and retired only through its SLO; the rules API refuses it with 409.

## Consequences

- One query per SLO every 30 s over the last few minutes of spans or samples; a minute row per SLO per minute.
- An SLO older than 90 days only sees its last 90 days; windows are at most 30, so nothing is lost.
- The probe checks the resolved address and urllib resolves it again to connect: a DNS answer that changes in between is not caught, as with webhooks. Checks come only from Admins.
- One worker probes from one place: "up" means reachable from InfraWatch, not from every user.
- Left out: multi-location probes, TCP, ping and certificate checks, following redirects, SLOs over arbitrary metrics, calendar-month windows, a public status page, and separate severities per window pair.
