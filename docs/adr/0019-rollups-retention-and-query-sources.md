# 0019. Rollups, retention and query sources

- **Status:** Accepted
- **Date:** 2026-12-03

## Context

Raw samples arrive every 5 s per series and are kept 30 days. A chart of a week or a month read from them would scan millions of rows to draw about 300 points, and nothing older than 30 days would exist.

## Decision

- Two TimescaleDB continuous aggregates hold every series: `metrics_1m` (per minute) and `metrics_1h` (per hour, built from `metrics_1m`). Each row keeps avg, min, max, sum, count, the last value and `seen`, the time of the newest sample in the bucket.
- Retention: raw samples 30 days, `metrics_1m` 90 days, `metrics_1h` 1 year, spans 7 days. Raw samples are compressed after a day.
- `GET /query/metrics` aims for about 300 points. The step decides the source: raw below a minute, `metrics_1m` below an hour, `metrics_1h` above that, and the step is rounded up to the source's resolution. Rollup averages are recombined as `sum(sum) / sum(count)`, never as an average of averages.
- A 95th percentile cannot be rebuilt from rollups, so it reads raw samples and is refused for ranges over 24 hours.
- A rate (for counters) is the change in each bucket's last value divided by the time between the buckets' newest samples (`seen`). Dividing by the bucket width would under-read the bucket still filling. A negative change is a counter reset, and that bucket is dropped.

## Consequences

- Long ranges cost the same as short ones: a year at hourly resolution is about 9,000 rows per series.
- Rollups refresh on a schedule (every minute and every 30 minutes), and `materialized_only = false` fills the newest buckets from raw data, so charts are never stale.
- Changing a rollup's columns means dropping and rebuilding it from the raw data still kept (migration 0018 did this to add `seen`). History older than 30 days survives only in the rollups, so such a migration must not run after raw data older than the rollups' own history has been dropped, or that history is lost.
