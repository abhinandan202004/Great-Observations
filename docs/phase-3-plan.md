# InfraWatch 2.0: Phase 3 implementation plan

> **Status: approved on 2026-12-29.** M16 to M18 are implemented. Two steps remain open: the run against a real ServiceNow instance, and putting the site online.

## 1. Scope

Phase 3 delivers two-way ServiceNow synchronisation (checks G7.1 to G7.3) and a cloud deployment. The phase's other candidates, trace ingestion and the dashboard builder, were delivered earlier in the observability overhaul (O1 to O7).

## 2. Decisions confirmed on 2026-12-29

| # | Item | Decision |
|---|---|---|
| 1 | Testing *(ADR 0028)* | CI uses a stand-in for the Table API. G7.1 and G7.2 are marked verified only after the same script passes against a real developer instance. |
| 2 | Changes made in ServiceNow *(ADR 0028)* | InfraWatch's lifecycle wins: they may acknowledge, resolve or reopen an incident, and never close it without an approved runbook. |
| 3 | Host *(ADR 0029)* | Not chosen yet. The deployment files work on any Linux server, Intel or ARM. |
| 4 | Access | A private demonstration; email stays in Mailpit. |

## 3. Milestones

| Milestone | Delivers | Verified by |
|---|---|---|
| **M16. ServiceNow synchronisation** | The mapping in `infrawatch_core.servicenow`, the worker's job, `servicenow_links`, and the Admin API | `scripts/check-servicenow.sh`, unit tests |
| **M17. Admin page** | `/admin/servicenow`: on and off, counts, failures and mismatches with a retry; the record number on the incident page | Vitest |
| **M18. Deployment** | `compose.prod.yaml` with Caddy, generated secrets, a sign-in limit, a guard against example secrets, backup and restore, [`deployment.md`](deployment.md) | A local run of the production files; CI validates them |

## 4. Acceptance checks

| Check | State |
|---|---|
| G7.1 A raised incident creates its record | Passes against the stand-in; a real instance is outstanding |
| G7.2 Status changes travel both ways, and a retry never duplicates | Passes against the stand-in; a real instance is outstanding |
| G7.3 Off or unreachable, the application works unchanged, and failures are visible to an Admin | Verified |

## 5. Outstanding

1. **A real ServiceNow instance.** Create a free developer instance, put its address, user and password in `.env`, and run `bash scripts/check-servicenow.sh real`. The script removes the records it creates. The close code (`SERVICENOW_CLOSE_CODE`) may need changing to one the instance lists.
2. **Going online.** Choose the host and host name, then follow [`deployment.md`](deployment.md).

## 6. Not included

Comments, assignment and attachments in the synchronisation; sending incidents raised before it was turned on; OAuth for ServiceNow; Kubernetes, a container registry and automatic deployment; a public read-only account.
