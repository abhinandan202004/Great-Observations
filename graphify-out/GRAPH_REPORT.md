# Graph Report - Great-Observations  (2026-12-12)

## Corpus Check
- 296 files · ~120,438 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 21 file(s) not represented in the graph (top: (none) 10, .typed 5, .css 2)

## Summary
- 2480 nodes · 5789 edges · 180 communities (121 shown, 59 thin omitted)
- Extraction: 95% EXTRACTED · 5% INFERRED · 0% AMBIGUOUS · INFERRED: 294 edges (avg confidence: 0.92)
- Token cost: 222,340 input · 0 output

## Graph Freshness
- Built from commit: `7a561961`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- devDependencies
- Contributing to InfraWatch
- InfraWatch 2.0 README overview
- incidents.py
- ADR 0011: Authentication and tokens
- TypeScript Compiler Options
- auth.py
- with
- interval
- args
- attachments.py
- Workflow Permissions
- compose.yaml
- query.py
- ci.yml
- CI Web Job
- infrawatch_agent/__main__.py
- change_status
- check-anomaly.sh
- steps
- hosts.py
- Alerting Milestones
- On-call Notifications
- ServiceNow Integration
- M1 Environment Setup
- M2 Telemetry Ingest
- M7 Runbook Gate
- API-Core Dependency
- Graphify Project Skill
- Ponytail Skill
- Alerting Section
- Open Items
- G6 AI Gate
- G7 ServiceNow Gate
- Glossary
- Risks and Mitigations
- Agent Package
- Demo App Package
- anomalous_since
- Workspace Root
- init-infrawatch.sh
- infrawatch_api/telemetry.py
- otlp.py
- jobs
- test_ingest_auth.py
- logs.py
- channels.py
- dashboards.py
- stack.ts
- migrate
- oncall/page.tsx
- Architecture decision records index
- explorer.tsx
- hosts.ts
- incident.tsx
- Gate G3 Incident lifecycle (9 checks)
- Status
- check-audit.sh
- infrawatch_api/oncall.py
- ci-passed
- check-telemetry.sh
- environment
- migrate
- drafts/page.tsx
- Capability
- agent-2
- test_otlp.py
- environment
- ADR 0008: Job queue and transactional outbox in PostgreSQL
- logs/explorer.tsx
- infrawatch-api FastAPI service
- react
- timers
- check-incidents.sh
- scripts
- collector.py
- check-auth.sh
- Reporter
- package.json
- eslint.config.mjs
- check-notifications.sh
- infrawatch_demo_app/main.py
- next
- getJson
- check-escalation.sh
- check-alerts.sh
- record
- typing
- check-hosts.sh
- search.tsx
- sqlalchemy
- check-alert-baseline.sh
- check-dashboard.sh
- check-attachments.sh
- hooks.py
- check-live.py
- dashboard.tsx
- ADR 0008: Job queue and transactional outbox in PostgreSQL
- runbook.tsx
- migrate
- time-picker.tsx
- vitest
- check-runbooks.sh
- require_ingest_key
- check-query.sh
- AI layer design (section 6.7)
- apm.py
- check-otlp.sh
- live.ts
- sqlalchemy_dialects
- infrawatch_demo_app/__main__.py
- 0018-otlp-ingest-and-label-model.md
- test_agent_entrypoint.py
- check-channels.sh
- drafts.py
- vitest.config.mts
- healthcheck
- runbooks.py
- test_logs.py
- live.py
- query_metrics
- infrawatch_demo_app/telemetry.py
- alerts.py
- service-map.tsx
- trace.tsx
- get_trace
- useUserInvalid
- typing
- 0018_rollup_seen.py
- json
- logs/page.test.tsx
- storage.py
- 0020_dashboards.py
- Phase 1 implementation plan
- 0018-otlp-ingest-and-label-model.md
- Incident lifecycle states and transitions (section 6.4)
- test_demo_app_faults.py
- check-logs.sh
- json
- 0007_checklists_and_sla.py
- sniff
- sqlalchemy_ext_asyncio
- check-traces.sh
- app/page.tsx
- 0010_escalation.py
- 0012_runbooks.py
- 0013_incident_events.py
- 0014_anomaly_rules_and_proposals.py
- 0019_notification_channels.py

## God Nodes (most connected - your core abstractions)
1. `getJson()` - 56 edges
2. `react` - 51 edges
3. `record()` - 46 edges
4. `Capability` - 39 edges
5. `vitest` - 33 edges
6. `postJson()` - 32 edges
7. `require()` - 28 edges
8. `get()` - 26 edges
9. `Role` - 25 edges
10. `current_user_id()` - 25 edges

## Surprising Connections (you probably didn't know these)
- `test_every_role_has_a_demo_user()` --uses--> `Role`  [INFERRED]
  apps/api/tests/test_seed_data.py → packages/core/src/infrawatch_core/roles.py
- `AI layer two-tier design` --semantically_similar_to--> `AI layer design (section 6.7)`  [INFERRED] [semantically similar]
  context.md → docs/specification.html
- `Incident lifecycle and transitions` --semantically_similar_to--> `Incident lifecycle states and transitions (section 6.4)`  [INFERRED] [semantically similar]
  context.md → docs/specification.html
- `Runbook process and controlled taxonomy` --semantically_similar_to--> `Runbook form fields and process (section 6.6)`  [INFERRED] [semantically similar]
  context.md → docs/specification.html
- `Severity and SLA defaults (P1-P4)` --semantically_similar_to--> `Incident lifecycle states and transitions (section 6.4)`  [INFERRED] [semantically similar]
  README.md → docs/specification.html

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **InfraWatch authentication credential stack** — docs_adr_0011_argon2id, docs_adr_0011_access_jwt, docs_adr_0011_refresh_token, docs_adr_0011_per_agent_api_key, docs_adr_0011_hmac_sha256 [EXTRACTED 1.00]
- **GitHub Actions CI job set** — docs_adr_0016_github_actions_workflow, docs_adr_0016_ci_passed_job, docs_adr_0016_python_dockerfile, docs_adr_0016_gitleaks_scan, docs_adr_0016_branch_protection [EXTRACTED 1.00]
- **Broker-free PostgreSQL-centric infrastructure (queue + outbox + fan-out)** — docs_adr_0008_outbox_table, docs_adr_0008_select_for_update_skip_locked, docs_adr_0010_listen_notify, docs_adr_0010_incident_event_log [EXTRACTED 1.00]
- **Server-side enforcement, degrade gracefully, configuration over code, reproducibility** — readme_architecture, context_design_principles, docs_specification_architecture [INFERRED 0.85]
- **Four-stage flow across all specification documents** — readme_four_stage_flow, context_four_stage_flow, docs_specification_overview [INFERRED 0.85]
- **Three-phase delivery roadmap P1/P2/P3** — readme_roadmap, context_phasing, docs_specification_phasing, docs_phase_1_plan_scope [INFERRED 0.85]

## Communities (180 total, 59 thin omitted)

### Community 0 - "devDependencies"
Cohesion: 0.12
Nodes (16): devDependencies, jsdom@^29.1.1, @playwright/test@^1.65.1, @testing-library/dom@^10.4.2, @testing-library/react@^16.3.3, @types/node@^22.20.5, @types/react@^19, typescript@^5 (+8 more)

### Community 1 - "Contributing to InfraWatch"
Cohesion: 0.25
Nodes (9): Protect main branch ruleset (ci-passed check), Container image builds for api/worker/agent/demo/web, Contributing to InfraWatch, Development prerequisites (uv, Node 22, Docker 27, Git), Working practices (branches, commits, server-side enforcement), M0 Repository foundation and CI, M10 Phase 1 hardening and release, Gate G10 The demonstration (3 checks) (+1 more)

### Community 2 - "InfraWatch 2.0 README overview"
Cohesion: 0.09
Nodes (23): Compose architecture and principal data entities, Full agreed decision register, Four-stage flow original description, InfraWatch 2.0 project context, Role/capability permission matrix, Phasing P1/P2/P3 and acceptance checks, Compose architecture and principal data entities (section 7), Business case (problem, value, portfolio) (+15 more)

### Community 3 - "incidents.py"
Cohesion: 0.11
Nodes (24): AssigneeIn, CheckIn, ChecklistItem, ChecklistItemIn, EscalationRecord, FiredAlert, list_incidents(), list_sla_policies() (+16 more)

### Community 4 - "ADR 0011: Authentication and tokens"
Cohesion: 0.18
Nodes (12): infrawatch-agent package, Short-lived access JWT (15 min), Argon2id password hashing, ADR 0011: Authentication and tokens, HMAC-SHA256 webhook signatures, Per-agent API key, Rotating revocable refresh token, Delivery retry with exponential backoff (1-60s, jitter) (+4 more)

### Community 5 - "TypeScript Compiler Options"
Cohesion: 0.11
Nodes (18): compilerOptions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib, module (+10 more)

### Community 6 - "auth.py"
Cohesion: 0.07
Nodes (27): check_password(), hash_password(), _hash_refresh(), issue_access_token(), login(), LoginRequest, logout(), Me (+19 more)

### Community 7 - "with"
Cohesion: 0.20
Nodes (10): with, cache, cache-dependency-path, enable-cache, fetch-depth, name, node-version, path (+2 more)

### Community 8 - "interval"
Cohesion: 0.10
Nodes (40): healthcheck, hostname, image, volumes, healthcheck, hostname, image, volumes (+32 more)

### Community 9 - "args"
Cohesion: 0.30
Nodes (14): build, build, build, build, MODULE, PACKAGE, args, context (+6 more)

### Community 10 - "attachments.py"
Cohesion: 0.13
Nodes (15): _add(), attach_file(), attach_logs(), attach_note(), attach_snapshot(), Attachment, download_file(), list_attachments() (+7 more)

### Community 11 - "Workflow Permissions"
Cohesion: 0.29
Nodes (7): secrets, permissions, contents, pull-requests, name, permissions, runs-on

### Community 12 - "compose.yaml"
Cohesion: 0.11
Nodes (17): name, volumes, agent-2-buffer, agent-3-buffer, agent-buffer, db-data, objectstore-data, x-api-build (+9 more)

### Community 13 - "query.py"
Cohesion: 0.20
Nodes (8): plan(), statement(), ago(), test_a_given_step_rounds_up_to_the_sources_resolution(), test_about_300_points_and_the_step_picks_the_source(), test_p95_reads_raw_samples_for_at_most_a_day(), test_refuses_ranges_it_cannot_serve(), test_the_statement_reads_the_chosen_source_and_aggregate()

### Community 14 - "ci.yml"
Cohesion: 0.20
Nodes (9): concurrency, cancel-in-progress, group, name, on, pull_request, push, branches (+1 more)

### Community 15 - "CI Web Job"
Cohesion: 0.29
Nodes (7): run, web, working-directory, defaults, name, runs-on, steps

### Community 16 - "infrawatch_agent/__main__.py"
Cohesion: 0.10
Nodes (21): Buffer, Sample, backoff_delay(), collect_forever(), deliver_forever(), flush(), CountingCollector, samples() (+13 more)

### Community 17 - "change_status"
Cohesion: 0.17
Nodes (19): load_roles(), publish(), add_checklist_item(), add_team(), assign(), change_severity(), change_status(), check_item() (+11 more)

### Community 18 - "check-anomaly.sh"
Cohesion: 0.38
Nodes (10): auto(), cleanup(), code(), fail(), fault(), propose(), check-anomaly.sh script, sql() (+2 more)

### Community 19 - "steps"
Cohesion: 0.22
Nodes (10): steps, E2E_BASE_URL, GITHUB_TOKEN, GITLEAKS_ENABLE_COMMENTS, RESULTS, steps, env, if (+2 more)

### Community 20 - "hosts.py"
Cohesion: 0.09
Nodes (23): get_host_health(), HealthLimit, HealthSettings, host_detail(), HostAlert, HostDetail, HostSummary, _latest() (+15 more)

### Community 21 - "Alerting Milestones"
Cohesion: 0.67
Nodes (3): M5 Static alerts and drafts, M9 Anomaly detection and dashboards, Gate G2 Dashboards and alerting (6 checks)

### Community 27 - "API-Core Dependency"
Cohesion: 0.67
Nodes (3): infrawatch-api, infrawatch-core, infrawatch-worker

### Community 40 - "anomalous_since"
Cohesion: 0.08
Nodes (36): breaches(), Comparator, firing_since(), Rule, anomalous_since(), centre_and_spread(), Direction, is_anomalous() (+28 more)

### Community 43 - "infrawatch_api/telemetry.py"
Cohesion: 0.15
Nodes (17): change_markers(), ChangeEvent, ChangeMarker, ingest_change(), ingest_logs(), ingest_metrics(), IngestResult, LogBatch (+9 more)

### Community 44 - "otlp.py"
Cohesion: 0.12
Nodes (13): _attrs(), _body(), _decode(), _hex_to_base64(), log_level(), _native(), otlp_logs(), otlp_metrics() (+5 more)

### Community 45 - "jobs"
Cohesion: 0.29
Nodes (7): name, runs-on, jobs, compose-smoke, python, name, runs-on

### Community 46 - "test_ingest_auth.py"
Cohesion: 0.07
Nodes (21): app(), client(), signed(), test_change_webhook_rejects_a_bad_signature(), test_change_webhook_rejects_a_body_changed_after_signing(), test_change_webhook_rejects_everything_when_no_secret_is_configured(), test_change_webhook_validates_a_correctly_signed_body(), test_ingest_rejects_everything_when_no_keys_are_configured() (+13 more)

### Community 47 - "logs.py"
Cohesion: 0.12
Nodes (12): bucket_seconds(), Count, Facets, Filters, log_facets(), log_histogram(), search_logs(), top() (+4 more)

### Community 48 - "channels.py"
Cohesion: 0.11
Nodes (23): add_channel(), change_channel(), Channel, ChannelChange, ChannelIn, _check_url(), delete_channel(), list_channels() (+15 more)

### Community 49 - "dashboards.py"
Cohesion: 0.08
Nodes (25): create_dashboard(), Dashboard, DashboardIn, delete_dashboard(), _editable(), get_dashboard(), list_dashboards(), _load() (+17 more)

### Community 50 - "stack.ts"
Cohesion: 0.18
Nodes (9): compose(), composeCommand(), email(), Message, PASSWORD, ROOT, signedIn(), sql() (+1 more)

### Community 51 - "migrate"
Cohesion: 0.12
Nodes (17): environment, ALERT_EVAL_SECONDS, DATABASE_URL, DEMO_USER_PASSWORD, INGEST_API_KEYS, JWT_SECRET, MAIL_FROM, S3_ACCESS_KEY (+9 more)

### Community 52 - "oncall/page.tsx"
Cohesion: 0.19
Nodes (11): shift(), OnCallPage(), TeamRotation(), shift(), asha, ben, Undelivered(), move() (+3 more)

### Community 53 - "Architecture decision records index"
Cohesion: 0.15
Nodes (13): Audit immutability and non-functional requirements, Python CI checks (ruff, mypy, pytest), Web CI checks (npm lint, typecheck, test), Transactional audit entry (actor, action, before/after), Audit table UPDATE/DELETE-rejecting trigger, ADR 0012: Immutable audit log, Architecture decision records index, ADR template (Context, Decision, Consequences) (+5 more)

### Community 54 - "explorer.tsx"
Cohesion: 0.14
Nodes (31): SeriesChart(), CHARTS, PanelView(), content(), Row, Explorer(), KINDS, ExplorePage() (+23 more)

### Community 55 - "hosts.ts"
Cohesion: 0.12
Nodes (30): Host(), key(), latest(), RANGES, HostPage(), COLUMNS, hostPath(), InfrastructurePage() (+22 more)

### Community 56 - "incident.tsx"
Cohesion: 0.13
Nodes (21): Clock(), Act, Incident(), StatusBar(), Task(), Work(), IncidentPage(), IncidentsPage() (+13 more)

### Community 57 - "Gate G3 Incident lifecycle (9 checks)"
Cohesion: 0.18
Nodes (11): Items resolved on 2026-11-09 (G6.3 target, G9.1 coverage, demo teams, agent, WebSocket), Python collector agent SQLite buffer and retry policy, Decisions confirmed on 2026-11-09, M3 Identity, RBAC and audit foundation, M4 Incident lifecycle core, M6 Attachments, notifications and on-call, M8 Live updates and thin-slice end-to-end test, WebSocket sequence numbers, replay and back-pressure policy (+3 more)

### Community 58 - "Status"
Cohesion: 0.20
Nodes (5): classify(), Move, Status, TransitionError, test_every_pair_matches_the_lifecycle_table()

### Community 61 - "infrawatch_api/oncall.py"
Cohesion: 0.06
Nodes (35): list_on_call(), on_call_now(), Person, RotationIn, RotationOut, rotations(), set_rotation(), TeamOnCall (+27 more)

### Community 62 - "ci-passed"
Cohesion: 0.25
Nodes (9): if, name, needs, runs-on, steps, ci-passed, steps, name (+1 more)

### Community 63 - "check-telemetry.sh"
Cohesion: 0.31
Nodes (7): api(), fault(), check-telemetry.sh script, sql(), utc_now(), wait_for_points_since(), wait_until()

### Community 64 - "environment"
Cohesion: 0.18
Nodes (11): RUSTFS_ACCESS_KEY, RUSTFS_ADDRESS, RUSTFS_CONSOLE_ADDRESS, RUSTFS_CONSOLE_ENABLE, RUSTFS_SECRET_KEY, environment, healthcheck, image (+3 more)

### Community 65 - "migrate"
Cohesion: 0.50
Nodes (4): depends_on, migrate, condition, depends_on

### Community 66 - "drafts/page.tsx"
Cohesion: 0.14
Nodes (19): Change, Chart(), chartOption(), Inks, Kind, Plotted, Point, inks (+11 more)

### Community 67 - "Capability"
Cohesion: 0.18
Nodes (21): allows(), Capability, permits(), Relation, Scope, scopes(), Role, test_assignment_needs_a_lead_unless_incident_commander() (+13 more)

### Community 68 - "agent-2"
Cohesion: 0.43
Nodes (8): environment, environment, environment, environment, AGENT_SERVICE, CHANGE_WEBHOOK_SECRET, INGEST_API_KEY, INGEST_URL

### Community 69 - "test_otlp.py"
Cohesion: 0.11
Nodes (10): bucket_quantile(), metric_points(), client(), test_bucket_quantile_edges(), test_gauge_and_sum_points_keep_their_value(), test_histograms_become_count_sum_and_an_interpolated_p95(), test_log_level_from_severity(), test_otlp_refuses_a_body_that_inflates_past_the_limit() (+2 more)

### Community 70 - "environment"
Cohesion: 0.40
Nodes (5): environment, DB_APP_PASSWORD, DB_OWNER_PASSWORD, POSTGRES_INITDB_ARGS, POSTGRES_PASSWORD

### Community 71 - "ADR 0008: Job queue and transactional outbox in PostgreSQL"
Cohesion: 0.29
Nodes (8): Bounded per-connection send queue (100 msgs), 20-second WebSocket heartbeat, Incident event sequence number, WebSocket gateway, ADR 0009: WebSockets for real-time updates, ADR 0010: Event fan-out with LISTEN/NOTIFY, Incident event log, PostgreSQL LISTEN/NOTIFY channel

### Community 72 - "logs/explorer.tsx"
Cohesion: 0.15
Nodes (23): FILTER_NAMES, LogsExplorer(), older(), FacetList(), Group(), Props, LogRow(), LogsPage() (+15 more)

### Community 73 - "infrawatch-api FastAPI service"
Cohesion: 0.24
Nodes (10): infrawatch-api FastAPI service, infrawatch-demo-app, Permission policy in infrawatch-core, Branch protection on main, ci-passed aggregate status check, ADR 0016: Continuous integration and container builds, GitHub Actions ci.yml workflow, gitleaks secret history scan (+2 more)

### Community 75 - "react"
Cohesion: 0.21
Nodes (18): Canvas(), LatencyHeatmap(), ServiceGraph(), COLUMNS, FiguresTable(), ServicePage(), ServiceView(), apdexWord() (+10 more)

### Community 76 - "timers"
Cohesion: 0.23
Nodes (12): Policy, Timer, _timer(), timers(), at(), test_a_late_acknowledgement_stays_breached(), test_a_regression_to_raised_does_not_restart_the_acknowledge_clock(), test_a_reopen_restarts_the_resolve_clock_from_raised() (+4 more)

### Community 77 - "check-incidents.sh"
Cohesion: 0.38
Nodes (9): code(), expect(), fail(), move(), post(), check-incidents.sh script, team_of(), token() (+1 more)

### Community 78 - "scripts"
Cohesion: 0.22
Nodes (9): scripts, build, dev, e2e, lint, start, test, test:coverage (+1 more)

### Community 79 - "collector.py"
Cohesion: 0.16
Nodes (6): Collector, host_name(), inventory(), label(), mountpoints(), test_inventory_names_the_host_after_otel_conventions()

### Community 81 - "Reporter"
Cohesion: 0.17
Nodes (7): Reporter, sign(), done(), test_flush_signs_changes_and_keeps_data_when_the_api_is_down(), handler(), scenario(), test_request_rate_uses_the_real_window_length()

### Community 82 - "package.json"
Cohesion: 0.14
Nodes (15): dependencies, echarts@^6.1.0, next@16.4.5, react@19.3.0, react-dom@19.3.0, @types/react-dom@^19, engines, node (+7 more)

### Community 83 - "eslint.config.mjs"
Cohesion: 0.33
Nodes (5): eslintConfig, eslint@^9.39.5, eslint-config-next@16.4.5, eslint, eslint-config-next

### Community 84 - "check-notifications.sh"
Cohesion: 0.28
Nodes (13): addressed(), as(), code(), fail(), mail(), move(), put(), check-notifications.sh script (+5 more)

### Community 85 - "infrawatch_demo_app/main.py"
Cohesion: 0.19
Nodes (13): checkout(), CheckoutResponse, create_app(), health(), post_checkout(), start_fault(), stop_fault(), FaultResponse (+5 more)

### Community 86 - "next"
Cohesion: 0.18
Nodes (12): nextConfig, jetbrains, manrope, metadata, RootLayout(), silkscreen, CurrentNav(), LINKS (+4 more)

### Community 87 - "getJson"
Cohesion: 0.06
Nodes (55): AccessRequestsPage(), Decision(), approve(), reject(), Pending, ROLES, AlertRulesPage(), condition() (+47 more)

### Community 88 - "check-escalation.sh"
Cohesion: 0.40
Nodes (8): as(), backdate(), escalations(), fail(), raise(), check-escalation.sh script, sql(), token()

### Community 89 - "check-alerts.sh"
Cohesion: 0.44
Nodes (7): cleanup(), fail(), fault(), check-alerts.sh script, sql(), token(), wait_for()

### Community 90 - "record"
Cohesion: 0.15
Nodes (12): require(), check(), AccessRequestIn, ApprovalIn, approve_request(), create_user(), _create_user(), pending_requests() (+4 more)

### Community 91 - "typing"
Cohesion: 0.11
Nodes (8): deliver(), message(), retry_delay(), smtp_sender(), row(), test_no_cc_header_when_nobody_is_on_call(), test_retries_back_off_from_thirty_seconds_to_an_hour(), test_the_message_carries_group_to_on_call_cc_and_a_stable_id()

### Community 92 - "check-hosts.sh"
Cohesion: 0.36
Nodes (6): fail(), hosts(), check-hosts.sh script, status_of(), token(), wait_for()

### Community 94 - "search.tsx"
Cohesion: 0.21
Nodes (11): SortableHead(), TracesPage(), COLUMNS, SEARCHED, replace, TraceSearch(), search(), names (+3 more)

### Community 95 - "sqlalchemy"
Cohesion: 0.17
Nodes (5): upgrade(), upgrade(), upgrade(), upgrade(), upgrade()

### Community 96 - "check-alert-baseline.sh"
Cohesion: 0.70
Nodes (4): cleanup(), fail(), check-alert-baseline.sh script, sql()

### Community 97 - "check-dashboard.sh"
Cohesion: 0.26
Nodes (7): as(), cleanup(), fail(), panel(), reply(), check-dashboard.sh script, token()

### Community 98 - "check-attachments.sh"
Cohesion: 0.35
Nodes (9): ago(), as(), attachments(), code(), expect(), fail(), check-attachments.sh script, token() (+1 more)

### Community 99 - "hooks.py"
Cohesion: 0.12
Nodes (10): deliver(), describe(), enqueue(), http_post(), queue_alert(), rule(), sink(), test_a_post_sends_the_payload_and_a_failure_answer_raises() (+2 more)

### Community 100 - "check-live.py"
Cohesion: 0.25
Nodes (7): call(), fail(), main(), change(), receive(), token(), watch()

### Community 101 - "dashboard.tsx"
Cohesion: 0.12
Nodes (26): DashboardView(), addPanel(), duplicate(), exportFile(), save(), Draft, Editing, DashboardPage() (+18 more)

### Community 102 - "ADR 0008: Job queue and transactional outbox in PostgreSQL"
Cohesion: 0.16
Nodes (12): infrawatch-worker package, Outbox idempotency key, ADR 0008: Job queue and transactional outbox in PostgreSQL, Scheduled periodic tasks, SELECT FOR UPDATE SKIP LOCKED job claim, InfraWatch incident ticketing as system of record, Optional ServiceNow Table API synchronisation, ADR 0013: Standalone ticketing with optional ServiceNow sync (+4 more)

### Community 103 - "runbook.tsx"
Cohesion: 0.15
Nodes (18): Done, ReviewForm(), review(), RunbookForm(), submit(), RunbookPanel(), TEXT_FIELDS, VersionView() (+10 more)

### Community 104 - "migrate"
Cohesion: 0.29
Nodes (7): condition, db, command, depends_on, image, restart, migrate

### Community 105 - "time-picker.tsx"
Cohesion: 0.22
Nodes (14): Changes, PickerProps, RangeForm(), namedRange(), RANGES, readWindow(), REFRESHES, refreshMs() (+6 more)

### Community 106 - "vitest"
Cohesion: 0.07
Nodes (23): auto, errors, proposal, payments, prod, slack, cpu, push (+15 more)

### Community 107 - "check-runbooks.sh"
Cohesion: 0.31
Nodes (11): as(), code(), expect(), fail(), move(), raise(), resolve(), review() (+3 more)

### Community 109 - "check-query.sh"
Cohesion: 0.43
Nodes (4): fail(), py(), query(), check-query.sh script

### Community 110 - "AI layer design (section 6.7)"
Cohesion: 0.50
Nodes (3): AI layer two-tier design, AI layer design (section 6.7), AI layer (retrieval + reasoning)

### Community 111 - "apm.py"
Cohesion: 0.14
Nodes (16): apdex(), build_map(), Cell, Edge, Figures, figures(), Node, _range() (+8 more)

### Community 113 - "check-otlp.sh"
Cohesion: 0.39
Nodes (5): fail(), gauge(), post(), check-otlp.sh script, sql()

### Community 114 - "live.ts"
Cohesion: 0.14
Nodes (13): LoginPage(), submit(), ALL, backoff(), OUTAGE, RESTORED, FakeSocket, session (+5 more)

### Community 115 - "sqlalchemy_dialects"
Cohesion: 0.20
Nodes (3): upgrade(), upgrade(), upgrade()

### Community 117 - "0018-otlp-ingest-and-label-model.md"
Cohesion: 0.17
Nodes (10): ADR 0014: Defer full dashboard builder to Phase 3, Prebuilt health dashboard per service (Phase 1), 0019. Rollups, retention and query sources, Consequences, Context, Decision, 0021. Shared dashboards built from explorer queries, Consequences (+2 more)

### Community 119 - "test_agent_entrypoint.py"
Cohesion: 0.10
Nodes (10): HealthHandler, main(), post(), stop_process(), base_url(), HealthHandler, main(), periodic() (+2 more)

### Community 120 - "check-channels.sh"
Cohesion: 0.35
Nodes (8): add(), cleanup(), fail(), rule(), check-channels.sh script, sql(), token(), wait_for_post()

### Community 121 - "drafts.py"
Cohesion: 0.15
Nodes (20): AlertingSettings, AlertRule, AlertRuleIn, decide_proposal(), dismiss_draft(), Draft, DraftRaiseIn, get_settings() (+12 more)

### Community 123 - "vitest.config.mts"
Cohesion: 0.40
Nodes (4): vite-tsconfig-paths@^6.1.1, @vitejs/plugin-react@^6.2.1, vite-tsconfig-paths, @vitejs/plugin-react

### Community 126 - "healthcheck"
Cohesion: 0.40
Nodes (5): healthcheck, hostname, image, volumes, agent-2

### Community 128 - "runbooks.py"
Cohesion: 0.14
Nodes (15): get_runbook(), _latest(), Review, review_runbook(), ReviewIn, RunbookIn, RunbookOut, search_runbooks() (+7 more)

### Community 136 - "test_logs.py"
Cohesion: 0.20
Nodes (7): parse_cursor(), test_a_cursor_needs_a_zoned_time_and_a_line_id(), test_a_cursor_reads_back_the_line_it_names(), test_about_sixty_bars_in_whole_seconds(), test_filters_refuse_a_backwards_range_and_a_malformed_match(), test_a_log_line_names_its_trace_in_otlp_hex(), test_a_range_ends_now_unless_given_and_spans_at_most_the_week_kept()

### Community 137 - "live.py"
Cohesion: 0.16
Nodes (5): Hub, create_app(), health(), HealthResponse, lifespan()

### Community 138 - "query_metrics"
Cohesion: 0.16
Nodes (6): filters(), matches(), query_labels(), query_metrics(), refuse(), test_filters_parse_as_labels_to_contain()

### Community 139 - "infrawatch_demo_app/telemetry.py"
Cohesion: 0.16
Nodes (11): _attrs(), Checkout, new_ids(), now(), resource_spans(), trace_spans(), span(), checkout() (+3 more)

### Community 140 - "alerts.py"
Cohesion: 0.29
Nodes (6): _absent(), evaluate(), _fire(), _live_series(), _samples(), _watch_unruled()

### Community 141 - "service-map.tsx"
Cohesion: 0.30
Nodes (8): ServiceMapPage(), ServiceMapView(), ServicesPage(), ServicesView(), bounds(), TimePicker(), useSearch(), useWindow()

### Community 145 - "trace.tsx"
Cohesion: 0.24
Nodes (8): TracePage(), SpanRow(), TraceView(), Placed, Span, Trace, TraceSummary, waterfall()

### Community 146 - "get_trace"
Cohesion: 0.17
Nodes (6): get_trace(), search_traces(), Span, Trace, TraceSummary, window()

### Community 148 - "useUserInvalid"
Cohesion: 0.26
Nodes (11): DashboardsPage(), add(), create(), importFile(), imported(), Summary, linkError(), pageAnnouncer() (+3 more)

### Community 149 - "typing"
Cohesion: 0.14
Nodes (9): allowed_origins(), Client, _close(), gateway(), _send(), _subscribe(), Subscription, main() (+1 more)

### Community 150 - "0018_rollup_seen.py"
Cohesion: 0.60
Nodes (3): downgrade(), rollups(), upgrade()

### Community 151 - "json"
Cohesion: 0.17
Nodes (6): test_collector_reports_whole_host_and_labelled_per_disk_readings(), test_health_reports_ok(), test_unknown_path_is_not_found(), main(), test_health_reports_ok(), test_unknown_path_is_not_found()

### Community 152 - "logs/page.test.tsx"
Cohesion: 0.25
Nodes (3): search(), facets, replace

### Community 153 - "storage.py"
Cohesion: 0.26
Nodes (5): _bucket(), _client(), _get(), put(), _put()

### Community 156 - "Phase 1 implementation plan"
Cohesion: 0.20
Nodes (9): Next.js agent rules (AGENTS.md), InfraWatch web application (Next.js), Simple panel builder with persistent layout, 0017. Object storage with RustFS, Consequences, Context, Decision, Phase 1 implementation plan (+1 more)

### Community 157 - "0018-otlp-ingest-and-label-model.md"
Cohesion: 0.20
Nodes (8): 0018. OpenTelemetry ingest and the label model, Consequences, Context, Decision, 0022. Traces and APM read straight from raw spans, Consequences, Context, Decision

### Community 158 - "Incident lifecycle states and transitions (section 6.4)"
Cohesion: 0.22
Nodes (8): Incident lifecycle and transitions, Runbook process and controlled taxonomy, Controlled root cause taxonomy (seven categories), Incident lifecycle states and transitions (section 6.4), Runbook form fields and process (section 6.6), Seven-state incident lifecycle, Structured runbook mandatory fields, Severity and SLA defaults (P1-P4)

### Community 159 - "test_demo_app_faults.py"
Cohesion: 0.13
Nodes (7): FaultActiveError, Faults, summarise(), test_cpu_spike_starts_burners_and_stop_ends_them(), test_only_one_fault_runs_at_a_time_and_it_expires(), test_summarise_of_an_empty_window_has_no_latency(), test_summarise_reports_rate_errors_and_p95()

### Community 160 - "check-logs.sh"
Cohesion: 0.33
Nodes (6): cursor(), fail(), get(), send(), check-logs.sh script, token()

### Community 161 - "json"
Cohesion: 0.21
Nodes (7): bounded(), series_attrs(), store_logs(), store_samples(), touch_host(), test_a_series_is_labelled_with_its_host_but_not_the_rest_of_the_resource(), test_attributes_are_bounded_before_storage()

### Community 163 - "sniff"
Cohesion: 0.36
Nodes (3): sniff(), test_allowed_files_are_recognised_by_their_bytes(), test_everything_else_is_refused()

### Community 164 - "sqlalchemy_ext_asyncio"
Cohesion: 0.14
Nodes (5): main(), run_migrations(), _rotations(), sweep(), publish()

### Community 165 - "check-traces.sh"
Cohesion: 0.46
Nodes (7): fail(), fault(), first_trace(), get(), check-traces.sh script, since(), token()

### Community 166 - "app/page.tsx"
Cohesion: 0.38
Nodes (4): HomePage(), Links(), OBSERVABILITY, TICKETING

## Knowledge Gaps
- **59 isolated node(s):** `infrawatch-api`, `infrawatch-worker`, `infrawatch-agent`, `infrawatch-demo-app`, `infrawatch-workspace` (+54 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 754 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **59 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `react` connect `incident.tsx` to `drafts/page.tsx`, `dashboard.tsx`, `runbook.tsx`, `logs/explorer.tsx`, `time-picker.tsx`, `react`, `service-map.tsx`, `trace.tsx`, `package.json`, `live.ts`, `useUserInvalid`, `hosts.ts`, `explorer.tsx`, `getJson`, `next`, `oncall/page.tsx`, `search.tsx`?**
  _High betweenness centrality (0.015) - this node is a cross-community bridge._
- **What connects `infrawatch-api`, `infrawatch-worker`, `infrawatch-agent` to the rest of the system?**
  _59 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `devDependencies` be split into smaller, more focused modules?**
  _Cohesion score 0.125 - nodes in this community are weakly interconnected._
- **Why does `record()` connect `record` to `runbooks.py`, `incidents.py`, `auth.py`, `attachments.py`, `channels.py`, `dashboards.py`, `change_status`, `hosts.py`, `json`, `drafts.py`, `infrawatch_api/oncall.py`?**
  _High betweenness centrality (0.013) - this node is a cross-community bridge._
- **Should `InfraWatch 2.0 README overview` be split into smaller, more focused modules?**
  _Cohesion score 0.08923076923076922 - nodes in this community are weakly interconnected._
- **Why does `vitest` connect `vitest` to `devDependencies`, `service-map.tsx`, `trace.tsx`, `useUserInvalid`, `logs/page.test.tsx`, `app/page.tsx`, `oncall/page.tsx`, `explorer.tsx`, `hosts.ts`, `incident.tsx`, `drafts/page.tsx`, `logs/explorer.tsx`, `react`, `package.json`, `getJson`, `search.tsx`, `dashboard.tsx`, `runbook.tsx`, `time-picker.tsx`, `live.ts`, `vitest.config.mts`?**
  _High betweenness centrality (0.009) - this node is a cross-community bridge._
- **Should `incidents.py` be split into smaller, more focused modules?**
  _Cohesion score 0.11491935483870967 - nodes in this community are weakly interconnected._