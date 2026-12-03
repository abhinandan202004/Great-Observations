# Graph Report - Great-Observations  (2026-12-04)

## Corpus Check
- 256 files · ~107,237 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 21 file(s) not represented in the graph (top: (none) 10, .typed 5, .css 2)

## Summary
- 2239 nodes · 5101 edges · 141 communities (97 shown, 44 thin omitted)
- Extraction: 94% EXTRACTED · 6% INFERRED · 0% AMBIGUOUS · INFERRED: 284 edges (avg confidence: 0.92)
- Token cost: 222,340 input · 0 output

## Graph Freshness
- Built from commit: `ad59a5d4`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- devDependencies
- Contributing to InfraWatch
- InfraWatch 2.0 README overview
- HealthHandler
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
- load_roles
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
- alerts.py
- Workspace Root
- init-infrawatch.sh
- infrawatch_api/telemetry.py
- otlp.py
- jobs
- test_ingest_auth.py
- dashboard.tsx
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
- series_attrs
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
- time-picker.tsx
- infrawatch-api FastAPI service
- incidents.py
- infrawatch_worker/escalation.py
- timers
- check-incidents.sh
- scripts
- collector.py
- check-auth.sh
- infrawatch_demo_app/telemetry.py
- dependencies
- eslint.config.mjs
- check-notifications.sh
- alert-rules/page.tsx
- next
- postJson
- check-escalation.sh
- check-alerts.sh
- record
- mail.py
- check-hosts.sh
- sqlalchemy
- api.ts
- _resource
- check-alert-baseline.sh
- check-dashboard.sh
- check-attachments.sh
- seed.py
- check-live.py
- InfraWatch 2.0 specification
- ADR 0008: Job queue and transactional outbox in PostgreSQL
- runbook.tsx
- migrate
- test_seed_data.py
- vitest
- check-runbooks.sh
- require_ingest_key
- check-query.sh
- AI layer design (section 6.7)
- check-otlp.sh
- live.ts
- os
- infrawatch_api/__main__.py
- 0018-otlp-ingest-and-label-model.md
- json
- check-channels.sh
- drafts.py
- vitest.config.mts
- healthcheck
- runbooks.py

## God Nodes (most connected - your core abstractions)
1. `record()` - 46 edges
2. `getJson()` - 46 edges
3. `Capability` - 39 edges
4. `react` - 36 edges
5. `postJson()` - 32 edges
6. `get()` - 31 edges
7. `vitest` - 27 edges
8. `Role` - 25 edges
9. `current_user_id()` - 25 edges
10. `require()` - 25 edges

## Surprising Connections (you probably didn't know these)
- `test_every_role_has_a_demo_user()` --uses--> `Role`  [INFERRED]
  apps/api/tests/test_seed_data.py → packages/core/src/infrawatch_core/roles.py
- `Compose architecture and principal data entities` --semantically_similar_to--> `Compose architecture and principal data entities (section 7)`  [INFERRED] [semantically similar]
  context.md → docs/specification.html
- `Full agreed decision register` --semantically_similar_to--> `Specification decision register`  [INFERRED] [semantically similar]
  context.md → docs/specification.html
- `Incident lifecycle and transitions` --semantically_similar_to--> `Incident lifecycle states and transitions (section 6.4)`  [INFERRED] [semantically similar]
  context.md → docs/specification.html
- `Role/capability permission matrix` --semantically_similar_to--> `Eight roles and permission matrix`  [INFERRED] [semantically similar]
  context.md → docs/specification.html

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **InfraWatch authentication credential stack** — docs_adr_0011_argon2id, docs_adr_0011_access_jwt, docs_adr_0011_refresh_token, docs_adr_0011_per_agent_api_key, docs_adr_0011_hmac_sha256 [EXTRACTED 1.00]
- **GitHub Actions CI job set** — docs_adr_0016_github_actions_workflow, docs_adr_0016_ci_passed_job, docs_adr_0016_python_dockerfile, docs_adr_0016_gitleaks_scan, docs_adr_0016_branch_protection [EXTRACTED 1.00]
- **Broker-free PostgreSQL-centric infrastructure (queue + outbox + fan-out)** — docs_adr_0008_outbox_table, docs_adr_0008_select_for_update_skip_locked, docs_adr_0010_listen_notify, docs_adr_0010_incident_event_log [EXTRACTED 1.00]
- **Server-side enforcement, degrade gracefully, configuration over code, reproducibility** — readme_architecture, context_design_principles, docs_specification_architecture [INFERRED 0.85]
- **Four-stage flow across all specification documents** — readme_four_stage_flow, context_four_stage_flow, docs_specification_overview [INFERRED 0.85]
- **Three-phase delivery roadmap P1/P2/P3** — readme_roadmap, context_phasing, docs_specification_phasing, docs_phase_1_plan_scope [INFERRED 0.85]

## Communities (141 total, 44 thin omitted)

### Community 0 - "devDependencies"
Cohesion: 0.11
Nodes (22): devDependencies, jsdom@^29.1.1, @testing-library/dom@^10.4.2, @types/node@^22.20.5, @types/react@^19, @types/react-dom@^19, typescript@^5, vitest@^5.1.0 (+14 more)

### Community 1 - "Contributing to InfraWatch"
Cohesion: 0.25
Nodes (9): Protect main branch ruleset (ci-passed check), Container image builds for api/worker/agent/demo/web, Contributing to InfraWatch, Development prerequisites (uv, Node 22, Docker 27, Git), Working practices (branches, commits, server-side enforcement), M0 Repository foundation and CI, M10 Phase 1 hardening and release, Gate G10 The demonstration (3 checks) (+1 more)

### Community 2 - "InfraWatch 2.0 README overview"
Cohesion: 0.09
Nodes (24): Compose architecture and principal data entities, Full agreed decision register, Four-stage flow original description, Incident lifecycle and transitions, Phasing P1/P2/P3 and acceptance checks, Runbook process and controlled taxonomy, Compose architecture and principal data entities (section 7), Controlled root cause taxonomy (seven categories) (+16 more)

### Community 4 - "ADR 0011: Authentication and tokens"
Cohesion: 0.18
Nodes (12): infrawatch-agent package, Short-lived access JWT (15 min), Argon2id password hashing, ADR 0011: Authentication and tokens, HMAC-SHA256 webhook signatures, Per-agent API key, Rotating revocable refresh token, Delivery retry with exponential backoff (1-60s, jitter) (+4 more)

### Community 5 - "TypeScript Compiler Options"
Cohesion: 0.11
Nodes (18): compilerOptions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib, module (+10 more)

### Community 6 - "auth.py"
Cohesion: 0.05
Nodes (32): check_password(), _hash_refresh(), issue_access_token(), login(), LoginRequest, logout(), Me, me() (+24 more)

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
Cohesion: 0.08
Nodes (22): _add(), attach_file(), attach_logs(), attach_note(), attach_snapshot(), Attachment, download_file(), list_attachments() (+14 more)

### Community 11 - "Workflow Permissions"
Cohesion: 0.29
Nodes (7): secrets, permissions, contents, pull-requests, name, permissions, runs-on

### Community 12 - "compose.yaml"
Cohesion: 0.11
Nodes (17): name, volumes, agent-2-buffer, agent-3-buffer, agent-buffer, db-data, objectstore-data, x-api-build (+9 more)

### Community 13 - "query.py"
Cohesion: 0.06
Nodes (26): test_unknown_path_is_not_found(), matches(), plan(), query_labels(), query_metrics(), QuerySeries, refuse(), statement() (+18 more)

### Community 14 - "ci.yml"
Cohesion: 0.20
Nodes (9): concurrency, cancel-in-progress, group, name, on, pull_request, push, branches (+1 more)

### Community 15 - "CI Web Job"
Cohesion: 0.29
Nodes (7): run, web, working-directory, defaults, name, runs-on, steps

### Community 16 - "infrawatch_agent/__main__.py"
Cohesion: 0.09
Nodes (25): Buffer, Sample, Collector, backoff_delay(), collect_forever(), deliver_forever(), flush(), main() (+17 more)

### Community 17 - "load_roles"
Cohesion: 0.15
Nodes (20): load_roles(), current_user_id(), publish(), add_checklist_item(), add_team(), assign(), change_severity(), change_status() (+12 more)

### Community 18 - "check-anomaly.sh"
Cohesion: 0.38
Nodes (10): auto(), cleanup(), code(), fail(), fault(), propose(), check-anomaly.sh script, sql() (+2 more)

### Community 19 - "steps"
Cohesion: 0.22
Nodes (10): steps, E2E_BASE_URL, GITHUB_TOKEN, GITLEAKS_ENABLE_COMMENTS, RESULTS, steps, env, if (+2 more)

### Community 20 - "hosts.py"
Cohesion: 0.08
Nodes (25): get_host_health(), HealthLimit, HealthSettings, host_detail(), HostAlert, HostDetail, HostSummary, _latest() (+17 more)

### Community 21 - "Alerting Milestones"
Cohesion: 0.67
Nodes (3): M5 Static alerts and drafts, M9 Anomaly detection and dashboards, Gate G2 Dashboards and alerting (6 checks)

### Community 27 - "API-Core Dependency"
Cohesion: 0.67
Nodes (3): infrawatch-api, infrawatch-core, infrawatch-worker

### Community 40 - "alerts.py"
Cohesion: 0.06
Nodes (42): _absent(), evaluate(), _fire(), _live_series(), _samples(), _watch_unruled(), breaches(), Comparator (+34 more)

### Community 43 - "infrawatch_api/telemetry.py"
Cohesion: 0.16
Nodes (15): change_markers(), ChangeEvent, ChangeMarker, ingest_change(), ingest_logs(), ingest_metrics(), IngestResult, LogBatch (+7 more)

### Community 44 - "otlp.py"
Cohesion: 0.16
Nodes (8): _body(), _decode(), log_level(), otlp_logs(), otlp_metrics(), otlp_traces(), _reply(), _time()

### Community 45 - "jobs"
Cohesion: 0.29
Nodes (7): name, runs-on, jobs, compose-smoke, python, name, runs-on

### Community 46 - "test_ingest_auth.py"
Cohesion: 0.11
Nodes (12): app(), client(), signed(), test_change_webhook_rejects_a_bad_signature(), test_change_webhook_rejects_a_body_changed_after_signing(), test_change_webhook_rejects_everything_when_no_secret_is_configured(), test_change_webhook_validates_a_correctly_signed_body(), test_ingest_rejects_everything_when_no_keys_are_configured() (+4 more)

### Community 47 - "dashboard.tsx"
Cohesion: 0.12
Nodes (28): DashboardView(), addPanel(), duplicate(), exportFile(), save(), Draft, Editing, DashboardPage() (+20 more)

### Community 48 - "channels.py"
Cohesion: 0.10
Nodes (23): add_channel(), change_channel(), Channel, ChannelChange, ChannelIn, _check_url(), delete_channel(), list_channels() (+15 more)

### Community 49 - "dashboards.py"
Cohesion: 0.09
Nodes (25): create_dashboard(), Dashboard, DashboardIn, delete_dashboard(), _editable(), get_dashboard(), list_dashboards(), _load() (+17 more)

### Community 50 - "stack.ts"
Cohesion: 0.16
Nodes (10): compose(), composeCommand(), email(), Message, PASSWORD, ROOT, signedIn(), sql() (+2 more)

### Community 51 - "migrate"
Cohesion: 0.12
Nodes (17): environment, ALERT_EVAL_SECONDS, DATABASE_URL, DEMO_USER_PASSWORD, INGEST_API_KEYS, JWT_SECRET, MAIL_FROM, S3_ACCESS_KEY (+9 more)

### Community 52 - "oncall/page.tsx"
Cohesion: 0.18
Nodes (12): shift(), OnCallPage(), TeamRotation(), shift(), asha, ben, Undelivered(), Team (+4 more)

### Community 53 - "Architecture decision records index"
Cohesion: 0.12
Nodes (16): Audit immutability and non-functional requirements, Python CI checks (ruff, mypy, pytest), Web CI checks (npm lint, typecheck, test), Transactional audit entry (actor, action, before/after), Audit table UPDATE/DELETE-rejecting trigger, ADR 0012: Immutable audit log, 0017. Object storage with RustFS, Consequences (+8 more)

### Community 54 - "explorer.tsx"
Cohesion: 0.10
Nodes (38): Change, chartOption(), Inks, Kind, Plotted, SeriesChart(), inks, CHARTS (+30 more)

### Community 55 - "hosts.ts"
Cohesion: 0.11
Nodes (30): Chart(), Host(), key(), latest(), RANGES, HostPage(), COLUMNS, hostPath() (+22 more)

### Community 56 - "incident.tsx"
Cohesion: 0.10
Nodes (24): nextConfig, Clock(), Act, Incident(), StatusBar(), Task(), summary, timer (+16 more)

### Community 57 - "Gate G3 Incident lifecycle (9 checks)"
Cohesion: 0.17
Nodes (12): Items resolved on 2026-11-09 (G6.3 target, G9.1 coverage, demo teams, agent, WebSocket), Python collector agent SQLite buffer and retry policy, Decisions confirmed on 2026-11-09, M3 Identity, RBAC and audit foundation, M4 Incident lifecycle core, M6 Attachments, notifications and on-call, M8 Live updates and thin-slice end-to-end test, WebSocket sequence numbers, replay and back-pressure policy (+4 more)

### Community 58 - "Status"
Cohesion: 0.20
Nodes (5): classify(), Move, Status, TransitionError, test_every_pair_matches_the_lifecycle_table()

### Community 60 - "series_attrs"
Cohesion: 0.21
Nodes (7): bounded(), series_attrs(), store_logs(), store_samples(), touch_host(), test_a_series_is_labelled_with_its_host_but_not_the_rest_of_the_resource(), test_attributes_are_bounded_before_storage()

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
Cohesion: 0.25
Nodes (12): Point, AlertFigure(), PointsFigure(), DraftCard(), raise(), send(), DraftsPage(), describe() (+4 more)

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

### Community 72 - "time-picker.tsx"
Cohesion: 0.21
Nodes (14): Changes, PickerProps, RangeForm(), useWindow(), namedRange(), RANGES, readWindow(), REFRESHES (+6 more)

### Community 73 - "infrawatch-api FastAPI service"
Cohesion: 0.19
Nodes (13): infrawatch-api FastAPI service, infrawatch-demo-app, infrawatch-worker package, Permission policy in infrawatch-core, Branch protection on main, ci-passed aggregate status check, ADR 0016: Continuous integration and container builds, GitHub Actions ci.yml workflow (+5 more)

### Community 74 - "incidents.py"
Cohesion: 0.09
Nodes (25): AssigneeIn, CheckIn, ChecklistItem, ChecklistItemIn, EscalationRecord, FiredAlert, list_incidents(), list_sla_policies() (+17 more)

### Community 75 - "infrawatch_worker/escalation.py"
Cohesion: 0.24
Nodes (3): _rotations(), sweep(), publish()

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
Cohesion: 0.18
Nodes (5): host_name(), inventory(), label(), mountpoints(), test_inventory_names_the_host_after_otel_conventions()

### Community 81 - "infrawatch_demo_app/telemetry.py"
Cohesion: 0.06
Nodes (27): FaultActiveError, Faults, checkout(), CheckoutResponse, create_app(), health(), post_checkout(), start_fault() (+19 more)

### Community 82 - "dependencies"
Cohesion: 0.29
Nodes (7): dependencies, echarts@^6.1.0, next@16.4.5, react@19.3.0, react-dom@19.3.0, echarts, react-dom

### Community 83 - "eslint.config.mjs"
Cohesion: 0.33
Nodes (5): eslintConfig, eslint@^9.39.5, eslint-config-next@16.4.5, eslint, eslint-config-next

### Community 84 - "check-notifications.sh"
Cohesion: 0.28
Nodes (13): addressed(), as(), code(), fail(), mail(), move(), put(), check-notifications.sh script (+5 more)

### Community 85 - "alert-rules/page.tsx"
Cohesion: 0.20
Nodes (8): AlertRulesPage(), condition(), Proposal, Rule, Settings, auto, errors, proposal

### Community 86 - "next"
Cohesion: 0.23
Nodes (10): jetbrains, manrope, metadata, RootLayout(), silkscreen, CurrentNav(), LINKS, NavLinks() (+2 more)

### Community 87 - "postJson"
Cohesion: 0.10
Nodes (32): AccessRequestsPage(), Decision(), approve(), reject(), Pending, ROLES, Added, Attachments() (+24 more)

### Community 88 - "check-escalation.sh"
Cohesion: 0.40
Nodes (8): as(), backdate(), escalations(), fail(), raise(), check-escalation.sh script, sql(), token()

### Community 89 - "check-alerts.sh"
Cohesion: 0.44
Nodes (7): cleanup(), fail(), fault(), check-alerts.sh script, sql(), token(), wait_for()

### Community 90 - "record"
Cohesion: 0.15
Nodes (12): require(), check(), AccessRequestIn, ApprovalIn, approve_request(), create_user(), _create_user(), pending_requests() (+4 more)

### Community 91 - "mail.py"
Cohesion: 0.06
Nodes (15): main(), run_migrations(), deliver(), http_post(), deliver(), message(), retry_delay(), smtp_sender() (+7 more)

### Community 92 - "check-hosts.sh"
Cohesion: 0.36
Nodes (6): fail(), hosts(), check-hosts.sh script, status_of(), token(), wait_for()

### Community 93 - "sqlalchemy"
Cohesion: 0.05
Nodes (19): upgrade(), upgrade(), upgrade(), upgrade(), upgrade(), upgrade(), upgrade(), upgrade() (+11 more)

### Community 94 - "api.ts"
Cohesion: 0.10
Nodes (32): Channel, ChannelsPage(), act(), add(), HINTS, Kind, KINDS, Status() (+24 more)

### Community 95 - "_resource"
Cohesion: 0.24
Nodes (5): _attrs(), _hex_to_base64(), _native(), _resource(), test_json_trace_ids_are_read_as_hex_as_the_otlp_spec_says()

### Community 96 - "check-alert-baseline.sh"
Cohesion: 0.70
Nodes (4): cleanup(), fail(), check-alert-baseline.sh script, sql()

### Community 97 - "check-dashboard.sh"
Cohesion: 0.27
Nodes (6): as(), cleanup(), fail(), panel(), check-dashboard.sh script, token()

### Community 98 - "check-attachments.sh"
Cohesion: 0.35
Nodes (9): ago(), as(), attachments(), code(), expect(), fail(), check-attachments.sh script, token() (+1 more)

### Community 99 - "seed.py"
Cohesion: 0.33
Nodes (6): hash_password(), DemoRule, DemoService, DemoUser, main(), seed()

### Community 100 - "check-live.py"
Cohesion: 0.23
Nodes (7): call(), fail(), main(), change(), receive(), token(), watch()

### Community 101 - "InfraWatch 2.0 specification"
Cohesion: 0.25
Nodes (7): InfraWatch 2.0 project context, Role/capability permission matrix, Business case (problem, value, portfolio), InfraWatch 2.0 specification, Eight roles and permission matrix, In scope and out of scope (initial release), Eight roles (Prod Support, Developer, SRE, Admin, Incident Cmdr, Comms, Viewer, Stakeholder)

### Community 102 - "ADR 0008: Job queue and transactional outbox in PostgreSQL"
Cohesion: 0.18
Nodes (11): Outbox idempotency key, ADR 0008: Job queue and transactional outbox in PostgreSQL, Scheduled periodic tasks, SELECT FOR UPDATE SKIP LOCKED job claim, InfraWatch incident ticketing as system of record, Optional ServiceNow Table API synchronisation, ADR 0013: Standalone ticketing with optional ServiceNow sync, 0020. Chat notifications through the outbox (+3 more)

### Community 103 - "runbook.tsx"
Cohesion: 0.17
Nodes (16): Done, RunbookForm(), RunbookPanel(), TEXT_FIELDS, VersionView(), RaiseIncidentPage(), RunbooksPage(), getJson() (+8 more)

### Community 104 - "migrate"
Cohesion: 0.29
Nodes (7): condition, db, command, depends_on, image, restart, migrate

### Community 106 - "vitest"
Cohesion: 0.07
Nodes (23): @testing-library/react@^16.3.3, payments, prod, slack, cpu, push, replace, series (+15 more)

### Community 107 - "check-runbooks.sh"
Cohesion: 0.31
Nodes (11): as(), code(), expect(), fail(), move(), raise(), resolve(), review() (+3 more)

### Community 109 - "check-query.sh"
Cohesion: 0.43
Nodes (4): fail(), py(), query(), check-query.sh script

### Community 110 - "AI layer design (section 6.7)"
Cohesion: 0.50
Nodes (3): AI layer two-tier design, AI layer design (section 6.7), AI layer (retrieval + reasoning)

### Community 113 - "check-otlp.sh"
Cohesion: 0.39
Nodes (5): fail(), gauge(), post(), check-otlp.sh script, sql()

### Community 114 - "live.ts"
Cohesion: 0.15
Nodes (13): LoginPage(), submit(), ALL, backoff(), OUTAGE, RESTORED, FakeSocket, session (+5 more)

### Community 116 - "infrawatch_api/__main__.py"
Cohesion: 0.24
Nodes (3): main(), _NoHealthFilter, main()

### Community 117 - "0018-otlp-ingest-and-label-model.md"
Cohesion: 0.10
Nodes (17): Next.js agent rules (AGENTS.md), InfraWatch web application (Next.js), ADR 0014: Defer full dashboard builder to Phase 3, Prebuilt health dashboard per service (Phase 1), Simple panel builder with persistent layout, 0018. OpenTelemetry ingest and the label model, Consequences, Context (+9 more)

### Community 119 - "json"
Cohesion: 0.10
Nodes (12): base_url(), test_health_reports_ok(), describe(), enqueue(), queue_alert(), rule(), sink(), test_a_post_sends_the_payload_and_a_failure_answer_raises() (+4 more)

### Community 120 - "check-channels.sh"
Cohesion: 0.35
Nodes (8): add(), cleanup(), fail(), rule(), check-channels.sh script, sql(), token(), wait_for_post()

### Community 121 - "drafts.py"
Cohesion: 0.15
Nodes (19): AlertingSettings, AlertRule, AlertRuleIn, decide_proposal(), dismiss_draft(), Draft, DraftRaiseIn, get_settings() (+11 more)

### Community 123 - "vitest.config.mts"
Cohesion: 0.40
Nodes (4): vite-tsconfig-paths@^6.1.1, @vitejs/plugin-react@^6.2.1, vite-tsconfig-paths, @vitejs/plugin-react

### Community 126 - "healthcheck"
Cohesion: 0.40
Nodes (5): healthcheck, hostname, image, volumes, agent-2

### Community 128 - "runbooks.py"
Cohesion: 0.14
Nodes (15): get_runbook(), _latest(), Review, review_runbook(), ReviewIn, RunbookIn, RunbookOut, search_runbooks() (+7 more)

## Knowledge Gaps
- **59 isolated node(s):** `infrawatch-api`, `infrawatch-worker`, `infrawatch-agent`, `infrawatch-demo-app`, `infrawatch-workspace` (+54 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 697 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **44 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `record()` connect `record` to `runbooks.py`, `auth.py`, `attachments.py`, `incidents.py`, `channels.py`, `dashboards.py`, `load_roles`, `hosts.py`, `json`, `drafts.py`, `infrawatch_api/oncall.py`?**
  _High betweenness centrality (0.017) - this node is a cross-community bridge._
- **What connects `infrawatch-api`, `infrawatch-worker`, `infrawatch-agent` to the rest of the system?**
  _59 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `devDependencies` be split into smaller, more focused modules?**
  _Cohesion score 0.11 - nodes in this community are weakly interconnected._
- **Why does `attach_file()` connect `attachments.py` to `load_roles`, `query.py`?**
  _High betweenness centrality (0.012) - this node is a cross-community bridge._
- **Should `InfraWatch 2.0 README overview` be split into smaller, more focused modules?**
  _Cohesion score 0.08547008547008547 - nodes in this community are weakly interconnected._
- **Why does `host_detail()` connect `hosts.py` to `Capability`, `load_roles`, `dashboards.py`, `json`, `drafts.py`?**
  _High betweenness centrality (0.008) - this node is a cross-community bridge._
- **Should `TypeScript Compiler Options` be split into smaller, more focused modules?**
  _Cohesion score 0.10526315789473684 - nodes in this community are weakly interconnected._