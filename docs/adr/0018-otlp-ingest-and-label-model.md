# 0018. OpenTelemetry ingest and the label model

- **Status:** Accepted
- **Date:** 2026-12-03

## Context

Telemetry arrived only from our own agent and demo app, through `/ingest/*`. Each metric was one series per service, so one service running on three hosts mixed their readings into one line. Competing products accept OpenTelemetry from any sender and keep every series apart by its labels.

## Decision

- The API accepts OTLP over HTTP at `POST /v1/metrics`, `/v1/logs` and `/v1/traces`, as protobuf or JSON, with the same Bearer ingest key as `/ingest/*`. The `/ingest/*` endpoints stay.
- A resource's `service.name` names the service. Every other resource and data-point attribute, `host.name` included, goes into an `attrs jsonb` column on `metric_samples` and `log_entries`.
- A series is (service, metric, attrs), and the primary key of `metric_samples` is (service_id, metric, attrs, time). Every reader groups by `attrs` rather than averaging series together.
- An unknown `service.name` is registered under the seeded Unassigned team, so any OpenTelemetry sender works without setup; an Admin moves it to its team.
- Gauges and sums are stored as values. A histogram is stored as `<name>_count`, `<name>_sum` and `<name>_p95`, the percentile estimated from its buckets.
- Ingest writes straight to PostgreSQL in the request, with `ON CONFLICT DO NOTHING` so a resent batch stores nothing twice. There is no broker in front of it ([ADR 0008](0008-job-queue-and-outbox-in-postgresql.md), [ADR 0010](0010-event-fan-out-with-listen-notify.md)).

## Consequences

- An OpenTelemetry Collector's `hostmetrics` receiver, or any SDK, can report to InfraWatch with no code on our side.
- Labels are free-form: a sender with a high-cardinality label (a request id, say) creates a series per value. The query API caps a result at 50 series.
- Data arriving while the API is down is lost unless the sender buffers it; our agent keeps a bounded on-disk buffer ([ADR 0015](0015-python-collector-agent.md)). A broker becomes worth its memory only when ingest volume outgrows one API process.
- Until an Admin assigns an auto-registered service, its alerts have no owning team for on-call routing.
