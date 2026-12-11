# 0022. Traces and APM read straight from raw spans

- **Status:** Accepted
- **Date:** 2026-12-12

## Context

[ADR 0018](0018-otlp-ingest-and-label-model.md) stores OTLP spans in a `spans` hypertable kept for 7 days, but nothing read them. Tracing products centre on three views: one trace as a waterfall, each service's rate, errors and duration, and a map of who calls whom.

## Decision

- Trace search, one trace, the per-service and per-operation figures, the latency heatmap and the service map are all queries over raw `spans`; there is no span rollup.
- Service figures count server spans only: the requests a service answered. Apdex uses T = 500 ms.
- A map edge is a client span whose child server span is in another service, joined on trace id and parent span id. A client span with `db.system` is an edge to a database node of that name.
- Traces and service figures need view-telemetry. A trace's log lines come with it only for roles that may read logs, as on the host page.
- The demo app builds its four-span checkout traces as OTLP JSON and posts them to `/v1/traces`, rather than taking the OpenTelemetry SDK as a dependency. Its log lines carry the trace and span id.

## Consequences

- No new tables or jobs, and the figures are exact. Ranges are capped at the 7 days spans are kept.
- Wide ranges cost a scan of every server span in them. At the demo's rate a week is about 12 million spans, so a per-minute continuous aggregate of span figures is the next step if long ranges get slow.
- A service that receives calls but sends no spans of its own does not appear on the map.
