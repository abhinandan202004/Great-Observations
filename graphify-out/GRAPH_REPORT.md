# Graph Report - Great-Observations  (2026-12-13)

## Corpus Check
- 346 files · ~154,819 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 21 file(s) not represented in the graph (top: (none) 10, .typed 5, .css 2)

## Summary
- 2962 nodes · 6875 edges · 164 communities (131 shown, 33 thin omitted)
- Extraction: 95% EXTRACTED · 5% INFERRED · 0% AMBIGUOUS · INFERRED: 347 edges (avg confidence: 0.92)
- Token cost: 222,340 input · 0 output

## Graph Freshness
- Built from commit: `2244a078`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- api.ts
- Contributing to InfraWatch
- InfraWatch 2.0 README overview
- set_sla_policy
- ADR 0011: Authentication and tokens
- TypeScript Compiler Options
- gateway
- with
- interval
- args
- attachments.py
- Workflow Permissions
- compose.yaml
- pytest
- ci.yml
- CI Web Job
- Sample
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
- auth.py
- typing
- channels.py
- dashboards.py
- stack.ts
- migrate
- oncall/page.tsx
- Architecture decision records index
- explorer.tsx
- hosts.ts
- incident.tsx
- Components
- Status
- check-audit.sh
- silences/page.tsx
- infrawatch_api/oncall.py
- ci-passed
- check-telemetry.sh
- environment
- healthcheck
- drafts/page.tsx
- Capability
- agent-2
- test_ingest_auth.py
- environment
- slo.py
- logs/explorer.tsx
- Phase 1 implementation plan
- silences.py
- getJson
- timers
- check-incidents.sh
- scripts
- collector.py
- check-auth.sh
- embeddings.py
- vitest
- test_live.py
- check-notifications.sh
- infrawatch_demo_app/main.py
- next
- postJson
- check-escalation.sh
- check-alerts.sh
- InfraWatch 2.0: Phase 2 implementation plan
- run
- check-hosts.sh
- infrawatch_api/uptime.py
- react
- sqlalchemy
- check-alert-baseline.sh
- check-dashboard.sh
- check-attachments.sh
- json
- check-live.py
- dashboard.tsx
- ADR 0008: Job queue and transactional outbox in PostgreSQL
- runbook.tsx
- migrate
- time-picker.tsx
- app/page.tsx
- check-runbooks.sh
- Product
- check-query.sh
- check-ai.sh
- apm.py
- mail.py
- check-otlp.sh
- live.ts
- infrawatch_api/slos.py
- test_slos.py
- 0021. Shared dashboards built from explorer queries
- vitest
- threading
- check-channels.sh
- drafts.py
- status_error
- ADR 0016: Continuous integration and container builds
- 0025. LLM provider interface, with Claude as the default model
- check-audit-coverage.sh
- 0026. Local embeddings stored in pgvector
- report-metrics.sh
- runbooks.py
- route.test.ts
- 0027. Shadow mode and the accuracy gate
- backoff_delay
- StopReadingsError
- check-alerting.sh
- test_importer.py
- query.py
- trace_spans
- 0023. Rule editing, log rules, silences and signed webhooks
- health.py
- typing
- react
- alert-rules/page.tsx
- 0018_rollup_seen.py
- storage.py
- 0018-otlp-ingest-and-label-model.md
- test_demo_app_faults.py
- check-logs.sh
- sniff
- check-traces.sh
- worker/tests/test_uptime.py
- infrawatch_agent/__main__.py
- uptime/page.tsx
- check-uptime-slo.sh
- Reporter
- dependencies
- os
- eslint.config.mjs

## God Nodes (most connected - your core abstractions)
1. `getJson()` - 68 edges
2. `react` - 59 edges
3. `record()` - 58 edges
4. `Capability` - 42 edges
5. `postJson()` - 36 edges
6. `vitest` - 36 edges
7. `require()` - 30 edges
8. `useUserInvalid()` - 29 edges
9. `next` - 29 edges
10. `Role` - 27 edges

## Surprising Connections (you probably didn't know these)
- `test_every_role_has_a_demo_user()` --uses--> `Role`  [INFERRED]
  apps/api/tests/test_seed_data.py → packages/core/src/infrawatch_core/roles.py
- `WebSocket gateway` --implements--> `infrawatch-api FastAPI service`  [INFERRED]
  docs/adr/0009-websockets-for-real-time-updates.md → apps/api/README.md
- `AI layer two-tier design` --semantically_similar_to--> `AI layer design (section 6.7)`  [INFERRED] [semantically similar]
  context.md → docs/specification.html
- `Compose architecture and principal data entities` --semantically_similar_to--> `Compose architecture and principal data entities (section 7)`  [INFERRED] [semantically similar]
  context.md → docs/specification.html
- `Full agreed decision register` --semantically_similar_to--> `Specification decision register`  [INFERRED] [semantically similar]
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

## Communities (164 total, 33 thin omitted)

### Community 0 - "api.ts"
Cohesion: 0.09
Nodes (23): Channel, ChannelsPage(), act(), add(), HINTS, Kind, KINDS, PAGES_FOR (+15 more)

### Community 1 - "Contributing to InfraWatch"
Cohesion: 0.13
Nodes (17): Protect main branch ruleset (ci-passed check), Container image builds for api/worker/agent/demo/web, Contributing to InfraWatch, Development prerequisites (uv, Node 22, Docker 27, Git), Working practices (branches, commits, server-side enforcement), M0 Repository foundation and CI, M10 Phase 1 hardening and release, M3 Identity, RBAC and audit foundation (+9 more)

### Community 2 - "InfraWatch 2.0 README overview"
Cohesion: 0.06
Nodes (33): AI layer two-tier design, Compose architecture and principal data entities, Full agreed decision register, Four-stage flow original description, Incident lifecycle and transitions, InfraWatch 2.0 project context, Role/capability permission matrix, Phasing P1/P2/P3 and acceptance checks (+25 more)

### Community 3 - "set_sla_policy"
Cohesion: 0.50
Nodes (3): set_sla_policy(), SlaPolicy, SlaPolicyIn

### Community 4 - "ADR 0011: Authentication and tokens"
Cohesion: 0.18
Nodes (12): infrawatch-agent package, Short-lived access JWT (15 min), Argon2id password hashing, ADR 0011: Authentication and tokens, HMAC-SHA256 webhook signatures, Per-agent API key, Rotating revocable refresh token, Delivery retry with exponential backoff (1-60s, jitter) (+4 more)

### Community 5 - "TypeScript Compiler Options"
Cohesion: 0.11
Nodes (18): compilerOptions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib, module (+10 more)

### Community 6 - "gateway"
Cohesion: 0.14
Nodes (8): allowed_origins(), Client, _close(), gateway(), Hub, _send(), _subscribe(), Subscription

### Community 7 - "with"
Cohesion: 0.20
Nodes (10): with, cache, cache-dependency-path, enable-cache, fetch-depth, name, node-version, path (+2 more)

### Community 8 - "interval"
Cohesion: 0.13
Nodes (32): healthcheck, healthcheck, healthcheck, hostname, image, volumes, healthcheck, image (+24 more)

### Community 9 - "args"
Cohesion: 0.27
Nodes (15): build, build, build, build, MODULE, PACKAGE, PREPARE, args (+7 more)

### Community 10 - "attachments.py"
Cohesion: 0.12
Nodes (15): _add(), attach_file(), attach_logs(), attach_note(), attach_snapshot(), Attachment, download_file(), list_attachments() (+7 more)

### Community 11 - "Workflow Permissions"
Cohesion: 0.29
Nodes (7): secrets, permissions, contents, pull-requests, name, permissions, runs-on

### Community 12 - "compose.yaml"
Cohesion: 0.11
Nodes (18): name, services, volumes, agent-2-buffer, agent-3-buffer, agent-buffer, db-data, objectstore-data (+10 more)

### Community 13 - "pytest"
Cohesion: 0.22
Nodes (8): plan(), statement(), ago(), test_a_given_step_rounds_up_to_the_sources_resolution(), test_about_300_points_and_the_step_picks_the_source(), test_p95_reads_raw_samples_for_at_most_a_day(), test_refuses_ranges_it_cannot_serve(), test_the_statement_reads_the_chosen_source_and_aggregate()

### Community 14 - "ci.yml"
Cohesion: 0.20
Nodes (9): concurrency, cancel-in-progress, group, name, on, pull_request, push, branches (+1 more)

### Community 15 - "CI Web Job"
Cohesion: 0.29
Nodes (7): run, web, working-directory, defaults, name, runs-on, steps

### Community 16 - "Sample"
Cohesion: 0.17
Nodes (11): Buffer, flush(), post(), samples(), test_buffer_drops_oldest_when_full_and_reports_count(), test_buffer_from_before_labels_is_upgraded_in_place(), test_buffer_survives_reopen(), test_collector_reports_whole_host_and_labelled_per_disk_readings() (+3 more)

### Community 17 - "change_status"
Cohesion: 0.12
Nodes (36): add_checklist_item(), add_team(), assign(), AssigneeIn, change_severity(), check_item(), CheckIn, ChecklistItem (+28 more)

### Community 18 - "check-anomaly.sh"
Cohesion: 0.38
Nodes (10): auto(), cleanup(), code(), fail(), fault(), propose(), check-anomaly.sh script, sql() (+2 more)

### Community 19 - "steps"
Cohesion: 0.22
Nodes (10): steps, E2E_BASE_URL, GITHUB_TOKEN, GITLEAKS_ENABLE_COMMENTS, RESULTS, steps, env, if (+2 more)

### Community 20 - "hosts.py"
Cohesion: 0.12
Nodes (16): get_host_health(), HealthLimit, host_detail(), HostAlert, HostDetail, HostSummary, _latest(), list_hosts() (+8 more)

### Community 21 - "Alerting Milestones"
Cohesion: 0.67
Nodes (3): M5 Static alerts and drafts, M9 Anomaly detection and dashboards, Gate G2 Dashboards and alerting (6 checks)

### Community 27 - "API-Core Dependency"
Cohesion: 0.67
Nodes (3): infrawatch-api, infrawatch-core, infrawatch-worker

### Community 40 - "anomalous_since"
Cohesion: 0.06
Nodes (46): _absent(), _budget_burn(), evaluate(), _fire(), _live_series(), _log_lines(), _samples(), _watch_unruled() (+38 more)

### Community 43 - "infrawatch_api/telemetry.py"
Cohesion: 0.11
Nodes (19): change_markers(), ChangeEvent, ChangeMarker, ingest_change(), ingest_logs(), ingest_metrics(), IngestResult, LogBatch (+11 more)

### Community 44 - "otlp.py"
Cohesion: 0.06
Nodes (27): _attrs(), _body(), bucket_quantile(), _decode(), _hex_to_base64(), log_level(), metric_points(), _native() (+19 more)

### Community 45 - "jobs"
Cohesion: 0.29
Nodes (7): name, runs-on, jobs, compose-smoke, python, name, runs-on

### Community 46 - "auth.py"
Cohesion: 0.05
Nodes (38): AccessRequestIn, ApprovalIn, approve_request(), create_user(), _create_user(), pending_requests(), reject_request(), request_access() (+30 more)

### Community 47 - "typing"
Cohesion: 0.10
Nodes (12): Count, Facets, Filters, filters(), log_facets(), log_histogram(), search_logs(), top() (+4 more)

### Community 48 - "channels.py"
Cohesion: 0.08
Nodes (31): add_channel(), change_channel(), Channel, ChannelChange, ChannelIn, _check_url(), delete_channel(), list_channels() (+23 more)

### Community 49 - "dashboards.py"
Cohesion: 0.11
Nodes (21): create_dashboard(), Dashboard, DashboardIn, delete_dashboard(), _editable(), get_dashboard(), list_dashboards(), _load() (+13 more)

### Community 50 - "stack.ts"
Cohesion: 0.14
Nodes (12): join(), people, compose(), composeCommand(), email(), Message, PASSWORD, ROOT (+4 more)

### Community 51 - "migrate"
Cohesion: 0.13
Nodes (17): environment, ALERT_EVAL_SECONDS, DATABASE_URL, DEMO_USER_PASSWORD, INGEST_API_KEYS, JWT_SECRET, MAIL_FROM, S3_ACCESS_KEY (+9 more)

### Community 52 - "oncall/page.tsx"
Cohesion: 0.19
Nodes (11): shift(), OnCallPage(), TeamRotation(), shift(), asha, ben, Undelivered(), move() (+3 more)

### Community 53 - "Architecture decision records index"
Cohesion: 0.07
Nodes (26): Audit immutability and non-functional requirements, Python CI checks (ruff, mypy, pytest), Web CI checks (npm lint, typecheck, test), Transactional audit entry (actor, action, before/after), Audit table UPDATE/DELETE-rejecting trigger, ADR 0012: Immutable audit log, ADR 0014: Defer full dashboard builder to Phase 3, Prebuilt health dashboard per service (Phase 1) (+18 more)

### Community 54 - "explorer.tsx"
Cohesion: 0.10
Nodes (39): Change, chartOption(), Inks, Kind, Plotted, Point, SeriesChart(), inks (+31 more)

### Community 55 - "hosts.ts"
Cohesion: 0.11
Nodes (29): Host(), key(), latest(), RANGES, HostPage(), COLUMNS, hostPath(), InfrastructurePage() (+21 more)

### Community 56 - "incident.tsx"
Cohesion: 0.11
Nodes (23): Clock(), Act, Incident(), StatusBar(), Task(), summary, timer, Work() (+15 more)

### Community 57 - "Components"
Cohesion: 0.07
Nodes (29): Buttons, Cards and sections, Chart series, Charts, Colors, Components, Design System: InfraWatch 2.0, Dialogs (+21 more)

### Community 58 - "Status"
Cohesion: 0.14
Nodes (9): change_status(), StatusIn, notify(), classify(), Move, Severity, Status, TransitionError (+1 more)

### Community 60 - "silences/page.tsx"
Cohesion: 0.12
Nodes (24): @testing-library/react@^16.3.3, DashboardsPage(), add(), create(), importFile(), HOURS, Rule, scope() (+16 more)

### Community 61 - "infrawatch_api/oncall.py"
Cohesion: 0.06
Nodes (31): list_on_call(), on_call_now(), Person, RotationIn, RotationOut, rotations(), set_rotation(), TeamOnCall (+23 more)

### Community 62 - "ci-passed"
Cohesion: 0.25
Nodes (9): if, name, needs, runs-on, steps, ci-passed, steps, name (+1 more)

### Community 63 - "check-telemetry.sh"
Cohesion: 0.31
Nodes (7): api(), fault(), check-telemetry.sh script, sql(), utc_now(), wait_for_points_since(), wait_until()

### Community 64 - "environment"
Cohesion: 0.18
Nodes (11): RUSTFS_ACCESS_KEY, RUSTFS_ADDRESS, RUSTFS_CONSOLE_ADDRESS, RUSTFS_CONSOLE_ENABLE, RUSTFS_SECRET_KEY, environment, healthcheck, image (+3 more)

### Community 65 - "healthcheck"
Cohesion: 0.25
Nodes (8): depends_on, healthcheck, image, ports, migrate, condition, api, depends_on

### Community 66 - "drafts/page.tsx"
Cohesion: 0.25
Nodes (12): Chart(), AlertFigure(), PointsFigure(), DraftCard(), raise(), send(), DraftsPage(), describe() (+4 more)

### Community 67 - "Capability"
Cohesion: 0.21
Nodes (22): allows(), Capability, permits(), Relation, Scope, scopes(), Role, test_assignment_needs_a_lead_unless_incident_commander() (+14 more)

### Community 68 - "agent-2"
Cohesion: 0.17
Nodes (16): environment, hostname, image, volumes, environment, hostname, image, volumes (+8 more)

### Community 69 - "test_ingest_auth.py"
Cohesion: 0.08
Nodes (16): app(), client(), signed(), test_change_webhook_rejects_a_bad_signature(), test_change_webhook_rejects_a_body_changed_after_signing(), test_change_webhook_rejects_everything_when_no_secret_is_configured(), test_change_webhook_validates_a_correctly_signed_body(), test_ingest_rejects_everything_when_no_keys_are_configured() (+8 more)

### Community 70 - "environment"
Cohesion: 0.40
Nodes (5): environment, DB_APP_PASSWORD, DB_OWNER_PASSWORD, POSTGRES_INITDB_ARGS, POSTGRES_PASSWORD

### Community 71 - "slo.py"
Cohesion: 0.15
Nodes (12): attainment(), budget_left(), burn(), burn_ratios(), window_burn(), steady(), test_a_fast_burn_fires_and_stops_soon_after_it_does(), test_a_healthy_service_stays_well_under_firing() (+4 more)

### Community 72 - "logs/explorer.tsx"
Cohesion: 0.11
Nodes (28): FILTER_NAMES, LogsExplorer(), older(), search(), FacetList(), Group(), Props, LogsPage() (+20 more)

### Community 73 - "Phase 1 implementation plan"
Cohesion: 0.13
Nodes (17): infrawatch-api FastAPI service, infrawatch-demo-app, Next.js agent rules (AGENTS.md), InfraWatch web application (Next.js), infrawatch-worker package, Items resolved on 2026-11-09 (G6.3 target, G9.1 coverage, demo teams, agent, WebSocket), PostgreSQL LISTEN/NOTIFY channel, Permission policy in infrawatch-core (+9 more)

### Community 74 - "silences.py"
Cohesion: 0.15
Nodes (7): add_silence(), expire_silence(), list_silences(), Silence, SilenceIn, window_problem(), test_a_silence_window_is_checked()

### Community 75 - "getJson"
Cohesion: 0.16
Nodes (21): Canvas(), LatencyHeatmap(), ServiceGraph(), ServiceMapPage(), ServiceMapView(), ServicesPage(), ServicePage(), ServiceView() (+13 more)

### Community 76 - "timers"
Cohesion: 0.23
Nodes (12): Policy, Timer, _timer(), timers(), at(), test_a_late_acknowledgement_stays_breached(), test_a_regression_to_raised_does_not_restart_the_acknowledge_clock(), test_a_reopen_restarts_the_resolve_clock_from_raised() (+4 more)

### Community 77 - "check-incidents.sh"
Cohesion: 0.38
Nodes (9): code(), expect(), fail(), move(), post(), check-incidents.sh script, team_of(), token() (+1 more)

### Community 78 - "scripts"
Cohesion: 0.20
Nodes (10): scripts, build, dev, e2e, lint, start, test, test:coverage (+2 more)

### Community 79 - "collector.py"
Cohesion: 0.18
Nodes (5): host_name(), inventory(), label(), mountpoints(), test_inventory_names_the_host_after_otel_conventions()

### Community 81 - "embeddings.py"
Cohesion: 0.17
Nodes (8): embed_pending(), local_model(), _model(), incident_text(), runbook_text(), vector_literal(), test_a_vector_becomes_pgvector_text_of_the_right_size(), test_texts_carry_what_recurs()

### Community 82 - "vitest"
Cohesion: 0.10
Nodes (25): devDependencies, jsdom@^29.1.1, @testing-library/dom@^10.4.2, @types/node@^22.20.5, @types/react@^19, @types/react-dom@^19, typescript@^5, vite-tsconfig-paths@^6.1.1 (+17 more)

### Community 83 - "test_live.py"
Cohesion: 0.17
Nodes (12): test_unknown_path_is_not_found(), app_client(), client(), event(), sent(), test_a_bad_token_closes_the_connection(), test_a_foreign_origin_is_refused_before_the_handshake(), test_a_subscriber_gets_each_new_event_once_and_skips_ones_it_has() (+4 more)

### Community 84 - "check-notifications.sh"
Cohesion: 0.28
Nodes (13): addressed(), as(), code(), fail(), mail(), move(), put(), check-notifications.sh script (+5 more)

### Community 85 - "infrawatch_demo_app/main.py"
Cohesion: 0.15
Nodes (15): checkout(), CheckoutResponse, create_app(), health(), post_checkout(), start_fault(), stop_fault(), FaultResponse (+7 more)

### Community 86 - "next"
Cohesion: 0.23
Nodes (10): jetbrains, manrope, metadata, RootLayout(), silkscreen, CurrentNav(), LINKS, NavLinks() (+2 more)

### Community 87 - "postJson"
Cohesion: 0.12
Nodes (28): AccessRequestsPage(), Decision(), approve(), reject(), Pending, ROLES, Added, Attachments() (+20 more)

### Community 88 - "check-escalation.sh"
Cohesion: 0.40
Nodes (8): as(), backdate(), escalations(), fail(), raise(), check-escalation.sh script, sql(), token()

### Community 89 - "check-alerts.sh"
Cohesion: 0.44
Nodes (7): cleanup(), fail(), fault(), check-alerts.sh script, sql(), token(), wait_for()

### Community 90 - "InfraWatch 2.0: Phase 2 implementation plan"
Cohesion: 0.14
Nodes (13): 1. Scope, 2. Decisions confirmed on 2026-12-13, 3. Technical approach, 4. Milestones, 5. Check coverage summary, 6. Risks and mitigations, 7. Progress, InfraWatch 2.0: Phase 2 implementation plan (+5 more)

### Community 91 - "run"
Cohesion: 0.13
Nodes (5): deliver(), smtp_sender(), periodic(), run(), probe_due()

### Community 92 - "check-hosts.sh"
Cohesion: 0.36
Nodes (6): fail(), hosts(), check-hosts.sh script, status_of(), token(), wait_for()

### Community 93 - "infrawatch_api/uptime.py"
Cohesion: 0.10
Nodes (17): change(), add_check(), change_check(), delete_check(), list_checks(), _one(), _save(), UptimeCheck (+9 more)

### Community 94 - "react"
Cohesion: 0.12
Nodes (24): LogRow(), COLUMNS, FiguresTable(), SortableHead(), TracePage(), SpanRow(), at(), span() (+16 more)

### Community 95 - "sqlalchemy"
Cohesion: 0.04
Nodes (21): upgrade(), upgrade(), upgrade(), upgrade(), upgrade(), upgrade(), upgrade(), upgrade() (+13 more)

### Community 96 - "check-alert-baseline.sh"
Cohesion: 0.70
Nodes (4): cleanup(), fail(), check-alert-baseline.sh script, sql()

### Community 97 - "check-dashboard.sh"
Cohesion: 0.26
Nodes (7): as(), cleanup(), fail(), panel(), reply(), check-dashboard.sh script, token()

### Community 98 - "check-attachments.sh"
Cohesion: 0.35
Nodes (9): ago(), as(), attachments(), code(), expect(), fail(), check-attachments.sh script, token() (+1 more)

### Community 99 - "json"
Cohesion: 0.06
Nodes (22): test_health_reports_ok(), check_address(), deliver(), describe(), enqueue(), http_post(), queue_alert(), RefusedAddressError (+14 more)

### Community 100 - "check-live.py"
Cohesion: 0.25
Nodes (7): call(), fail(), main(), change(), receive(), token(), watch()

### Community 101 - "dashboard.tsx"
Cohesion: 0.12
Nodes (27): DashboardView(), addPanel(), duplicate(), exportFile(), save(), Draft, Editing, DashboardPage() (+19 more)

### Community 102 - "ADR 0008: Job queue and transactional outbox in PostgreSQL"
Cohesion: 0.18
Nodes (11): Outbox idempotency key, ADR 0008: Job queue and transactional outbox in PostgreSQL, Scheduled periodic tasks, SELECT FOR UPDATE SKIP LOCKED job claim, InfraWatch incident ticketing as system of record, Optional ServiceNow Table API synchronisation, ADR 0013: Standalone ticketing with optional ServiceNow sync, 0020. Chat notifications through the outbox (+3 more)

### Community 103 - "runbook.tsx"
Cohesion: 0.12
Nodes (20): nextConfig, Done, ReviewForm(), review(), RunbookForm(), submit(), RunbookPanel(), version (+12 more)

### Community 104 - "migrate"
Cohesion: 0.29
Nodes (7): condition, db, command, depends_on, image, restart, migrate

### Community 105 - "time-picker.tsx"
Cohesion: 0.23
Nodes (14): Changes, PickerProps, RangeForm(), useWindow(), namedRange(), RANGES, readWindow(), REFRESHES (+6 more)

### Community 106 - "app/page.tsx"
Cohesion: 0.38
Nodes (4): HomePage(), Links(), OBSERVABILITY, TICKETING

### Community 107 - "check-runbooks.sh"
Cohesion: 0.31
Nodes (11): as(), code(), expect(), fail(), move(), raise(), resolve(), review() (+3 more)

### Community 108 - "Product"
Cohesion: 0.17
Nodes (11): Accessibility & Inclusion, Brand Commitments, Capabilities and Constraints, Evidence on Hand, Operating Context, Platform, Positioning, Product (+3 more)

### Community 109 - "check-query.sh"
Cohesion: 0.43
Nodes (4): fail(), py(), query(), check-query.sh script

### Community 110 - "check-ai.sh"
Cohesion: 0.39
Nodes (7): fail(), field(), import(), row(), check-ai.sh script, sql(), token()

### Community 111 - "apm.py"
Cohesion: 0.07
Nodes (22): apdex(), build_map(), Cell, Edge, Figures, figures(), Node, _range() (+14 more)

### Community 112 - "mail.py"
Cohesion: 0.14
Nodes (6): message(), retry_delay(), row(), test_no_cc_header_when_nobody_is_on_call(), test_retries_back_off_from_thirty_seconds_to_an_hour(), test_the_message_carries_group_to_on_call_cc_and_a_stable_id()

### Community 113 - "check-otlp.sh"
Cohesion: 0.39
Nodes (5): fail(), gauge(), post(), check-otlp.sh script, sql()

### Community 114 - "live.ts"
Cohesion: 0.14
Nodes (13): LoginPage(), submit(), ALL, backoff(), OUTAGE, RESTORED, FakeSocket, session (+5 more)

### Community 115 - "infrawatch_api/slos.py"
Cohesion: 0.16
Nodes (15): add_slo(), _audit(), change_slo(), _conflict(), delete_slo(), _fields(), _figures(), get_slo() (+7 more)

### Community 116 - "test_slos.py"
Cohesion: 0.33
Nodes (4): state(), slo(), test_the_objective_says_the_promise_in_words(), test_the_state_reads_spent_before_burning()

### Community 117 - "0021. Shared dashboards built from explorer queries"
Cohesion: 0.50
Nodes (4): 0021. Shared dashboards built from explorer queries, Consequences, Context, Decision

### Community 118 - "vitest"
Cohesion: 0.12
Nodes (12): cpu, push, replace, series, stored, drawn, replace, series() (+4 more)

### Community 119 - "threading"
Cohesion: 0.12
Nodes (5): HealthHandler, base_url(), HealthHandler, site(), base_url()

### Community 120 - "check-channels.sh"
Cohesion: 0.35
Nodes (8): add(), cleanup(), fail(), rule(), check-channels.sh script, sql(), token(), wait_for_post()

### Community 121 - "drafts.py"
Cohesion: 0.10
Nodes (27): AlertingSettings, AlertRule, AlertRuleChange, AlertRuleIn, create_rule(), decide_proposal(), delete_rule(), dismiss_draft() (+19 more)

### Community 122 - "status_error"
Cohesion: 0.40
Nodes (4): status_error(), malformed(), unavailable(), hanging_post()

### Community 123 - "ADR 0016: Continuous integration and container builds"
Cohesion: 0.50
Nodes (5): Branch protection on main, ci-passed aggregate status check, ADR 0016: Continuous integration and container builds, GitHub Actions ci.yml workflow, gitleaks secret history scan

### Community 124 - "0025. LLM provider interface, with Claude as the default model"
Cohesion: 0.40
Nodes (4): 0025. LLM provider interface, with Claude as the default model, Consequences, Context, Decision

### Community 125 - "check-audit-coverage.sh"
Cohesion: 0.83
Nodes (3): fail(), check-audit-coverage.sh script, sql()

### Community 126 - "0026. Local embeddings stored in pgvector"
Cohesion: 0.40
Nodes (4): 0026. Local embeddings stored in pgvector, Consequences, Context, Decision

### Community 128 - "runbooks.py"
Cohesion: 0.08
Nodes (19): load_roles(), check(), record(), publish(), get_runbook(), _latest(), Review, review_runbook() (+11 more)

### Community 131 - "0027. Shadow mode and the accuracy gate"
Cohesion: 0.40
Nodes (4): 0027. Shadow mode and the accuracy gate, Consequences, Context, Decision

### Community 136 - "check-alerting.sh"
Cohesion: 0.33
Nodes (8): alerts(), cleanup(), error_lines(), fail(), field(), check-alerting.sh script, sql(), token()

### Community 137 - "test_importer.py"
Cohesion: 0.07
Nodes (19): ImportRow, main(), go(), parse(), reasons(), run(), _store(), good() (+11 more)

### Community 139 - "trace_spans"
Cohesion: 0.21
Nodes (9): _attrs(), Checkout, resource_spans(), trace_spans(), span(), checkout(), test_a_checkout_is_four_spans_across_two_services_in_one_chain(), test_a_failed_or_slow_payment_shows_in_the_spans() (+1 more)

### Community 140 - "0023. Rule editing, log rules, silences and signed webhooks"
Cohesion: 0.40
Nodes (4): 0023. Rule editing, log rules, silences and signed webhooks, Consequences, Context, Decision

### Community 142 - "health.py"
Cohesion: 0.24
Nodes (10): HealthSettings, assess(), Health, Limit, Thresholds, test_a_calm_host_is_ok_with_no_reasons(), test_a_silent_host_is_down_whatever_its_last_readings(), test_load_is_judged_per_core_and_only_when_the_cores_are_known() (+2 more)

### Community 146 - "typing"
Cohesion: 0.06
Nodes (17): require(), bucket_seconds(), parse_cursor(), create_app(), health(), HealthResponse, lifespan(), matches() (+9 more)

### Community 147 - "react"
Cohesion: 0.13
Nodes (17): RaiseIncidentPage(), BudgetMeter(), SloPage(), SloView(), SlosPage(), availability, empty, spent (+9 more)

### Community 148 - "alert-rules/page.tsx"
Cohesion: 0.11
Nodes (18): AlertRulesPage(), condition(), Proposal, Settings, span(), answer(), auto, errors (+10 more)

### Community 150 - "0018_rollup_seen.py"
Cohesion: 0.25
Nodes (3): downgrade(), rollups(), upgrade()

### Community 153 - "storage.py"
Cohesion: 0.27
Nodes (6): _bucket(), _client(), get(), _get(), put(), _put()

### Community 157 - "0018-otlp-ingest-and-label-model.md"
Cohesion: 0.12
Nodes (15): Bounded per-connection send queue (100 msgs), 20-second WebSocket heartbeat, Incident event sequence number, WebSocket gateway, ADR 0009: WebSockets for real-time updates, ADR 0010: Event fan-out with LISTEN/NOTIFY, Incident event log, 0018. OpenTelemetry ingest and the label model (+7 more)

### Community 159 - "test_demo_app_faults.py"
Cohesion: 0.19
Nodes (5): main(), FaultActiveError, Faults, test_cpu_spike_starts_burners_and_stop_ends_them(), test_only_one_fault_runs_at_a_time_and_it_expires()

### Community 160 - "check-logs.sh"
Cohesion: 0.33
Nodes (6): cursor(), fail(), get(), send(), check-logs.sh script, token()

### Community 163 - "sniff"
Cohesion: 0.36
Nodes (3): sniff(), test_allowed_files_are_recognised_by_their_bytes(), test_everything_else_is_refused()

### Community 165 - "check-traces.sh"
Cohesion: 0.46
Nodes (7): fail(), fault(), first_trace(), get(), check-traces.sh script, since(), token()

### Community 175 - "worker/tests/test_uptime.py"
Cohesion: 0.18
Nodes (10): http_probe(), _NoRedirects, Result, check(), test_a_2xx_answer_is_up_and_timed(), test_a_metadata_address_is_refused_before_anything_is_sent(), test_a_redirect_is_not_followed_so_3xx_can_be_expected(), test_a_timeout_or_refused_connection_is_down_without_a_status() (+2 more)

### Community 181 - "infrawatch_agent/__main__.py"
Cohesion: 0.18
Nodes (8): Sample, Collector, collect_forever(), deliver_forever(), main(), stop_process(), CountingCollector, test_readings_continue_while_delivery_is_stuck()

### Community 182 - "uptime/page.tsx"
Cohesion: 0.18
Nodes (10): Check, CheckBody, CheckForm(), INTERVALS, percent(), state(), down, fresh (+2 more)

### Community 183 - "check-uptime-slo.sh"
Cohesion: 0.26
Nodes (10): add(), drafts(), fail(), field(), last(), nanos(), check-uptime-slo.sh script, sql() (+2 more)

### Community 185 - "Reporter"
Cohesion: 0.12
Nodes (11): now(), Reporter, sign(), summarise(), done(), test_flush_signs_changes_and_keeps_data_when_the_api_is_down(), handler(), scenario() (+3 more)

### Community 191 - "dependencies"
Cohesion: 0.29
Nodes (7): dependencies, echarts@^6.1.0, next@16.4.5, react@19.3.0, react-dom@19.3.0, echarts, react-dom

### Community 194 - "os"
Cohesion: 0.14
Nodes (5): main(), _NoHealthFilter, main(), run_migrations(), main()

### Community 196 - "eslint.config.mjs"
Cohesion: 0.33
Nodes (5): eslintConfig, eslint@^9.39.5, eslint-config-next@16.4.5, eslint, eslint-config-next

## Knowledge Gaps
- **59 isolated node(s):** `infrawatch-worker`, `infrawatch-api`, `infrawatch-agent`, `infrawatch-demo-app`, `infrawatch-workspace` (+54 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 951 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **33 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `record()` connect `runbooks.py` to `json`, `set_sla_policy`, `test_importer.py`, `attachments.py`, `silences.py`, `auth.py`, `channels.py`, `dashboards.py`, `typing`, `change_status`, `hosts.py`, `infrawatch_api/slos.py`, `infrawatch_api/uptime.py`, `drafts.py`, `Status`, `infrawatch_api/oncall.py`?**
  _High betweenness centrality (0.014) - this node is a cross-community bridge._
- **What connects `infrawatch-worker`, `infrawatch-api`, `infrawatch-agent` to the rest of the system?**
  _59 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `api.ts` be split into smaller, more focused modules?**
  _Cohesion score 0.09475806451612903 - nodes in this community are weakly interconnected._
- **Why does `react` connect `silences/page.tsx` to `api.ts`, `react`, `alert-rules/page.tsx`, `oncall/page.tsx`, `explorer.tsx`, `hosts.ts`, `incident.tsx`, `uptime/page.tsx`, `dependencies`, `drafts/page.tsx`, `logs/explorer.tsx`, `getJson`, `vitest`, `next`, `postJson`, `react`, `dashboard.tsx`, `runbook.tsx`, `time-picker.tsx`, `live.ts`?**
  _High betweenness centrality (0.011) - this node is a cross-community bridge._
- **Should `Contributing to InfraWatch` be split into smaller, more focused modules?**
  _Cohesion score 0.12631578947368421 - nodes in this community are weakly interconnected._
- **Why does `Faults` connect `test_demo_app_faults.py` to `infrawatch_demo_app/main.py`?**
  _High betweenness centrality (0.007) - this node is a cross-community bridge._
- **Should `InfraWatch 2.0 README overview` be split into smaller, more focused modules?**
  _Cohesion score 0.06156156156156156 - nodes in this community are weakly interconnected._