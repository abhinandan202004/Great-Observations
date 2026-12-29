# 0028. ServiceNow field mapping and state-based synchronisation

- **Status:** Accepted
- **Date:** 2026-12-29

## Context

ADR 0013 made ServiceNow synchronisation an optional Phase 3 integration and left the field mapping open. Checks G7.1 to G7.3 require a record per raised incident, status changes in both directions without duplicates, and an application that works unchanged while ServiceNow is off or unreachable. The two lifecycles differ: InfraWatch closes an incident only after a runbook is approved, and ServiceNow has no such rule.

## Decision

- **The worker makes every call.** Raising an incident only adds a row to `servicenow_links`, in the same transaction, while the synchronisation is on. Incidents raised while it is off, and imported ones, are never sent.
- **States are compared, not replayed.** The link stores what was last sent and last seen. Each pass sends what differs, then reads the linked records in batches. Repeating a pass repeats nothing.
- **The incident id is the idempotency key**, stored in `correlation_id`. It is looked up before a create, so a create whose reply was lost is adopted.
- **Mapping.**

  | InfraWatch | ServiceNow |
  |---|---|
  | title | `short_description` |
  | description, impact, service, link | `description` |
  | P1, P2, P3, P4 | impact and urgency 1-1, 1-2, 2-2, 2-3 |
  | Raised | New (1) |
  | Acknowledged, Investigating, Mitigating, Monitoring | In Progress (2) |
  | Resolved | Resolved (6), with `close_code` and `close_notes` |
  | Closed | Closed (7) |

- **InfraWatch's lifecycle wins.** In Progress there acknowledges a raised incident or reopens a resolved one. Resolved there steps through the remaining states to Resolved. Closed or Cancelled there changes nothing here; Admins see the mismatch. Where both sides changed, ours is sent.
- **Changes from ServiceNow name a "ServiceNow" user** in the timeline and the audit log. It has no password and no role.
- **Credentials stay in the environment.** The URL must be https, and redirects are refused so that the credentials never follow one.
- **An Admin turns it on**, and sees every failing or mismatched incident with a retry.

## Consequences

- Changes arrive within the polling interval (30 seconds), not at once. Polling works from a private network, where ServiceNow could not call back.
- Title, impact, description, severity, service and a link leave the deployment. Names, email addresses, logs and runbooks do not.
- The close code must be one the instance knows, so it is a setting.
- Comments, assignment and attachments are not synchronised.
- CI uses a stand-in (`scripts/servicenow_stub.py`). It checks our behaviour, not a real instance's policies; `check-servicenow.sh real` does that.
