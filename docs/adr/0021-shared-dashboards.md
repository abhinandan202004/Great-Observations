# 0021. Shared dashboards built from explorer queries

- **Status:** Accepted
- **Date:** 2026-12-04

## Context

[ADR 0014](0014-defer-full-dashboard-builder.md) deferred a full dashboard builder and shipped one prebuilt page per service plus a per-user list of metric panels. With labels, rollups and the query API in place ([ADR 0018](0018-otlp-ingest-and-label-model.md), [ADR 0019](0019-rollups-retention-and-query-sources.md)), a builder became mostly a matter of saving explorer queries.

## Decision

- A dashboard is a shared, named row: a title, an owner, and up to 24 panels in display order. A panel is a title, a kind (line, area, bar, stat, gauge or table) and one to five queries in the explorer's compact form, so a panel and an explorer link describe a query the same way.
- Anyone who may view telemetry may read and create dashboards. Only the owner or an Admin changes or deletes one. Host overview, Fleet and Service overview are prebuilt, have no owner, and only an Admin changes them; anyone may duplicate them.
- `$service` and `$host` in a query make the page offer a picker; the chosen values, the time range and the refresh live in the URL, so a view can be shared.
- Each user's old panel list was copied into a dashboard of their own, and the old layout table and the per-service dashboard endpoint were removed.
- Export writes the same JSON the API takes, so Import is a create.

## Consequences

- Dashboards add no query path of their own: every panel goes through `/query/metrics` and its rollups, so a 30-day dashboard costs about what a 1-hour one does.
- Panels flow in order in a responsive grid; there is no free-form placing or resizing.
- Only two variables exist. More would need a stored list of variable definitions.
