# Graph Report - Great-Observations  (2026-12-11)

## Corpus Check
- 266 files · ~110,952 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 21 file(s) not represented in the graph (top: (none) 10, .typed 5, .css 2)

## Summary
- 2322 nodes · 5316 edges · 174 communities (119 shown, 55 thin omitted)
- Extraction: 95% EXTRACTED · 5% INFERRED · 0% AMBIGUOUS · INFERRED: 288 edges (avg confidence: 0.92)
- Token cost: 222,340 input · 0 output

## Graph Freshness
- Built from commit: `3ddf530d`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- devDependencies
- Contributing to InfraWatch
- InfraWatch 2.0 README overview
- infrawatch_api/oncall.py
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
- infrawatch_demo_app/main.py
- next
- getJson
- check-escalation.sh
- check-alerts.sh
- record
- typing
- check-hosts.sh
- collections_abc
- sqlalchemy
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
- Comparator
- vitest
- check-runbooks.sh
- require_ingest_key
- check-query.sh
- AI layer design (section 6.7)
- chat.py
- check-otlp.sh
- live.ts
- os
- infrawatch_api/__main__.py
- 0018-otlp-ingest-and-label-model.md
- test_agent_entrypoint.py
- check-channels.sh
- drafts.py
- vitest.config.mts
- healthcheck
- runbooks.py
- live.py
- query_metrics
- infrawatch_worker/__main__.py
- alerting.py
- alerts.py
- test_live.py
- health.py
- sqlalchemy_dialects
- pytest
- hooks.py
- infrawatch_agent/__main__.py
- current_user_id
- storage.py
- test_hooks.py
- test_auth.py
- access.py
- infrawatch_api/main.py
- Faults
- check-logs.sh
- Hub
- metric_points
- sniff
- sqlalchemy_ext_asyncio
- _safe_name
- 0018_rollup_seen.py
- 0012_runbooks.py
- 0015_dashboard_layouts.py
- route.test.ts

## God Nodes (most connected - your core abstractions)
1. `getJson()` - 46 edges
2. `record()` - 46 edges
3. `Capability` - 39 edges
4. `react` - 39 edges
5. `postJson()` - 32 edges
6. `vitest` - 28 edges
7. `require()` - 26 edges
8. `get()` - 26 edges
9. `Role` - 25 edges
10. `current_user_id()` - 25 edges

## Surprising Connections (you probably didn't know these)
- `test_every_role_has_a_demo_user()` --uses--> `Role`  [INFERRED]
  apps/api/tests/test_seed_data.py → packages/core/src/infrawatch_core/roles.py
- `Role/capability permission matrix` --semantically_similar_to--> `Eight roles and permission matrix`  [INFERRED] [semantically similar]
  context.md → docs/specification.html
- `Market positioning and differentiators` --semantically_similar_to--> `Business case (problem, value, portfolio)`  [INFERRED] [semantically similar]
  context.md → docs/specification.html
- `AI layer two-tier design` --semantically_similar_to--> `AI layer design (section 6.7)`  [INFERRED] [semantically similar]
  context.md → docs/specification.html
- `Compose architecture and principal data entities` --semantically_similar_to--> `Compose architecture and principal data entities (section 7)`  [INFERRED] [semantically similar]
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

## Communities (174 total, 55 thin omitted)

### Community 0 - "devDependencies"
Cohesion: 0.12
Nodes (21): devDependencies, jsdom@^29.1.1, @testing-library/dom@^10.4.2, @types/node@^22.20.5, @types/react@^19, @types/react-dom@^19, typescript@^5, vitest@^5.1.0 (+13 more)

### Community 1 - "Contributing to InfraWatch"
Cohesion: 0.25
Nodes (9): Protect main branch ruleset (ci-passed check), Container image builds for api/worker/agent/demo/web, Contributing to InfraWatch, Development prerequisites (uv, Node 22, Docker 27, Git), Working practices (branches, commits, server-side enforcement), M0 Repository foundation and CI, M10 Phase 1 hardening and release, Gate G10 The demonstration (3 checks) (+1 more)

### Community 2 - "InfraWatch 2.0 README overview"
Cohesion: 0.09
Nodes (24): Compose architecture and principal data entities, Full agreed decision register, Four-stage flow original description, Incident lifecycle and transitions, Phasing P1/P2/P3 and acceptance checks, Runbook process and controlled taxonomy, Compose architecture and principal data entities (section 7), Controlled root cause taxonomy (seven categories) (+16 more)

### Community 3 - "infrawatch_api/oncall.py"
Cohesion: 0.16
Nodes (10): list_on_call(), on_call_now(), Person, RotationIn, RotationOut, rotations(), set_rotation(), TeamOnCall (+2 more)

### Community 4 - "ADR 0011: Authentication and tokens"
Cohesion: 0.18
Nodes (12): infrawatch-agent package, Short-lived access JWT (15 min), Argon2id password hashing, ADR 0011: Authentication and tokens, HMAC-SHA256 webhook signatures, Per-agent API key, Rotating revocable refresh token, Delivery retry with exponential backoff (1-60s, jitter) (+4 more)

### Community 5 - "TypeScript Compiler Options"
Cohesion: 0.11
Nodes (18): compilerOptions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib, module (+10 more)

### Community 6 - "auth.py"
Cohesion: 0.21
Nodes (9): _hash_refresh(), login(), LoginRequest, logout(), Me, refresh(), _require_csrf_header(), _start_session() (+1 more)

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
Cohesion: 0.18
Nodes (11): _add(), attach_file(), attach_logs(), attach_note(), attach_snapshot(), Attachment, download_file(), list_attachments() (+3 more)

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
Cohesion: 0.13
Nodes (18): Buffer, Sample, collect_forever(), flush(), CountingCollector, samples(), status_error(), StopReadingsError (+10 more)

### Community 17 - "load_roles"
Cohesion: 0.09
Nodes (41): publish(), add_checklist_item(), add_team(), assign(), AssigneeIn, change_severity(), change_status(), check_item() (+33 more)

### Community 18 - "check-anomaly.sh"
Cohesion: 0.38
Nodes (10): auto(), cleanup(), code(), fail(), fault(), propose(), check-anomaly.sh script, sql() (+2 more)

### Community 19 - "steps"
Cohesion: 0.22
Nodes (10): steps, E2E_BASE_URL, GITHUB_TOKEN, GITLEAKS_ENABLE_COMMENTS, RESULTS, steps, env, if (+2 more)

### Community 20 - "hosts.py"
Cohesion: 0.14
Nodes (17): get_host_health(), HealthLimit, HealthSettings, host_detail(), HostAlert, HostDetail, HostSummary, _latest() (+9 more)

### Community 21 - "Alerting Milestones"
Cohesion: 0.67
Nodes (3): M5 Static alerts and drafts, M9 Anomaly detection and dashboards, Gate G2 Dashboards and alerting (6 checks)

### Community 27 - "API-Core Dependency"
Cohesion: 0.67
Nodes (3): infrawatch-api, infrawatch-core, infrawatch-worker

### Community 40 - "anomalous_since"
Cohesion: 0.20
Nodes (17): anomalous_since(), Direction, is_anomalous(), robust_z(), end(), series(), test_a_mostly_flat_baseline_falls_back_to_the_mean_deviation(), test_a_perfectly_flat_baseline_flags_any_change() (+9 more)

### Community 43 - "infrawatch_api/telemetry.py"
Cohesion: 0.13
Nodes (18): change_markers(), ChangeEvent, ChangeMarker, ingest_change(), ingest_logs(), ingest_metrics(), IngestResult, LogBatch (+10 more)

### Community 44 - "otlp.py"
Cohesion: 0.14
Nodes (8): _body(), _decode(), log_level(), otlp_logs(), otlp_metrics(), otlp_traces(), _reply(), _time()

### Community 45 - "jobs"
Cohesion: 0.29
Nodes (7): name, runs-on, jobs, compose-smoke, python, name, runs-on

### Community 46 - "test_ingest_auth.py"
Cohesion: 0.21
Nodes (12): app(), client(), signed(), test_change_webhook_rejects_a_bad_signature(), test_change_webhook_rejects_a_body_changed_after_signing(), test_change_webhook_rejects_everything_when_no_secret_is_configured(), test_change_webhook_validates_a_correctly_signed_body(), test_ingest_rejects_everything_when_no_keys_are_configured() (+4 more)

### Community 47 - "logs.py"
Cohesion: 0.14
Nodes (10): Count, Facets, Filters, log_facets(), log_histogram(), search_logs(), top(), where() (+2 more)

### Community 48 - "channels.py"
Cohesion: 0.21
Nodes (10): add_channel(), change_channel(), Channel, ChannelChange, ChannelIn, _check_url(), delete_channel(), list_channels() (+2 more)

### Community 49 - "dashboards.py"
Cohesion: 0.09
Nodes (25): create_dashboard(), Dashboard, DashboardIn, delete_dashboard(), _editable(), get_dashboard(), list_dashboards(), _load() (+17 more)

### Community 50 - "stack.ts"
Cohesion: 0.17
Nodes (10): compose(), composeCommand(), email(), Message, PASSWORD, ROOT, signedIn(), sql() (+2 more)

### Community 51 - "migrate"
Cohesion: 0.12
Nodes (17): environment, ALERT_EVAL_SECONDS, DATABASE_URL, DEMO_USER_PASSWORD, INGEST_API_KEYS, JWT_SECRET, MAIL_FROM, S3_ACCESS_KEY (+9 more)

### Community 52 - "oncall/page.tsx"
Cohesion: 0.11
Nodes (23): shift(), DashboardsPage(), add(), create(), importFile(), OnCallPage(), TeamRotation(), shift() (+15 more)

### Community 53 - "Architecture decision records index"
Cohesion: 0.12
Nodes (16): Audit immutability and non-functional requirements, Python CI checks (ruff, mypy, pytest), Web CI checks (npm lint, typecheck, test), Transactional audit entry (actor, action, before/after), Audit table UPDATE/DELETE-rejecting trigger, ADR 0012: Immutable audit log, 0017. Object storage with RustFS, Consequences (+8 more)

### Community 54 - "explorer.tsx"
Cohesion: 0.07
Nodes (58): Kind, DashboardView(), addPanel(), duplicate(), exportFile(), save(), Draft, Editing (+50 more)

### Community 55 - "hosts.ts"
Cohesion: 0.12
Nodes (30): Host(), key(), latest(), RANGES, HostPage(), COLUMNS, hostPath(), InfrastructurePage() (+22 more)

### Community 56 - "incident.tsx"
Cohesion: 0.12
Nodes (22): nextConfig, Clock(), Act, Incident(), StatusBar(), Task(), Work(), IncidentPage() (+14 more)

### Community 57 - "Gate G3 Incident lifecycle (9 checks)"
Cohesion: 0.17
Nodes (12): Items resolved on 2026-11-09 (G6.3 target, G9.1 coverage, demo teams, agent, WebSocket), Python collector agent SQLite buffer and retry policy, Decisions confirmed on 2026-11-09, M3 Identity, RBAC and audit foundation, M4 Incident lifecycle core, M6 Attachments, notifications and on-call, M8 Live updates and thin-slice end-to-end test, WebSocket sequence numbers, replay and back-pressure policy (+4 more)

### Community 58 - "Status"
Cohesion: 0.20
Nodes (5): classify(), Move, Status, TransitionError, test_every_pair_matches_the_lifecycle_table()

### Community 61 - "infrawatch_api/oncall.py"
Cohesion: 0.09
Nodes (25): Escalation, next_escalation(), current_shift(), Rotation, Shift, may_close(), missing(), Runbook (+17 more)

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
Cohesion: 0.15
Nodes (19): Change, Chart(), chartOption(), Inks, Plotted, Point, SeriesChart(), inks (+11 more)

### Community 67 - "Capability"
Cohesion: 0.18
Nodes (21): allows(), Capability, permits(), Relation, Scope, scopes(), Role, test_assignment_needs_a_lead_unless_incident_commander() (+13 more)

### Community 68 - "agent-2"
Cohesion: 0.43
Nodes (8): environment, environment, environment, environment, AGENT_SERVICE, CHANGE_WEBHOOK_SECRET, INGEST_API_KEY, INGEST_URL

### Community 69 - "test_otlp.py"
Cohesion: 0.15
Nodes (9): bounded(), series_attrs(), client(), test_a_series_is_labelled_with_its_host_but_not_the_rest_of_the_resource(), test_attributes_are_bounded_before_storage(), test_log_level_from_severity(), test_otlp_refuses_a_body_that_inflates_past_the_limit(), test_otlp_refuses_other_media_types_and_garbage() (+1 more)

### Community 70 - "environment"
Cohesion: 0.40
Nodes (5): environment, DB_APP_PASSWORD, DB_OWNER_PASSWORD, POSTGRES_INITDB_ARGS, POSTGRES_PASSWORD

### Community 71 - "ADR 0008: Job queue and transactional outbox in PostgreSQL"
Cohesion: 0.29
Nodes (8): Bounded per-connection send queue (100 msgs), 20-second WebSocket heartbeat, Incident event sequence number, WebSocket gateway, ADR 0009: WebSockets for real-time updates, ADR 0010: Event fan-out with LISTEN/NOTIFY, Incident event log, PostgreSQL LISTEN/NOTIFY channel

### Community 72 - "logs/explorer.tsx"
Cohesion: 0.09
Nodes (40): FILTER_NAMES, LogsExplorer(), older(), FacetList(), Group(), Props, LogRow(), LogsPage() (+32 more)

### Community 73 - "infrawatch-api FastAPI service"
Cohesion: 0.19
Nodes (13): infrawatch-api FastAPI service, infrawatch-demo-app, infrawatch-worker package, Permission policy in infrawatch-core, Branch protection on main, ci-passed aggregate status check, ADR 0016: Continuous integration and container builds, GitHub Actions ci.yml workflow (+5 more)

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
Cohesion: 0.17
Nodes (7): Collector, host_name(), inventory(), label(), mountpoints(), test_collector_reports_whole_host_and_labelled_per_disk_readings(), test_inventory_names_the_host_after_otel_conventions()

### Community 81 - "infrawatch_demo_app/telemetry.py"
Cohesion: 0.12
Nodes (10): now(), Reporter, sign(), summarise(), test_flush_signs_changes_and_keeps_data_when_the_api_is_down(), handler(), scenario(), test_request_rate_uses_the_real_window_length() (+2 more)

### Community 82 - "dependencies"
Cohesion: 0.29
Nodes (7): dependencies, echarts@^6.1.0, next@16.4.5, react@19.3.0, react-dom@19.3.0, echarts, react-dom

### Community 83 - "eslint.config.mjs"
Cohesion: 0.33
Nodes (5): eslintConfig, eslint@^9.39.5, eslint-config-next@16.4.5, eslint, eslint-config-next

### Community 84 - "check-notifications.sh"
Cohesion: 0.28
Nodes (13): addressed(), as(), code(), fail(), mail(), move(), put(), check-notifications.sh script (+5 more)

### Community 85 - "infrawatch_demo_app/main.py"
Cohesion: 0.17
Nodes (13): checkout(), CheckoutResponse, create_app(), health(), post_checkout(), start_fault(), stop_fault(), FaultResponse (+5 more)

### Community 86 - "next"
Cohesion: 0.23
Nodes (10): jetbrains, manrope, metadata, RootLayout(), silkscreen, CurrentNav(), LINKS, NavLinks() (+2 more)

### Community 87 - "getJson"
Cohesion: 0.05
Nodes (58): AccessRequestsPage(), Decision(), approve(), reject(), Pending, ROLES, AlertRulesPage(), condition() (+50 more)

### Community 88 - "check-escalation.sh"
Cohesion: 0.40
Nodes (8): as(), backdate(), escalations(), fail(), raise(), check-escalation.sh script, sql(), token()

### Community 89 - "check-alerts.sh"
Cohesion: 0.44
Nodes (7): cleanup(), fail(), fault(), check-alerts.sh script, sql(), token(), wait_for()

### Community 90 - "record"
Cohesion: 0.19
Nodes (11): AccessRequestIn, ApprovalIn, approve_request(), create_user(), _create_user(), pending_requests(), reject_request(), request_access() (+3 more)

### Community 91 - "typing"
Cohesion: 0.11
Nodes (8): deliver(), message(), retry_delay(), smtp_sender(), row(), test_no_cc_header_when_nobody_is_on_call(), test_retries_back_off_from_thirty_seconds_to_an_hour(), test_the_message_carries_group_to_on_call_cc_and_a_stable_id()

### Community 92 - "check-hosts.sh"
Cohesion: 0.36
Nodes (6): fail(), hosts(), check-hosts.sh script, status_of(), token(), wait_for()

### Community 94 - "sqlalchemy"
Cohesion: 0.11
Nodes (7): upgrade(), upgrade(), upgrade(), upgrade(), upgrade(), downgrade(), upgrade()

### Community 95 - "_resource"
Cohesion: 0.24
Nodes (5): _attrs(), _hex_to_base64(), _native(), _resource(), test_json_trace_ids_are_read_as_hex_as_the_otlp_spec_says()

### Community 96 - "check-alert-baseline.sh"
Cohesion: 0.70
Nodes (4): cleanup(), fail(), check-alert-baseline.sh script, sql()

### Community 97 - "check-dashboard.sh"
Cohesion: 0.26
Nodes (7): as(), cleanup(), fail(), panel(), reply(), check-dashboard.sh script, token()

### Community 98 - "check-attachments.sh"
Cohesion: 0.35
Nodes (9): ago(), as(), attachments(), code(), expect(), fail(), check-attachments.sh script, token() (+1 more)

### Community 99 - "seed.py"
Cohesion: 0.18
Nodes (6): DemoRule, DemoService, DemoUser, main(), seed(), test_every_role_has_a_demo_user()

### Community 100 - "check-live.py"
Cohesion: 0.25
Nodes (7): call(), fail(), main(), change(), receive(), token(), watch()

### Community 101 - "InfraWatch 2.0 specification"
Cohesion: 0.25
Nodes (7): InfraWatch 2.0 project context, Role/capability permission matrix, Business case (problem, value, portfolio), InfraWatch 2.0 specification, Eight roles and permission matrix, In scope and out of scope (initial release), Eight roles (Prod Support, Developer, SRE, Admin, Incident Cmdr, Comms, Viewer, Stakeholder)

### Community 102 - "ADR 0008: Job queue and transactional outbox in PostgreSQL"
Cohesion: 0.18
Nodes (11): Outbox idempotency key, ADR 0008: Job queue and transactional outbox in PostgreSQL, Scheduled periodic tasks, SELECT FOR UPDATE SKIP LOCKED job claim, InfraWatch incident ticketing as system of record, Optional ServiceNow Table API synchronisation, ADR 0013: Standalone ticketing with optional ServiceNow sync, 0020. Chat notifications through the outbox (+3 more)

### Community 103 - "runbook.tsx"
Cohesion: 0.15
Nodes (18): Done, ReviewForm(), review(), RunbookForm(), submit(), RunbookPanel(), TEXT_FIELDS, VersionView() (+10 more)

### Community 104 - "migrate"
Cohesion: 0.29
Nodes (7): condition, db, command, depends_on, image, restart, migrate

### Community 105 - "Comparator"
Cohesion: 0.18
Nodes (10): propose_threshold(), ThresholdProposal, Comparator, centre_and_spread(), Proposal, Recommender, Statistical, test_a_steady_metric_still_gets_a_proposal_scaled_to_its_level() (+2 more)

### Community 106 - "vitest"
Cohesion: 0.06
Nodes (25): @testing-library/react@^16.3.3, payments, prod, slack, cpu, push, replace, series (+17 more)

### Community 107 - "check-runbooks.sh"
Cohesion: 0.31
Nodes (11): as(), code(), expect(), fail(), move(), raise(), resolve(), review() (+3 more)

### Community 109 - "check-query.sh"
Cohesion: 0.43
Nodes (4): fail(), py(), query(), check-query.sh script

### Community 110 - "AI layer design (section 6.7)"
Cohesion: 0.50
Nodes (3): AI layer two-tier design, AI layer design (section 6.7), AI layer (retrieval + reasoning)

### Community 111 - "chat.py"
Cohesion: 0.17
Nodes (13): ChatKind, mask(), Page, pages(), payload(), url_problem(), test_a_masked_url_keeps_the_host_and_last_four(), test_a_named_test_sink_may_use_http() (+5 more)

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

### Community 119 - "test_agent_entrypoint.py"
Cohesion: 0.09
Nodes (8): HealthHandler, base_url(), test_health_reports_ok(), test_unknown_path_is_not_found(), HealthHandler, base_url(), test_health_reports_ok(), test_unknown_path_is_not_found()

### Community 120 - "check-channels.sh"
Cohesion: 0.35
Nodes (8): add(), cleanup(), fail(), rule(), check-channels.sh script, sql(), token(), wait_for_post()

### Community 121 - "drafts.py"
Cohesion: 0.15
Nodes (18): AlertingSettings, AlertRule, AlertRuleIn, decide_proposal(), dismiss_draft(), Draft, DraftRaiseIn, get_settings() (+10 more)

### Community 123 - "vitest.config.mts"
Cohesion: 0.40
Nodes (4): vite-tsconfig-paths@^6.1.1, @vitejs/plugin-react@^6.2.1, vite-tsconfig-paths, @vitejs/plugin-react

### Community 126 - "healthcheck"
Cohesion: 0.40
Nodes (5): healthcheck, hostname, image, volumes, agent-2

### Community 128 - "runbooks.py"
Cohesion: 0.14
Nodes (15): get_runbook(), _latest(), Review, review_runbook(), ReviewIn, RunbookIn, RunbookOut, search_runbooks() (+7 more)

### Community 137 - "live.py"
Cohesion: 0.20
Nodes (7): allowed_origins(), Client, _close(), gateway(), _send(), _subscribe(), Subscription

### Community 138 - "query_metrics"
Cohesion: 0.16
Nodes (6): filters(), matches(), query_labels(), query_metrics(), refuse(), test_filters_parse_as_labels_to_contain()

### Community 139 - "infrawatch_worker/__main__.py"
Cohesion: 0.16
Nodes (7): main(), post(), stop_process(), http_post(), main(), periodic(), run()

### Community 140 - "alerting.py"
Cohesion: 0.26
Nodes (11): breaches(), firing_since(), Rule, end(), series(), test_a_breach_lasting_the_duration_fires_from_its_first_sample(), test_a_breach_shorter_than_the_duration_does_not_fire(), test_a_transient_spike_on_a_normal_baseline_never_fires() (+3 more)

### Community 145 - "alerts.py"
Cohesion: 0.29
Nodes (6): _absent(), evaluate(), _fire(), _live_series(), _samples(), _watch_unruled()

### Community 146 - "test_live.py"
Cohesion: 0.23
Nodes (9): app_client(), client(), event(), sent(), test_a_bad_token_closes_the_connection(), test_a_foreign_origin_is_refused_before_the_handshake(), test_a_subscriber_gets_each_new_event_once_and_skips_ones_it_has(), test_an_overflowing_queue_reports_failure_so_the_hub_can_drop_the_client() (+1 more)

### Community 147 - "health.py"
Cohesion: 0.24
Nodes (9): assess(), Health, Limit, Thresholds, test_a_calm_host_is_ok_with_no_reasons(), test_a_silent_host_is_down_whatever_its_last_readings(), test_load_is_judged_per_core_and_only_when_the_cores_are_known(), test_missing_readings_are_not_judged() (+1 more)

### Community 148 - "sqlalchemy_dialects"
Cohesion: 0.12
Nodes (5): upgrade(), upgrade(), upgrade(), upgrade(), upgrade()

### Community 149 - "pytest"
Cohesion: 0.18
Nodes (7): bucket_seconds(), parse_cursor(), test_a_cursor_needs_a_zoned_time_and_a_line_id(), test_a_cursor_reads_back_the_line_it_names(), test_about_sixty_bars_in_whole_seconds(), test_facet_values_rank_by_count_then_name(), test_filters_refuse_a_backwards_range_and_a_malformed_match()

### Community 150 - "hooks.py"
Cohesion: 0.25
Nodes (4): deliver(), describe(), enqueue(), queue_alert()

### Community 151 - "infrawatch_agent/__main__.py"
Cohesion: 0.20
Nodes (3): backoff_delay(), deliver_forever(), test_backoff_stays_between_one_and_sixty_seconds()

### Community 152 - "current_user_id"
Cohesion: 0.26
Nodes (6): current_user_id(), issue_access_token(), me(), read_access_token(), test_access_token_is_accepted_until_it_expires(), test_access_token_with_another_secret_or_algorithm_is_refused()

### Community 153 - "storage.py"
Cohesion: 0.26
Nodes (5): _bucket(), _client(), _get(), put(), _put()

### Community 154 - "test_hooks.py"
Cohesion: 0.23
Nodes (5): rule(), sink(), test_a_post_sends_the_payload_and_a_failure_answer_raises(), test_a_threshold_page_names_the_series_and_its_reading(), test_absence_and_anomaly_pages_say_what_happened()

### Community 155 - "test_auth.py"
Cohesion: 0.24
Nodes (6): check_password(), client(), test_app_refuses_to_start_with_a_short_secret(), test_me_needs_a_bearer_token(), test_password_round_trip_and_missing_hash(), test_refresh_and_logout_need_the_csrf_header()

### Community 157 - "access.py"
Cohesion: 0.27
Nodes (4): load_roles(), require(), check(), _working_on()

### Community 158 - "infrawatch_api/main.py"
Cohesion: 0.29
Nodes (4): create_app(), health(), HealthResponse, lifespan()

### Community 159 - "Faults"
Cohesion: 0.38
Nodes (4): FaultActiveError, Faults, test_cpu_spike_starts_burners_and_stop_ends_them(), test_only_one_fault_runs_at_a_time_and_it_expires()

### Community 160 - "check-logs.sh"
Cohesion: 0.33
Nodes (6): cursor(), fail(), get(), send(), check-logs.sh script, token()

### Community 162 - "metric_points"
Cohesion: 0.25
Nodes (5): bucket_quantile(), metric_points(), test_bucket_quantile_edges(), test_gauge_and_sum_points_keep_their_value(), test_histograms_become_count_sum_and_an_interpolated_p95()

### Community 163 - "sniff"
Cohesion: 0.36
Nodes (3): sniff(), test_allowed_files_are_recognised_by_their_bytes(), test_everything_else_is_refused()

### Community 166 - "0018_rollup_seen.py"
Cohesion: 0.60
Nodes (3): downgrade(), rollups(), upgrade()

## Knowledge Gaps
- **59 isolated node(s):** `infrawatch-api`, `infrawatch-worker`, `infrawatch-agent`, `infrawatch-demo-app`, `infrawatch-workspace` (+54 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 719 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **55 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `react` connect `oncall/page.tsx` to `devDependencies`, `drafts/page.tsx`, `runbook.tsx`, `logs/explorer.tsx`, `dependencies`, `live.ts`, `hosts.ts`, `explorer.tsx`, `getJson`, `incident.tsx`, `next`?**
  _High betweenness centrality (0.013) - this node is a cross-community bridge._
- **What connects `infrawatch-api`, `infrawatch-worker`, `infrawatch-agent` to the rest of the system?**
  _59 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `devDependencies` be split into smaller, more focused modules?**
  _Cohesion score 0.12121212121212122 - nodes in this community are weakly interconnected._
- **Why does `record()` connect `record` to `runbooks.py`, `infrawatch_api/oncall.py`, `test_otlp.py`, `auth.py`, `Comparator`, `attachments.py`, `channels.py`, `dashboards.py`, `load_roles`, `hosts.py`, `drafts.py`?**
  _High betweenness centrality (0.012) - this node is a cross-community bridge._
- **Should `InfraWatch 2.0 README overview` be split into smaller, more focused modules?**
  _Cohesion score 0.08547008547008547 - nodes in this community are weakly interconnected._
- **Why does `getJson()` connect `getJson` to `drafts/page.tsx`, `runbook.tsx`, `logs/explorer.tsx`, `oncall/page.tsx`, `explorer.tsx`, `hosts.ts`, `incident.tsx`?**
  _High betweenness centrality (0.009) - this node is a cross-community bridge._
- **Should `TypeScript Compiler Options` be split into smaller, more focused modules?**
  _Cohesion score 0.10526315789473684 - nodes in this community are weakly interconnected._