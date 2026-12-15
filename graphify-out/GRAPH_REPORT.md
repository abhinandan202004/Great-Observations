# Graph Report - Great-Observations  (2026-12-13)

## Corpus Check
- 349 files · ~155,662 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 21 file(s) not represented in the graph (top: (none) 10, .typed 5, .css 2)

## Summary
- 2970 nodes · 6918 edges · 162 communities (131 shown, 31 thin omitted)
- Extraction: 95% EXTRACTED · 5% INFERRED · 0% AMBIGUOUS · INFERRED: 348 edges (avg confidence: 0.92)
- Token cost: 222,340 input · 0 output

## Graph Freshness
- Built from commit: `4bed97c2`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- record
- Contributing to InfraWatch
- InfraWatch 2.0 README overview
- chat.py
- ADR 0011: Authentication and tokens
- TypeScript Compiler Options
- gateway
- with
- interval
- args
- attachments.py
- Workflow Permissions
- compose.yaml
- query.py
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
- test_otlp.py
- environment
- traces.py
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
- infrawatch_worker/__main__.py
- check-hosts.sh
- infrawatch_core/uptime.py
- react
- sqlalchemy
- check-alert-baseline.sh
- check-dashboard.sh
- check-attachments.sh
- hooks.py
- test_hooks.py
- dashboard.tsx
- ADR 0008: Job queue and transactional outbox in PostgreSQL
- runbook.tsx
- migrate
- json
- RunbookForm
- check-runbooks.sh
- Product
- check-query.sh
- check-ai.sh
- apm.py
- mail.py
- check-otlp.sh
- live.ts
- infrawatch_api/slos.py
- rule_problem
- Incident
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
- Work
- 0027. Shadow mode and the accuracy gate
- infrawatch_agent/__main__.py
- ADR 0009: WebSockets for real-time updates
- datetime
- vitest.config.mts
- check-alerting.sh
- test_importer.py
- FakeSocket
- 0024. SLOs, error budgets and uptime checks
- 0023. Rule editing, log rules, silences and signed webhooks
- HealthHandler
- require_ingest_key
- HealthHandler
- access.py
- react
- alert-rules/page.tsx
- collections_abc
- 0018-otlp-ingest-and-label-model.md
- test_demo_app_faults.py
- check-logs.sh
- check-traces.sh
- worker/tests/test_uptime.py
- time
- uptime/page.tsx
- check-uptime-slo.sh
- Reporter
- os
- eslint.config.mjs

## God Nodes (most connected - your core abstractions)
1. `getJson()` - 70 edges
2. `react` - 60 edges
3. `record()` - 58 edges
4. `Capability` - 42 edges
5. `vitest` - 37 edges
6. `postJson()` - 36 edges
7. `require()` - 30 edges
8. `next` - 30 edges
9. `Architecture decision records index` - 30 edges
10. `useUserInvalid()` - 29 edges

## Surprising Connections (you probably didn't know these)
- `WebSocket gateway` --implements--> `infrawatch-api FastAPI service`  [INFERRED]
  docs/adr/0009-websockets-for-real-time-updates.md → apps/api/README.md
- `AI layer two-tier design` --semantically_similar_to--> `AI layer design (section 6.7)`  [INFERRED] [semantically similar]
  context.md → docs/specification.html
- `Compose architecture and principal data entities` --semantically_similar_to--> `Compose architecture and principal data entities (section 7)`  [INFERRED] [semantically similar]
  context.md → docs/specification.html
- `Full agreed decision register` --semantically_similar_to--> `Specification decision register`  [INFERRED] [semantically similar]
  context.md → docs/specification.html
- `Incident lifecycle and transitions` --semantically_similar_to--> `Incident lifecycle states and transitions (section 6.4)`  [INFERRED] [semantically similar]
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

## Communities (162 total, 31 thin omitted)

### Community 0 - "record"
Cohesion: 0.19
Nodes (20): load_roles(), record(), current_user_id(), publish(), add_checklist_item(), add_team(), assign(), change_severity() (+12 more)

### Community 1 - "Contributing to InfraWatch"
Cohesion: 0.12
Nodes (18): Protect main branch ruleset (ci-passed check), Container image builds for api/worker/agent/demo/web, Contributing to InfraWatch, Development prerequisites (uv, Node 22, Docker 27, Git), Web CI checks (npm lint, typecheck, test), Working practices (branches, commits, server-side enforcement), M0 Repository foundation and CI, M10 Phase 1 hardening and release (+10 more)

### Community 2 - "InfraWatch 2.0 README overview"
Cohesion: 0.07
Nodes (30): Compose architecture and principal data entities, Full agreed decision register, Four-stage flow original description, Incident lifecycle and transitions, InfraWatch 2.0 project context, Role/capability permission matrix, Phasing P1/P2/P3 and acceptance checks, Runbook process and controlled taxonomy (+22 more)

### Community 3 - "chat.py"
Cohesion: 0.15
Nodes (18): _check_url(), at_least(), ChatKind, _looks_public(), Page, payload(), public_address(), url_problem() (+10 more)

### Community 4 - "ADR 0011: Authentication and tokens"
Cohesion: 0.13
Nodes (18): infrawatch-agent package, infrawatch-api FastAPI service, infrawatch-demo-app, Short-lived access JWT (15 min), Argon2id password hashing, ADR 0011: Authentication and tokens, HMAC-SHA256 webhook signatures, Per-agent API key (+10 more)

### Community 5 - "TypeScript Compiler Options"
Cohesion: 0.11
Nodes (18): compilerOptions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib, module (+10 more)

### Community 6 - "gateway"
Cohesion: 0.09
Nodes (12): allowed_origins(), Client, _close(), gateway(), Hub, _send(), _subscribe(), Subscription (+4 more)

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
Cohesion: 0.07
Nodes (23): _add(), attach_file(), attach_logs(), attach_note(), attach_snapshot(), Attachment, download_file(), list_attachments() (+15 more)

### Community 11 - "Workflow Permissions"
Cohesion: 0.29
Nodes (7): secrets, permissions, contents, pull-requests, name, permissions, runs-on

### Community 12 - "compose.yaml"
Cohesion: 0.11
Nodes (18): name, services, volumes, agent-2-buffer, agent-3-buffer, agent-buffer, db-data, objectstore-data (+10 more)

### Community 13 - "query.py"
Cohesion: 0.10
Nodes (11): plan(), query_labels(), query_metrics(), QuerySeries, statement(), ago(), test_a_given_step_rounds_up_to_the_sources_resolution(), test_about_300_points_and_the_step_picks_the_source() (+3 more)

### Community 14 - "ci.yml"
Cohesion: 0.20
Nodes (9): concurrency, cancel-in-progress, group, name, on, pull_request, push, branches (+1 more)

### Community 15 - "CI Web Job"
Cohesion: 0.29
Nodes (7): run, web, working-directory, defaults, name, runs-on, steps

### Community 16 - "Sample"
Cohesion: 0.23
Nodes (10): Buffer, Sample, flush(), samples(), test_buffer_drops_oldest_when_full_and_reports_count(), test_buffer_from_before_labels_is_upgraded_in_place(), test_buffer_survives_reopen(), test_flush_drops_a_batch_the_api_rejects_as_malformed() (+2 more)

### Community 17 - "change_status"
Cohesion: 0.10
Nodes (26): AssigneeIn, CheckIn, ChecklistItem, ChecklistItemIn, EscalationRecord, FiredAlert, list_incidents(), list_sla_policies() (+18 more)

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
Cohesion: 0.06
Nodes (46): _absent(), _budget_burn(), evaluate(), _fire(), _live_series(), _log_lines(), _samples(), _watch_unruled() (+38 more)

### Community 43 - "infrawatch_api/telemetry.py"
Cohesion: 0.16
Nodes (16): change_markers(), ChangeEvent, ChangeMarker, ingest_change(), ingest_logs(), ingest_metrics(), IngestResult, LogBatch (+8 more)

### Community 44 - "otlp.py"
Cohesion: 0.13
Nodes (12): _attrs(), _body(), _decode(), _hex_to_base64(), _native(), otlp_logs(), otlp_metrics(), otlp_traces() (+4 more)

### Community 45 - "jobs"
Cohesion: 0.29
Nodes (7): name, runs-on, jobs, compose-smoke, python, name, runs-on

### Community 46 - "auth.py"
Cohesion: 0.06
Nodes (32): check_password(), _hash_refresh(), issue_access_token(), login(), LoginRequest, logout(), Me, me() (+24 more)

### Community 47 - "typing"
Cohesion: 0.07
Nodes (22): bucket_seconds(), Count, Facets, Filters, filters(), log_facets(), log_histogram(), parse_cursor() (+14 more)

### Community 48 - "channels.py"
Cohesion: 0.16
Nodes (13): add_channel(), change_channel(), Channel, ChannelChange, ChannelIn, delete_channel(), list_channels(), NewChannel (+5 more)

### Community 49 - "dashboards.py"
Cohesion: 0.06
Nodes (31): change(), create_dashboard(), Dashboard, DashboardIn, delete_dashboard(), _editable(), get_dashboard(), list_dashboards() (+23 more)

### Community 50 - "stack.ts"
Cohesion: 0.14
Nodes (12): join(), people, compose(), composeCommand(), email(), Message, PASSWORD, ROOT (+4 more)

### Community 51 - "migrate"
Cohesion: 0.13
Nodes (17): environment, ALERT_EVAL_SECONDS, DATABASE_URL, DEMO_USER_PASSWORD, INGEST_API_KEYS, JWT_SECRET, MAIL_FROM, S3_ACCESS_KEY (+9 more)

### Community 52 - "oncall/page.tsx"
Cohesion: 0.27
Nodes (9): shift(), OnCallPage(), TeamRotation(), shift(), Undelivered(), move(), Person, TeamOnCall (+1 more)

### Community 53 - "Architecture decision records index"
Cohesion: 0.21
Nodes (10): Audit immutability and non-functional requirements, Python CI checks (ruff, mypy, pytest), Audit table UPDATE/DELETE-rejecting trigger, ADR 0012: Immutable audit log, Architecture decision records index, ADR template (Context, Decision, Consequences), Proposed technical foundations (toolchain, persistence, queue, auth, audit), Audit (section 6.9) (+2 more)

### Community 54 - "explorer.tsx"
Cohesion: 0.11
Nodes (35): Change, Chart(), chartOption(), Inks, Kind, Plotted, SeriesChart(), inks (+27 more)

### Community 55 - "hosts.ts"
Cohesion: 0.12
Nodes (29): Host(), key(), latest(), RANGES, HostPage(), COLUMNS, hostPath(), InfrastructurePage() (+21 more)

### Community 56 - "incident.tsx"
Cohesion: 0.14
Nodes (17): Clock(), Act, RaiseIncidentPage(), IncidentsPage(), LiveStatus(), Detail, duration(), DurationFormat (+9 more)

### Community 57 - "Components"
Cohesion: 0.07
Nodes (29): Buttons, Cards and sections, Chart series, Charts, Colors, Components, Design System: InfraWatch 2.0, Dialogs (+21 more)

### Community 58 - "Status"
Cohesion: 0.20
Nodes (5): classify(), Move, Status, TransitionError, test_every_pair_matches_the_lifecycle_table()

### Community 60 - "silences/page.tsx"
Cohesion: 0.08
Nodes (32): Channel, ChannelsPage(), act(), add(), HINTS, Kind, KINDS, PAGES_FOR (+24 more)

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
Nodes (12): Point, AlertFigure(), PointsFigure(), DraftCard(), raise(), send(), DraftsPage(), describe() (+4 more)

### Community 67 - "Capability"
Cohesion: 0.06
Nodes (45): check(), AccessRequestIn, ApprovalIn, approve_request(), create_user(), _create_user(), pending_requests(), reject_request() (+37 more)

### Community 68 - "agent-2"
Cohesion: 0.17
Nodes (16): environment, hostname, image, volumes, environment, hostname, image, volumes (+8 more)

### Community 69 - "test_otlp.py"
Cohesion: 0.10
Nodes (11): bucket_quantile(), log_level(), metric_points(), client(), test_bucket_quantile_edges(), test_gauge_and_sum_points_keep_their_value(), test_histograms_become_count_sum_and_an_interpolated_p95(), test_log_level_from_severity() (+3 more)

### Community 70 - "environment"
Cohesion: 0.40
Nodes (5): environment, DB_APP_PASSWORD, DB_OWNER_PASSWORD, POSTGRES_INITDB_ARGS, POSTGRES_PASSWORD

### Community 71 - "traces.py"
Cohesion: 0.13
Nodes (6): get_trace(), search_traces(), Span, Trace, TraceSummary, window()

### Community 72 - "logs/explorer.tsx"
Cohesion: 0.11
Nodes (28): FILTER_NAMES, LogsExplorer(), older(), search(), FacetList(), Group(), Props, LogRow() (+20 more)

### Community 73 - "Phase 1 implementation plan"
Cohesion: 0.11
Nodes (17): Next.js agent rules (AGENTS.md), InfraWatch web application (Next.js), AI layer two-tier design, Items resolved on 2026-11-09 (G6.3 target, G9.1 coverage, demo teams, agent, WebSocket), Simple panel builder with persistent layout, 0017. Object storage with RustFS, Consequences, Context (+9 more)

### Community 74 - "silences.py"
Cohesion: 0.17
Nodes (7): add_silence(), expire_silence(), list_silences(), Silence, SilenceIn, window_problem(), test_a_silence_window_is_checked()

### Community 75 - "getJson"
Cohesion: 0.10
Nodes (36): Canvas(), LatencyHeatmap(), ServiceGraph(), ServiceMapPage(), ServiceMapView(), ServicesPage(), ServicePage(), ServiceView() (+28 more)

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
Nodes (6): Collector, host_name(), inventory(), label(), mountpoints(), test_inventory_names_the_host_after_otel_conventions()

### Community 81 - "embeddings.py"
Cohesion: 0.31
Nodes (5): incident_text(), runbook_text(), vector_literal(), test_a_vector_becomes_pgvector_text_of_the_right_size(), test_texts_carry_what_recurs()

### Community 82 - "vitest"
Cohesion: 0.10
Nodes (25): react-dom@19.3.0, devDependencies, jsdom@^29.1.1, @testing-library/dom@^10.4.2, @testing-library/react@^16.3.3, @types/node@^22.20.5, @types/react@^19, @types/react-dom@^19 (+17 more)

### Community 83 - "test_live.py"
Cohesion: 0.23
Nodes (9): app_client(), client(), event(), sent(), test_a_bad_token_closes_the_connection(), test_a_foreign_origin_is_refused_before_the_handshake(), test_a_subscriber_gets_each_new_event_once_and_skips_ones_it_has(), test_an_overflowing_queue_reports_failure_so_the_hub_can_drop_the_client() (+1 more)

### Community 84 - "check-notifications.sh"
Cohesion: 0.28
Nodes (13): addressed(), as(), code(), fail(), mail(), move(), put(), check-notifications.sh script (+5 more)

### Community 85 - "infrawatch_demo_app/main.py"
Cohesion: 0.15
Nodes (14): checkout(), CheckoutResponse, create_app(), health(), post_checkout(), start_fault(), stop_fault(), FaultResponse (+6 more)

### Community 86 - "next"
Cohesion: 0.23
Nodes (10): jetbrains, manrope, metadata, RootLayout(), silkscreen, CurrentNav(), LINKS, NavLinks() (+2 more)

### Community 87 - "postJson"
Cohesion: 0.08
Nodes (38): AccessRequestsPage(), Decision(), approve(), reject(), Pending, ROLES, Policy, Added (+30 more)

### Community 88 - "check-escalation.sh"
Cohesion: 0.40
Nodes (8): as(), backdate(), escalations(), fail(), raise(), check-escalation.sh script, sql(), token()

### Community 89 - "check-alerts.sh"
Cohesion: 0.44
Nodes (7): cleanup(), fail(), fault(), check-alerts.sh script, sql(), token(), wait_for()

### Community 90 - "InfraWatch 2.0: Phase 2 implementation plan"
Cohesion: 0.14
Nodes (13): 1. Scope, 2. Decisions confirmed on 2026-12-13, 3. Technical approach, 4. Milestones, 5. Check coverage summary, 6. Risks and mitigations, 7. Progress, InfraWatch 2.0: Phase 2 implementation plan (+5 more)

### Community 91 - "infrawatch_worker/__main__.py"
Cohesion: 0.09
Nodes (10): embed_pending(), local_model(), _model(), deliver(), smtp_sender(), main(), periodic(), run() (+2 more)

### Community 92 - "check-hosts.sh"
Cohesion: 0.36
Nodes (6): fail(), hosts(), check-hosts.sh script, status_of(), token(), wait_for()

### Community 93 - "infrawatch_core/uptime.py"
Cohesion: 0.19
Nodes (7): probe_address_ok(), probe_url_problem(), status_ok(), test_an_answer_is_up_when_its_status_is_expected(), test_internal_and_public_hosts_may_be_probed(), test_metadata_addresses_and_odd_urls_are_refused(), test_resolved_addresses_are_judged_the_same_way()

### Community 94 - "react"
Cohesion: 0.09
Nodes (33): nextConfig, dependencies, echarts@^6.1.0, next@16.4.5, react@19.3.0, COLUMNS, FiguresTable(), SortableHead() (+25 more)

### Community 95 - "sqlalchemy"
Cohesion: 0.05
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

### Community 99 - "hooks.py"
Cohesion: 0.14
Nodes (10): check_address(), deliver(), enqueue(), http_post(), queue_alert(), RefusedAddressError, _send(), signature() (+2 more)

### Community 100 - "test_hooks.py"
Cohesion: 0.22
Nodes (8): describe(), rule(), sink(), test_a_log_page_counts_lines_and_a_webhook_gets_the_alert_as_fields(), test_a_post_sends_the_payload_and_a_failure_answer_raises(), test_a_threshold_page_names_the_series_and_its_reading(), test_absence_and_anomaly_pages_say_what_happened(), test_an_slo_page_says_how_much_faster_the_budget_burns_than_allowed()

### Community 101 - "dashboard.tsx"
Cohesion: 0.12
Nodes (28): DashboardView(), addPanel(), duplicate(), exportFile(), save(), Draft, Editing, DashboardPage() (+20 more)

### Community 102 - "ADR 0008: Job queue and transactional outbox in PostgreSQL"
Cohesion: 0.16
Nodes (12): infrawatch-worker package, Outbox idempotency key, ADR 0008: Job queue and transactional outbox in PostgreSQL, Scheduled periodic tasks, SELECT FOR UPDATE SKIP LOCKED job claim, InfraWatch incident ticketing as system of record, Optional ServiceNow Table API synchronisation, ADR 0013: Standalone ticketing with optional ServiceNow sync (+4 more)

### Community 103 - "runbook.tsx"
Cohesion: 0.18
Nodes (15): Done, TEXT_FIELDS, RunbooksPage(), Status, CATEGORIES, Category, Runbook, RunbookFields (+7 more)

### Community 104 - "migrate"
Cohesion: 0.29
Nodes (7): condition, db, command, depends_on, image, restart, migrate

### Community 105 - "json"
Cohesion: 0.22
Nodes (7): bounded(), series_attrs(), store_logs(), store_samples(), touch_host(), test_a_series_is_labelled_with_its_host_but_not_the_rest_of_the_resource(), test_attributes_are_bounded_before_storage()

### Community 106 - "RunbookForm"
Cohesion: 0.29
Nodes (7): RunbookForm(), submit(), SAYS, SimilarIncidents(), past, match(), useSimilar()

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
Cohesion: 0.14
Nodes (17): apdex(), build_map(), Cell, Edge, Figures, figures(), Node, _range() (+9 more)

### Community 112 - "mail.py"
Cohesion: 0.15
Nodes (6): message(), retry_delay(), row(), test_no_cc_header_when_nobody_is_on_call(), test_retries_back_off_from_thirty_seconds_to_an_hour(), test_the_message_carries_group_to_on_call_cc_and_a_stable_id()

### Community 113 - "check-otlp.sh"
Cohesion: 0.39
Nodes (5): fail(), gauge(), post(), check-otlp.sh script, sql()

### Community 114 - "live.ts"
Cohesion: 0.24
Nodes (11): LoginPage(), submit(), backoff(), OUTAGE, RESTORED, session, useLive(), connect() (+3 more)

### Community 115 - "infrawatch_api/slos.py"
Cohesion: 0.07
Nodes (31): add_slo(), _audit(), change_slo(), _conflict(), delete_slo(), _fields(), _figures(), get_slo() (+23 more)

### Community 116 - "rule_problem"
Cohesion: 0.39
Nodes (4): rule_problem(), rule(), test_a_rule_that_cannot_run_is_refused_in_words(), test_each_kind_takes_only_what_it_uses()

### Community 117 - "Incident"
Cohesion: 0.29
Nodes (5): Incident(), StatusBar(), summary, timer, IncidentPage()

### Community 118 - "vitest"
Cohesion: 0.07
Nodes (23): payments, prod, slack, cpu, push, replace, series, stored (+15 more)

### Community 119 - "threading"
Cohesion: 0.11
Nodes (8): stop_process(), base_url(), test_health_reports_ok(), test_unknown_path_is_not_found(), site(), base_url(), test_health_reports_ok(), test_unknown_path_is_not_found()

### Community 120 - "check-channels.sh"
Cohesion: 0.35
Nodes (8): add(), cleanup(), fail(), rule(), check-channels.sh script, sql(), token(), wait_for_post()

### Community 121 - "drafts.py"
Cohesion: 0.12
Nodes (23): AlertingSettings, AlertRule, AlertRuleChange, AlertRuleIn, create_rule(), decide_proposal(), delete_rule(), dismiss_draft() (+15 more)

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
Cohesion: 0.14
Nodes (15): get_runbook(), _latest(), Review, review_runbook(), ReviewIn, RunbookIn, RunbookOut, search_runbooks() (+7 more)

### Community 129 - "Work"
Cohesion: 0.25
Nodes (5): Task(), Work(), RunbookPanel(), version, VersionView()

### Community 131 - "0027. Shadow mode and the accuracy gate"
Cohesion: 0.40
Nodes (4): 0027. Shadow mode and the accuracy gate, Consequences, Context, Decision

### Community 132 - "infrawatch_agent/__main__.py"
Cohesion: 0.20
Nodes (4): backoff_delay(), StopReadingsError, test_backoff_stays_between_one_and_sixty_seconds(), test_collector_reports_whole_host_and_labelled_per_disk_readings()

### Community 133 - "ADR 0009: WebSockets for real-time updates"
Cohesion: 0.29
Nodes (8): Bounded per-connection send queue (100 msgs), 20-second WebSocket heartbeat, Incident event sequence number, WebSocket gateway, ADR 0009: WebSockets for real-time updates, ADR 0010: Event fan-out with LISTEN/NOTIFY, Incident event log, PostgreSQL LISTEN/NOTIFY channel

### Community 135 - "vitest.config.mts"
Cohesion: 0.40
Nodes (4): vite-tsconfig-paths@^6.1.1, @vitejs/plugin-react@^6.2.1, vite-tsconfig-paths, @vitejs/plugin-react

### Community 136 - "check-alerting.sh"
Cohesion: 0.33
Nodes (8): alerts(), cleanup(), error_lines(), fail(), field(), check-alerting.sh script, sql(), token()

### Community 137 - "test_importer.py"
Cohesion: 0.06
Nodes (27): ImportRow, main(), go(), parse(), reasons(), run(), _store(), good() (+19 more)

### Community 139 - "0024. SLOs, error budgets and uptime checks"
Cohesion: 0.40
Nodes (4): 0024. SLOs, error budgets and uptime checks, Consequences, Context, Decision

### Community 140 - "0023. Rule editing, log rules, silences and signed webhooks"
Cohesion: 0.40
Nodes (4): 0023. Rule editing, log rules, silences and signed webhooks, Consequences, Context, Decision

### Community 146 - "access.py"
Cohesion: 0.18
Nodes (4): require(), similar_incidents(), SimilarIncident, SimilarOut

### Community 147 - "react"
Cohesion: 0.18
Nodes (14): SlaPolicyPage(), BudgetMeter(), SloPage(), SloView(), SlosPage(), CheckChoice, KINDS, Slo (+6 more)

### Community 148 - "alert-rules/page.tsx"
Cohesion: 0.11
Nodes (18): AlertRulesPage(), condition(), Proposal, Settings, span(), answer(), auto, errors (+10 more)

### Community 150 - "collections_abc"
Cohesion: 0.10
Nodes (3): downgrade(), rollups(), upgrade()

### Community 157 - "0018-otlp-ingest-and-label-model.md"
Cohesion: 0.09
Nodes (18): ADR 0014: Defer full dashboard builder to Phase 3, Prebuilt health dashboard per service (Phase 1), 0018. OpenTelemetry ingest and the label model, Consequences, Context, Decision, 0019. Rollups, retention and query sources, Consequences (+10 more)

### Community 159 - "test_demo_app_faults.py"
Cohesion: 0.27
Nodes (4): FaultActiveError, Faults, test_cpu_spike_starts_burners_and_stop_ends_them(), test_only_one_fault_runs_at_a_time_and_it_expires()

### Community 160 - "check-logs.sh"
Cohesion: 0.33
Nodes (6): cursor(), fail(), get(), send(), check-logs.sh script, token()

### Community 165 - "check-traces.sh"
Cohesion: 0.46
Nodes (7): fail(), fault(), first_trace(), get(), check-traces.sh script, since(), token()

### Community 175 - "worker/tests/test_uptime.py"
Cohesion: 0.15
Nodes (11): _check_address(), http_probe(), _NoRedirects, Result, check(), test_a_2xx_answer_is_up_and_timed(), test_a_metadata_address_is_refused_before_anything_is_sent(), test_a_redirect_is_not_followed_so_3xx_can_be_expected() (+3 more)

### Community 181 - "time"
Cohesion: 0.24
Nodes (6): collect_forever(), deliver_forever(), main(), post(), CountingCollector, test_readings_continue_while_delivery_is_stuck()

### Community 182 - "uptime/page.tsx"
Cohesion: 0.16
Nodes (13): Check, CheckBody, CheckForm(), INTERVALS, percent(), responseLink(), state(), down (+5 more)

### Community 183 - "check-uptime-slo.sh"
Cohesion: 0.26
Nodes (10): add(), drafts(), fail(), field(), last(), nanos(), check-uptime-slo.sh script, sql() (+2 more)

### Community 185 - "Reporter"
Cohesion: 0.09
Nodes (20): _attrs(), Checkout, now(), Reporter, resource_spans(), sign(), summarise(), trace_spans() (+12 more)

### Community 194 - "os"
Cohesion: 0.14
Nodes (5): main(), _NoHealthFilter, main(), run_migrations(), main()

### Community 196 - "eslint.config.mjs"
Cohesion: 0.33
Nodes (5): eslintConfig, eslint@^9.39.5, eslint-config-next@16.4.5, eslint, eslint-config-next

## Knowledge Gaps
- **59 isolated node(s):** `infrawatch-agent`, `infrawatch-api`, `infrawatch-demo-app`, `infrawatch-worker`, `infrawatch-workspace` (+54 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 948 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **31 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `record()` connect `record` to `runbooks.py`, `Capability`, `json`, `attachments.py`, `test_importer.py`, `silences.py`, `auth.py`, `channels.py`, `dashboards.py`, `change_status`, `infrawatch_api/slos.py`, `hosts.py`, `drafts.py`, `infrawatch_api/oncall.py`?**
  _High betweenness centrality (0.023) - this node is a cross-community bridge._
- **What connects `infrawatch-agent`, `infrawatch-api`, `infrawatch-demo-app` to the rest of the system?**
  _59 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Contributing to InfraWatch` be split into smaller, more focused modules?**
  _Cohesion score 0.11904761904761904 - nodes in this community are weakly interconnected._
- **Why does `get_trace()` connect `traces.py` to `record`, `Capability`, `infrawatch_api/telemetry.py`?**
  _High betweenness centrality (0.012) - this node is a cross-community bridge._
- **Should `InfraWatch 2.0 README overview` be split into smaller, more focused modules?**
  _Cohesion score 0.07007575757575757 - nodes in this community are weakly interconnected._
- **Why does `react` connect `getJson` to `drafts/page.tsx`, `react`, `dashboard.tsx`, `runbook.tsx`, `logs/explorer.tsx`, `vitest`, `live.ts`, `alert-rules/page.tsx`, `Incident`, `explorer.tsx`, `postJson`, `incident.tsx`, `hosts.ts`, `next`, `oncall/page.tsx`, `silences/page.tsx`, `uptime/page.tsx`, `react`?**
  _High betweenness centrality (0.011) - this node is a cross-community bridge._
- **Should `ADR 0011: Authentication and tokens` be split into smaller, more focused modules?**
  _Cohesion score 0.13071895424836602 - nodes in this community are weakly interconnected._