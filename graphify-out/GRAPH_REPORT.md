# Graph Report - Great-Observations  (2026-12-18)

## Corpus Check
- 368 files · ~168,869 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 21 file(s) not represented in the graph (top: (none) 10, .typed 5, .css 2)

## Summary
- 3239 nodes · 7646 edges · 205 communities (154 shown, 51 thin omitted)
- Extraction: 95% EXTRACTED · 5% INFERRED · 0% AMBIGUOUS · INFERRED: 398 edges (avg confidence: 0.92)
- Token cost: 222,340 input · 0 output

## Graph Freshness
- Built from commit: `ef7e9c28`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- incidents.py
- Contributing to InfraWatch
- InfraWatch 2.0 README overview
- channels.py
- ADR 0011: Authentication and tokens
- TypeScript Compiler Options
- gateway
- with
- interval
- args
- attachments.py
- Workflow Permissions
- volumes
- query.py
- ci.yml
- CI Web Job
- Sample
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
- Direction
- Workspace Root
- init-infrawatch.sh
- infrawatch_api/telemetry.py
- otlp_logs
- jobs
- test_ingest_auth.py
- logs.py
- rca.tsx
- dashboards.py
- stack.ts
- migrate
- oncall/page.tsx
- Architecture decision records index
- explore.ts
- hosts.ts
- incident.tsx
- Components
- Status
- check-audit.sh
- uptime/page.tsx
- infrawatch_api/oncall.py
- ci-passed
- check-telemetry.sh
- environment
- worker
- drafts/page.tsx
- accounts.py
- agent
- test_otlp.py
- environment
- traces.py
- logs/explorer.tsx
- Phase 1 implementation plan
- silences.py
- dashboard.tsx
- timers
- check-incidents.sh
- scripts
- infrawatch_api/main.py
- check-auth.sh
- infrawatch_worker/__main__.py
- vitest
- FakeSocket
- check-notifications.sh
- infrawatch_demo_app/main.py
- next
- getJson
- check-escalation.sh
- check-alerts.sh
- InfraWatch 2.0: Phase 2 implementation plan
- mail.py
- check-hosts.sh
- assist.py
- react
- check-alert-baseline.sh
- check-dashboard.sh
- check-attachments.sh
- hooks.py
- json
- 0025. LLM provider interface, with Claude as the default model
- ADR 0008: Job queue and transactional outbox in PostgreSQL
- runbook.tsx
- migrate
- series_attrs
- Capability
- check-runbooks.sh
- Product
- check-query.sh
- check-ai.sh
- apm.py
- importer.py
- check-otlp.sh
- live.ts
- _figures
- Facts
- ai.py
- vitest
- threading
- check-channels.sh
- drafts.py
- change
- ADR 0016: Continuous integration and container builds
- chat.py
- check-audit-coverage.sh
- 0026. Local embeddings stored in pgvector
- report-metrics.sh
- runbooks.py
- slo.py
- 0027. Shadow mode and the accuracy gate
- alerts.py
- ADR 0009: WebSockets for real-time updates
- alerting.py
- infrawatch_core/rca.py
- check-alerting.sh
- collections_abc
- trace.tsx
- 0024. SLOs, error budgets and uptime checks
- 0023. Rule editing, log rules, silences and signed webhooks
- auth.py
- sqlalchemy
- time-picker.tsx
- drafting.py
- health.py
- react
- alert-rules/page.tsx
- search.tsx
- infrawatch_agent/__main__.py
- check-live.py
- collector.py
- pytest
- infrawatch_core/uptime.py
- Comparator
- silences/page.tsx
- 0018-otlp-ingest-and-label-model.md
- sqlalchemy_dialects
- test_demo_app_faults.py
- check-logs.sh
- test_hooks.py
- current_user_id
- test_slos.py
- dependencies
- check-traces.sh
- x-python-health
- sqlalchemy_ext_asyncio
- storage.py
- _resource
- test_drafting.py
- test_auth.py
- route.test.ts
- worker/tests/test_uptime.py
- sniff
- 0020_dashboards.py
- _safe_name
- env.py
- check-uptime-slo.sh
- status_error
- Reporter
- 0018_rollup_seen.py
- 0024_slos_uptime.py
- explorer.test.tsx
- HealthHandler
- HealthHandler
- 0004_access_requests_and_audit.py
- 0006_incidents.py
- os
- 0007_checklists_and_sla.py
- eslint.config.mjs
- 0010_escalation.py
- 0012_runbooks.py
- 0014_anomaly_rules_and_proposals.py
- 0015_dashboard_layouts.py
- 0027_ai_requests_and_updates.py

## God Nodes (most connected - your core abstractions)
1. `getJson()` - 74 edges
2. `record()` - 65 edges
3. `react` - 63 edges
4. `Capability` - 40 edges
5. `vitest` - 39 edges
6. `postJson()` - 36 edges
7. `require()` - 32 edges
8. `next` - 31 edges
9. `Architecture decision records index` - 30 edges
10. `useUserInvalid()` - 29 edges

## Surprising Connections (you probably didn't know these)
- `Decision` --references--> `Provider`  [INFERRED]
  docs/adr/0025-llm-provider-interface-and-claude.md → packages/core/src/infrawatch_core/rca.py
- `test_every_role_has_a_demo_user()` --uses--> `Role`  [INFERRED]
  apps/api/tests/test_seed_data.py → packages/core/src/infrawatch_core/roles.py
- `WebSocket gateway` --implements--> `infrawatch-api FastAPI service`  [INFERRED]
  docs/adr/0009-websockets-for-real-time-updates.md → apps/api/README.md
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

## Communities (205 total, 51 thin omitted)

### Community 0 - "incidents.py"
Cohesion: 0.09
Nodes (44): load_roles(), publish(), add_checklist_item(), add_team(), assign(), AssigneeIn, change_severity(), change_status() (+36 more)

### Community 1 - "Contributing to InfraWatch"
Cohesion: 0.12
Nodes (18): Protect main branch ruleset (ci-passed check), Container image builds for api/worker/agent/demo/web, Contributing to InfraWatch, Development prerequisites (uv, Node 22, Docker 27, Git), Web CI checks (npm lint, typecheck, test), Working practices (branches, commits, server-side enforcement), M0 Repository foundation and CI, M10 Phase 1 hardening and release (+10 more)

### Community 2 - "InfraWatch 2.0 README overview"
Cohesion: 0.07
Nodes (30): Compose architecture and principal data entities, Full agreed decision register, Four-stage flow original description, Incident lifecycle and transitions, InfraWatch 2.0 project context, Role/capability permission matrix, Phasing P1/P2/P3 and acceptance checks, Runbook process and controlled taxonomy (+22 more)

### Community 3 - "channels.py"
Cohesion: 0.15
Nodes (14): add_channel(), change_channel(), Channel, ChannelChange, ChannelIn, _check_url(), delete_channel(), list_channels() (+6 more)

### Community 4 - "ADR 0011: Authentication and tokens"
Cohesion: 0.13
Nodes (18): infrawatch-agent package, infrawatch-api FastAPI service, infrawatch-demo-app, Short-lived access JWT (15 min), Argon2id password hashing, ADR 0011: Authentication and tokens, HMAC-SHA256 webhook signatures, Per-agent API key (+10 more)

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
Cohesion: 0.18
Nodes (29): healthcheck, healthcheck, healthcheck, healthcheck, healthcheck, image, volumes, healthcheck (+21 more)

### Community 9 - "args"
Cohesion: 0.08
Nodes (37): build, hostname, image, volumes, build, hostname, image, volumes (+29 more)

### Community 10 - "attachments.py"
Cohesion: 0.17
Nodes (12): _add(), attach_file(), attach_logs(), attach_note(), attach_snapshot(), Attachment, download_file(), list_attachments() (+4 more)

### Community 11 - "Workflow Permissions"
Cohesion: 0.29
Nodes (7): secrets, permissions, contents, pull-requests, name, permissions, runs-on

### Community 12 - "volumes"
Cohesion: 0.33
Nodes (6): volumes, agent-2-buffer, agent-3-buffer, agent-buffer, db-data, objectstore-data

### Community 13 - "query.py"
Cohesion: 0.11
Nodes (10): plan(), query_labels(), query_metrics(), statement(), ago(), test_a_given_step_rounds_up_to_the_sources_resolution(), test_about_300_points_and_the_step_picks_the_source(), test_p95_reads_raw_samples_for_at_most_a_day() (+2 more)

### Community 14 - "ci.yml"
Cohesion: 0.20
Nodes (9): concurrency, cancel-in-progress, group, name, on, pull_request, push, branches (+1 more)

### Community 15 - "CI Web Job"
Cohesion: 0.29
Nodes (7): run, web, working-directory, defaults, name, runs-on, steps

### Community 16 - "Sample"
Cohesion: 0.15
Nodes (16): Buffer, Sample, collect_forever(), deliver_forever(), flush(), main(), post(), CountingCollector (+8 more)

### Community 18 - "check-anomaly.sh"
Cohesion: 0.38
Nodes (10): auto(), cleanup(), code(), fail(), fault(), propose(), check-anomaly.sh script, sql() (+2 more)

### Community 19 - "steps"
Cohesion: 0.22
Nodes (10): steps, E2E_BASE_URL, GITHUB_TOKEN, GITLEAKS_ENABLE_COMMENTS, RESULTS, steps, env, if (+2 more)

### Community 20 - "hosts.py"
Cohesion: 0.12
Nodes (14): get_host_health(), HealthLimit, host_detail(), HostAlert, HostDetail, HostSummary, _latest(), list_hosts() (+6 more)

### Community 21 - "Alerting Milestones"
Cohesion: 0.67
Nodes (3): M5 Static alerts and drafts, M9 Anomaly detection and dashboards, Gate G2 Dashboards and alerting (6 checks)

### Community 27 - "API-Core Dependency"
Cohesion: 0.67
Nodes (3): infrawatch-api, infrawatch-core, infrawatch-worker

### Community 40 - "Direction"
Cohesion: 0.17
Nodes (21): Unusual, unusual(), test_a_metric_far_from_its_baseline_is_unusual(), anomalous_since(), centre_and_spread(), Direction, is_anomalous(), robust_z() (+13 more)

### Community 43 - "infrawatch_api/telemetry.py"
Cohesion: 0.12
Nodes (16): change_markers(), ChangeEvent, ChangeMarker, ingest_change(), ingest_logs(), ingest_metrics(), IngestResult, LogBatch (+8 more)

### Community 44 - "otlp_logs"
Cohesion: 0.23
Nodes (7): _body(), _decode(), otlp_logs(), otlp_metrics(), otlp_traces(), _reply(), _time()

### Community 45 - "jobs"
Cohesion: 0.29
Nodes (7): name, runs-on, jobs, compose-smoke, python, name, runs-on

### Community 46 - "test_ingest_auth.py"
Cohesion: 0.06
Nodes (25): app(), client(), signed(), test_change_webhook_rejects_a_bad_signature(), test_change_webhook_rejects_a_body_changed_after_signing(), test_change_webhook_rejects_everything_when_no_secret_is_configured(), test_change_webhook_validates_a_correctly_signed_body(), test_ingest_rejects_everything_when_no_keys_are_configured() (+17 more)

### Community 47 - "logs.py"
Cohesion: 0.09
Nodes (16): bucket_seconds(), Count, Facets, Filters, filters(), log_facets(), log_histogram(), search_logs() (+8 more)

### Community 48 - "rca.tsx"
Cohesion: 0.13
Nodes (21): CauseView(), Cited(), Feedback(), send(), FeedbackProps, Props, Ready(), RootCauses() (+13 more)

### Community 49 - "dashboards.py"
Cohesion: 0.11
Nodes (21): create_dashboard(), Dashboard, DashboardIn, delete_dashboard(), _editable(), get_dashboard(), list_dashboards(), _load() (+13 more)

### Community 50 - "stack.ts"
Cohesion: 0.14
Nodes (12): join(), people, compose(), composeCommand(), email(), Message, PASSWORD, ROOT (+4 more)

### Community 51 - "migrate"
Cohesion: 0.09
Nodes (24): environment, ALERT_EVAL_SECONDS, ANTHROPIC_API_KEY, ANTHROPIC_BASE_URL, DATABASE_URL, DEMO_USER_PASSWORD, INGEST_API_KEYS, JWT_SECRET (+16 more)

### Community 52 - "oncall/page.tsx"
Cohesion: 0.19
Nodes (11): shift(), OnCallPage(), TeamRotation(), shift(), asha, ben, Undelivered(), move() (+3 more)

### Community 53 - "Architecture decision records index"
Cohesion: 0.21
Nodes (10): Audit immutability and non-functional requirements, Python CI checks (ruff, mypy, pytest), Audit table UPDATE/DELETE-rejecting trigger, ADR 0012: Immutable audit log, Architecture decision records index, ADR template (Context, Decision, Consequences), Proposed technical foundations (toolchain, persistence, queue, auth, audit), Audit (section 6.9) (+2 more)

### Community 54 - "explore.ts"
Cohesion: 0.10
Nodes (38): Change, chartOption(), Inks, Kind, Plotted, Point, SeriesChart(), inks (+30 more)

### Community 55 - "hosts.ts"
Cohesion: 0.11
Nodes (29): Host(), key(), latest(), RANGES, HostPage(), COLUMNS, hostPath(), InfrastructurePage() (+21 more)

### Community 56 - "incident.tsx"
Cohesion: 0.13
Nodes (20): Clock(), Act, Incident(), StatusBar(), Task(), Work(), IncidentPage(), IncidentsPage() (+12 more)

### Community 57 - "Components"
Cohesion: 0.07
Nodes (29): Buttons, Cards and sections, Chart series, Charts, Colors, Components, Design System: InfraWatch 2.0, Dialogs (+21 more)

### Community 58 - "Status"
Cohesion: 0.19
Nodes (6): classify(), Move, Severity, Status, TransitionError, test_every_pair_matches_the_lifecycle_table()

### Community 60 - "uptime/page.tsx"
Cohesion: 0.08
Nodes (26): Channel, ChannelsPage(), act(), add(), HINTS, Kind, KINDS, PAGES_FOR (+18 more)

### Community 61 - "infrawatch_api/oncall.py"
Cohesion: 0.07
Nodes (30): list_on_call(), on_call_now(), Person, RotationIn, RotationOut, rotations(), set_rotation(), TeamOnCall (+22 more)

### Community 62 - "ci-passed"
Cohesion: 0.25
Nodes (9): if, name, needs, runs-on, steps, ci-passed, steps, name (+1 more)

### Community 63 - "check-telemetry.sh"
Cohesion: 0.31
Nodes (7): api(), fault(), check-telemetry.sh script, sql(), utc_now(), wait_for_points_since(), wait_until()

### Community 64 - "environment"
Cohesion: 0.33
Nodes (6): RUSTFS_ACCESS_KEY, RUSTFS_ADDRESS, RUSTFS_CONSOLE_ADDRESS, RUSTFS_CONSOLE_ENABLE, RUSTFS_SECRET_KEY, environment

### Community 65 - "worker"
Cohesion: 0.29
Nodes (7): depends_on, migrate, condition, worker, build, depends_on, image

### Community 66 - "drafts/page.tsx"
Cohesion: 0.25
Nodes (12): Chart(), AlertFigure(), PointsFigure(), DraftCard(), raise(), send(), DraftsPage(), describe() (+4 more)

### Community 67 - "accounts.py"
Cohesion: 0.17
Nodes (12): require(), check(), AccessRequestIn, ApprovalIn, approve_request(), create_user(), _create_user(), pending_requests() (+4 more)

### Community 68 - "agent"
Cohesion: 0.43
Nodes (8): environment, environment, environment, environment, AGENT_SERVICE, CHANGE_WEBHOOK_SECRET, INGEST_API_KEY, INGEST_URL

### Community 69 - "test_otlp.py"
Cohesion: 0.09
Nodes (11): bucket_quantile(), log_level(), metric_points(), client(), test_bucket_quantile_edges(), test_gauge_and_sum_points_keep_their_value(), test_histograms_become_count_sum_and_an_interpolated_p95(), test_log_level_from_severity() (+3 more)

### Community 70 - "environment"
Cohesion: 0.40
Nodes (5): environment, DB_APP_PASSWORD, DB_OWNER_PASSWORD, POSTGRES_INITDB_ARGS, POSTGRES_PASSWORD

### Community 71 - "traces.py"
Cohesion: 0.13
Nodes (7): LogLine, get_trace(), search_traces(), Span, Trace, TraceSummary, window()

### Community 72 - "logs/explorer.tsx"
Cohesion: 0.11
Nodes (28): FILTER_NAMES, LogsExplorer(), older(), search(), FacetList(), Group(), Props, LogsPage() (+20 more)

### Community 73 - "Phase 1 implementation plan"
Cohesion: 0.11
Nodes (17): Next.js agent rules (AGENTS.md), InfraWatch web application (Next.js), AI layer two-tier design, Items resolved on 2026-11-09 (G6.3 target, G9.1 coverage, demo teams, agent, WebSocket), Simple panel builder with persistent layout, 0017. Object storage with RustFS, Consequences, Context (+9 more)

### Community 74 - "silences.py"
Cohesion: 0.17
Nodes (7): add_silence(), expire_silence(), list_silences(), Silence, SilenceIn, window_problem(), test_a_silence_window_is_checked()

### Community 75 - "dashboard.tsx"
Cohesion: 0.09
Nodes (32): DashboardView(), addPanel(), duplicate(), exportFile(), save(), Draft, Editing, cpu (+24 more)

### Community 76 - "timers"
Cohesion: 0.23
Nodes (12): Policy, Timer, _timer(), timers(), at(), test_a_late_acknowledgement_stays_breached(), test_a_regression_to_raised_does_not_restart_the_acknowledge_clock(), test_a_reopen_restarts_the_resolve_clock_from_raised() (+4 more)

### Community 77 - "check-incidents.sh"
Cohesion: 0.38
Nodes (9): code(), expect(), fail(), move(), post(), check-incidents.sh script, team_of(), token() (+1 more)

### Community 78 - "scripts"
Cohesion: 0.20
Nodes (10): scripts, build, dev, e2e, lint, start, test, test:coverage (+2 more)

### Community 79 - "infrawatch_api/main.py"
Cohesion: 0.14
Nodes (7): create_app(), health(), HealthResponse, lifespan(), similar_incidents(), SimilarIncident, SimilarOut

### Community 81 - "infrawatch_worker/__main__.py"
Cohesion: 0.06
Nodes (15): embed_pending(), local_model(), _model(), main(), periodic(), run(), analyse_next(), record() (+7 more)

### Community 82 - "vitest"
Cohesion: 0.10
Nodes (26): devDependencies, jsdom@^29.1.1, @testing-library/dom@^10.4.2, @testing-library/react@^16.3.3, @types/node@^22.20.5, @types/react@^19, @types/react-dom@^19, typescript@^5 (+18 more)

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
Cohesion: 0.09
Nodes (39): AccessRequestsPage(), Decision(), approve(), reject(), Pending, ROLES, Policy, Added (+31 more)

### Community 88 - "check-escalation.sh"
Cohesion: 0.40
Nodes (8): as(), backdate(), escalations(), fail(), raise(), check-escalation.sh script, sql(), token()

### Community 89 - "check-alerts.sh"
Cohesion: 0.44
Nodes (7): cleanup(), fail(), fault(), check-alerts.sh script, sql(), token(), wait_for()

### Community 90 - "InfraWatch 2.0: Phase 2 implementation plan"
Cohesion: 0.14
Nodes (13): 1. Scope, 2. Decisions confirmed on 2026-12-13, 3. Technical approach, 4. Milestones, 5. Check coverage summary, 6. Risks and mitigations, 7. Progress, InfraWatch 2.0: Phase 2 implementation plan (+5 more)

### Community 91 - "mail.py"
Cohesion: 0.11
Nodes (8): deliver(), message(), retry_delay(), smtp_sender(), row(), test_no_cc_header_when_nobody_is_on_call(), test_retries_back_off_from_thirty_seconds_to_an_hour(), test_the_message_carries_group_to_on_call_cc_and_a_stable_id()

### Community 92 - "check-hosts.sh"
Cohesion: 0.36
Nodes (6): fail(), hosts(), check-hosts.sh script, status_of(), token(), wait_for()

### Community 93 - "assist.py"
Cohesion: 0.14
Nodes (12): ask_for_draft(), ask_for_threshold(), Asked, _asked(), _facts(), latest_threshold_request(), list_updates(), _may_draft() (+4 more)

### Community 94 - "react"
Cohesion: 0.14
Nodes (26): echarts@^6.1.0, Canvas(), LatencyHeatmap(), ServiceGraph(), ServiceMapPage(), ServiceMapView(), COLUMNS, FiguresTable() (+18 more)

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
Cohesion: 0.13
Nodes (11): check_address(), deliver(), enqueue(), http_post(), queue_alert(), RefusedAddressError, _send(), signature() (+3 more)

### Community 100 - "json"
Cohesion: 0.08
Nodes (22): _Cause, Claude, _effort(), facts_prompt(), prompt(), provider_from_env(), Ranking, rule_prompt() (+14 more)

### Community 101 - "0025. LLM provider interface, with Claude as the default model"
Cohesion: 0.40
Nodes (4): 0025. LLM provider interface, with Claude as the default model, Consequences, Context, Decision

### Community 102 - "ADR 0008: Job queue and transactional outbox in PostgreSQL"
Cohesion: 0.16
Nodes (12): infrawatch-worker package, Outbox idempotency key, ADR 0008: Job queue and transactional outbox in PostgreSQL, Scheduled periodic tasks, SELECT FOR UPDATE SKIP LOCKED job claim, InfraWatch incident ticketing as system of record, Optional ServiceNow Table API synchronisation, ADR 0013: Standalone ticketing with optional ServiceNow sync (+4 more)

### Community 103 - "runbook.tsx"
Cohesion: 0.12
Nodes (25): SlaPolicyPage(), Done, RunbookForm(), RunbookPanel(), TEXT_FIELDS, VersionView(), SAYS, SimilarIncidents() (+17 more)

### Community 104 - "migrate"
Cohesion: 0.29
Nodes (7): condition, db, command, depends_on, image, restart, migrate

### Community 105 - "series_attrs"
Cohesion: 0.22
Nodes (7): bounded(), series_attrs(), store_logs(), store_samples(), touch_host(), test_a_series_is_labelled_with_its_host_but_not_the_rest_of_the_resource(), test_attributes_are_bounded_before_storage()

### Community 106 - "Capability"
Cohesion: 0.18
Nodes (22): allows(), Capability, permits(), Relation, Scope, scopes(), Role, test_assignment_needs_a_lead_unless_incident_commander() (+14 more)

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
Cohesion: 0.30
Nodes (13): answered(), code(), fail(), field(), import(), outbox(), rca_of(), restore() (+5 more)

### Community 111 - "apm.py"
Cohesion: 0.14
Nodes (16): apdex(), build_map(), Cell, Edge, Figures, figures(), Node, _range() (+8 more)

### Community 112 - "importer.py"
Cohesion: 0.11
Nodes (14): ImportRow, main(), go(), parse(), reasons(), run(), _store(), RunbookIn (+6 more)

### Community 113 - "check-otlp.sh"
Cohesion: 0.39
Nodes (5): fail(), gauge(), post(), check-otlp.sh script, sql()

### Community 114 - "live.ts"
Cohesion: 0.22
Nodes (12): LoginPage(), submit(), ALL, backoff(), OUTAGE, RESTORED, session, useLive() (+4 more)

### Community 115 - "_figures"
Cohesion: 0.15
Nodes (16): add_slo(), _audit(), change_slo(), _conflict(), delete_slo(), _fields(), _figures(), get_slo() (+8 more)

### Community 116 - "Facts"
Cohesion: 0.10
Nodes (13): update_prompt(), Drafter, Facts, RuleDrafter, RuleFacts, runbook_by_rules(), RunbookDraft, update_by_rules() (+5 more)

### Community 117 - "ai.py"
Cohesion: 0.17
Nodes (14): AiSettings, _allowed(), CauseOut, EvidenceOut, FeedbackIn, get_ai_settings(), get_rca(), give_feedback() (+6 more)

### Community 118 - "vitest"
Cohesion: 0.07
Nodes (21): AiSettingsPage(), gate(), Score, Settings, share(), settings, answer(), auto (+13 more)

### Community 119 - "threading"
Cohesion: 0.12
Nodes (8): stop_process(), base_url(), test_health_reports_ok(), test_unknown_path_is_not_found(), site(), base_url(), test_health_reports_ok(), test_unknown_path_is_not_found()

### Community 120 - "check-channels.sh"
Cohesion: 0.35
Nodes (8): add(), cleanup(), fail(), rule(), check-channels.sh script, sql(), token(), wait_for_post()

### Community 121 - "drafts.py"
Cohesion: 0.10
Nodes (28): record(), AlertingSettings, AlertRule, AlertRuleChange, AlertRuleIn, create_rule(), decide_proposal(), delete_rule() (+20 more)

### Community 122 - "change"
Cohesion: 0.15
Nodes (9): change(), add_check(), change_check(), delete_check(), list_checks(), _one(), _save(), UptimeCheck (+1 more)

### Community 123 - "ADR 0016: Continuous integration and container builds"
Cohesion: 0.50
Nodes (5): Branch protection on main, ci-passed aggregate status check, ADR 0016: Continuous integration and container builds, GitHub Actions ci.yml workflow, gitleaks secret history scan

### Community 124 - "chat.py"
Cohesion: 0.16
Nodes (17): at_least(), ChatKind, _looks_public(), Page, payload(), public_address(), url_problem(), test_a_channel_is_paged_for_its_minimum_severity_and_worse() (+9 more)

### Community 125 - "check-audit-coverage.sh"
Cohesion: 0.83
Nodes (3): fail(), check-audit-coverage.sh script, sql()

### Community 126 - "0026. Local embeddings stored in pgvector"
Cohesion: 0.40
Nodes (4): 0026. Local embeddings stored in pgvector, Consequences, Context, Decision

### Community 128 - "runbooks.py"
Cohesion: 0.13
Nodes (13): get_runbook(), _latest(), Review, review_runbook(), ReviewIn, RunbookOut, search_runbooks(), SearchHit (+5 more)

### Community 129 - "slo.py"
Cohesion: 0.15
Nodes (12): attainment(), budget_left(), burn(), burn_ratios(), window_burn(), steady(), test_a_fast_burn_fires_and_stops_soon_after_it_does(), test_a_healthy_service_stays_well_under_firing() (+4 more)

### Community 131 - "0027. Shadow mode and the accuracy gate"
Cohesion: 0.40
Nodes (4): 0027. Shadow mode and the accuracy gate, Consequences, Context, Decision

### Community 132 - "alerts.py"
Cohesion: 0.27
Nodes (8): _absent(), _budget_burn(), evaluate(), _fire(), _live_series(), _log_lines(), _samples(), _watch_unruled()

### Community 133 - "ADR 0009: WebSockets for real-time updates"
Cohesion: 0.29
Nodes (8): Bounded per-connection send queue (100 msgs), 20-second WebSocket heartbeat, Incident event sequence number, WebSocket gateway, ADR 0009: WebSockets for real-time updates, ADR 0010: Event fan-out with LISTEN/NOTIFY, Incident event log, PostgreSQL LISTEN/NOTIFY channel

### Community 134 - "alerting.py"
Cohesion: 0.23
Nodes (13): breaches(), firing_since(), rolling_counts(), Rule, end(), series(), test_a_breach_lasting_the_duration_fires_from_its_first_sample(), test_a_breach_shorter_than_the_duration_does_not_fire() (+5 more)

### Community 135 - "infrawatch_core/rca.py"
Cohesion: 0.20
Nodes (13): Cause, checked(), Evidence, Kind, rank_by_rules(), RuleBased, categories(), test_a_deploy_outranks_the_dependency_it_broke() (+5 more)

### Community 136 - "check-alerting.sh"
Cohesion: 0.33
Nodes (8): alerts(), cleanup(), error_lines(), fail(), field(), check-alerting.sh script, sql(), token()

### Community 137 - "collections_abc"
Cohesion: 0.10
Nodes (11): collect(), _latest(), _minutes(), may_close(), missing(), RootCause, Runbook, test_a_complete_runbook_misses_nothing() (+3 more)

### Community 138 - "trace.tsx"
Cohesion: 0.17
Nodes (12): LogRow(), TracePage(), SpanRow(), at(), span(), trace(), TraceView(), Placed (+4 more)

### Community 139 - "0024. SLOs, error budgets and uptime checks"
Cohesion: 0.40
Nodes (4): 0024. SLOs, error budgets and uptime checks, Consequences, Context, Decision

### Community 140 - "0023. Rule editing, log rules, silences and signed webhooks"
Cohesion: 0.40
Nodes (4): 0023. Rule editing, log rules, silences and signed webhooks, Consequences, Context, Decision

### Community 141 - "auth.py"
Cohesion: 0.23
Nodes (10): check_password(), _hash_refresh(), login(), LoginRequest, logout(), Me, refresh(), _require_csrf_header() (+2 more)

### Community 142 - "sqlalchemy"
Cohesion: 0.15
Nodes (7): upgrade(), upgrade(), upgrade(), upgrade(), downgrade(), upgrade(), upgrade()

### Community 143 - "time-picker.tsx"
Cohesion: 0.23
Nodes (14): Changes, PickerProps, RangeForm(), useWindow(), namedRange(), RANGES, readWindow(), REFRESHES (+6 more)

### Community 145 - "drafting.py"
Cohesion: 0.18
Nodes (6): answer_next(), facts_from(), _propose(), publish(), AI, test_stored_facts_come_back_as_they_went_in()

### Community 146 - "health.py"
Cohesion: 0.24
Nodes (10): HealthSettings, assess(), Health, Limit, Thresholds, test_a_calm_host_is_ok_with_no_reasons(), test_a_silent_host_is_down_whatever_its_last_readings(), test_load_is_judged_per_core_and_only_when_the_cores_are_known() (+2 more)

### Community 147 - "react"
Cohesion: 0.12
Nodes (17): nextConfig, BudgetMeter(), SloPage(), SloView(), SlosPage(), availability, empty, spent (+9 more)

### Community 148 - "alert-rules/page.tsx"
Cohesion: 0.11
Nodes (24): AlertRulesPage(), condition(), Proposal, Settings, span(), DIRECTIONS, Kind, KINDS (+16 more)

### Community 149 - "search.tsx"
Cohesion: 0.21
Nodes (11): SortableHead(), TracesPage(), COLUMNS, SEARCHED, replace, TraceSearch(), search(), names (+3 more)

### Community 150 - "infrawatch_agent/__main__.py"
Cohesion: 0.17
Nodes (5): Collector, backoff_delay(), StopReadingsError, test_backoff_stays_between_one_and_sixty_seconds(), test_collector_reports_whole_host_and_labelled_per_disk_readings()

### Community 151 - "check-live.py"
Cohesion: 0.25
Nodes (7): call(), fail(), main(), change(), receive(), token(), watch()

### Community 152 - "collector.py"
Cohesion: 0.17
Nodes (5): host_name(), inventory(), label(), mountpoints(), test_inventory_names_the_host_after_otel_conventions()

### Community 153 - "pytest"
Cohesion: 0.20
Nodes (7): parse_cursor(), test_a_cursor_needs_a_zoned_time_and_a_line_id(), test_a_cursor_reads_back_the_line_it_names(), test_about_sixty_bars_in_whole_seconds(), test_filters_refuse_a_backwards_range_and_a_malformed_match(), test_a_log_line_names_its_trace_in_otlp_hex(), test_a_range_ends_now_unless_given_and_spans_at_most_the_week_kept()

### Community 154 - "infrawatch_core/uptime.py"
Cohesion: 0.19
Nodes (7): probe_address_ok(), probe_url_problem(), status_ok(), test_an_answer_is_up_when_its_status_is_expected(), test_internal_and_public_hosts_may_be_probed(), test_metadata_addresses_and_odd_urls_are_refused(), test_resolved_addresses_are_judged_the_same_way()

### Community 155 - "Comparator"
Cohesion: 0.27
Nodes (7): Comparator, Proposal, Recommender, Statistical, test_a_steady_metric_still_gets_a_proposal_scaled_to_its_level(), test_no_proposal_without_enough_history_or_any_scale(), test_the_proposal_sits_well_clear_of_the_history_on_the_rule_side()

### Community 156 - "silences/page.tsx"
Cohesion: 0.19
Nodes (10): HOURS, Rule, scope(), Silence, SilencesPage(), act(), add(), state() (+2 more)

### Community 157 - "0018-otlp-ingest-and-label-model.md"
Cohesion: 0.09
Nodes (18): ADR 0014: Defer full dashboard builder to Phase 3, Prebuilt health dashboard per service (Phase 1), 0018. OpenTelemetry ingest and the label model, Consequences, Context, Decision, 0019. Rollups, retention and query sources, Consequences (+10 more)

### Community 158 - "sqlalchemy_dialects"
Cohesion: 0.15
Nodes (4): upgrade(), upgrade(), upgrade(), upgrade()

### Community 159 - "test_demo_app_faults.py"
Cohesion: 0.16
Nodes (7): FaultActiveError, Faults, summarise(), test_cpu_spike_starts_burners_and_stop_ends_them(), test_only_one_fault_runs_at_a_time_and_it_expires(), test_summarise_of_an_empty_window_has_no_latency(), test_summarise_reports_rate_errors_and_p95()

### Community 160 - "check-logs.sh"
Cohesion: 0.33
Nodes (6): cursor(), fail(), get(), send(), check-logs.sh script, token()

### Community 161 - "test_hooks.py"
Cohesion: 0.24
Nodes (7): describe(), rule(), sink(), test_a_log_page_counts_lines_and_a_webhook_gets_the_alert_as_fields(), test_a_threshold_page_names_the_series_and_its_reading(), test_absence_and_anomaly_pages_say_what_happened(), test_an_slo_page_says_how_much_faster_the_budget_burns_than_allowed()

### Community 162 - "current_user_id"
Cohesion: 0.26
Nodes (6): current_user_id(), issue_access_token(), me(), read_access_token(), test_access_token_is_accepted_until_it_expires(), test_access_token_with_another_secret_or_algorithm_is_refused()

### Community 163 - "test_slos.py"
Cohesion: 0.33
Nodes (4): slo(), test_an_audit_change_names_only_what_changed(), test_the_objective_says_the_promise_in_words(), test_the_state_reads_spent_before_burning()

### Community 164 - "dependencies"
Cohesion: 0.40
Nodes (5): dependencies, next@16.4.5, react@19.3.0, react-dom@19.3.0, react-dom

### Community 165 - "check-traces.sh"
Cohesion: 0.46
Nodes (7): fail(), fault(), first_trace(), get(), check-traces.sh script, since(), token()

### Community 166 - "x-python-health"
Cohesion: 0.29
Nodes (7): x-python-health, interval, retries, start_interval, start_period, test, timeout

### Community 167 - "sqlalchemy_ext_asyncio"
Cohesion: 0.17
Nodes (8): DemoCheck, DemoRule, DemoService, DemoSlo, DemoUser, main(), seed(), test_every_role_has_a_demo_user()

### Community 169 - "storage.py"
Cohesion: 0.27
Nodes (6): _bucket(), _client(), get(), _get(), put(), _put()

### Community 170 - "_resource"
Cohesion: 0.24
Nodes (5): _attrs(), _hex_to_base64(), _native(), _resource(), test_json_trace_ids_are_read_as_hex_as_the_otlp_spec_says()

### Community 171 - "test_drafting.py"
Cohesion: 0.36
Nodes (6): claude(), Fake, test_a_refused_draft_is_unavailable(), test_the_runbook_draft_is_asked_with_every_fact_as_data_at_draft_effort(), test_the_threshold_is_proposed_from_a_summary_and_thin_history_costs_nothing(), test_the_update_draft_is_given_status_and_impact_but_no_notes_or_analysis()

### Community 172 - "test_auth.py"
Cohesion: 0.27
Nodes (5): client(), test_app_refuses_to_start_with_a_short_secret(), test_me_needs_a_bearer_token(), test_password_round_trip_and_missing_hash(), test_refresh_and_logout_need_the_csrf_header()

### Community 175 - "worker/tests/test_uptime.py"
Cohesion: 0.15
Nodes (11): _check_address(), http_probe(), _NoRedirects, Result, check(), test_a_2xx_answer_is_up_and_timed(), test_a_metadata_address_is_refused_before_anything_is_sent(), test_a_redirect_is_not_followed_so_3xx_can_be_expected() (+3 more)

### Community 179 - "sniff"
Cohesion: 0.36
Nodes (3): sniff(), test_allowed_files_are_recognised_by_their_bytes(), test_everything_else_is_refused()

### Community 183 - "check-uptime-slo.sh"
Cohesion: 0.26
Nodes (10): add(), drafts(), fail(), field(), last(), nanos(), check-uptime-slo.sh script, sql() (+2 more)

### Community 184 - "status_error"
Cohesion: 0.40
Nodes (4): status_error(), malformed(), unavailable(), hanging_post()

### Community 185 - "Reporter"
Cohesion: 0.10
Nodes (18): _attrs(), Checkout, new_ids(), now(), Reporter, resource_spans(), sign(), trace_spans() (+10 more)

### Community 186 - "0018_rollup_seen.py"
Cohesion: 0.60
Nodes (3): downgrade(), rollups(), upgrade()

### Community 188 - "explorer.test.tsx"
Cohesion: 0.50
Nodes (4): drawn, replace, series(), stubApi()

### Community 194 - "os"
Cohesion: 0.23
Nodes (3): main(), _NoHealthFilter, main()

### Community 196 - "eslint.config.mjs"
Cohesion: 0.33
Nodes (5): eslintConfig, eslint@^9.39.5, eslint-config-next@16.4.5, eslint, eslint-config-next

## Knowledge Gaps
- **59 isolated node(s):** `infrawatch-api`, `infrawatch-worker`, `infrawatch-agent`, `infrawatch-demo-app`, `infrawatch-workspace` (+54 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1027 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **51 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Architecture decision records index` connect `Architecture decision records index` to `Contributing to InfraWatch`, `InfraWatch 2.0 README overview`, `0027. Shadow mode and the accuracy gate`, `ADR 0011: Authentication and tokens`, `ADR 0009: WebSockets for real-time updates`, `ADR 0008: Job queue and transactional outbox in PostgreSQL`, `0025. LLM provider interface, with Claude as the default model`, `Phase 1 implementation plan`, `0024. SLOs, error budgets and uptime checks`, `0023. Rule editing, log rules, silences and signed webhooks`, `ADR 0016: Continuous integration and container builds`, `0018-otlp-ingest-and-label-model.md`, `0026. Local embeddings stored in pgvector`?**
  _High betweenness centrality (0.078) - this node is a cross-community bridge._
- **What connects `infrawatch-api`, `infrawatch-worker`, `infrawatch-agent` to the rest of the system?**
  _59 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `incidents.py` be split into smaller, more focused modules?**
  _Cohesion score 0.0865424430641822 - nodes in this community are weakly interconnected._
- **Why does `Provider` connect `infrawatch_worker/__main__.py` to `drafting.py`, `collections_abc`, `0025. LLM provider interface, with Claude as the default model`, `infrawatch_core/rca.py`?**
  _High betweenness centrality (0.077) - this node is a cross-community bridge._
- **Should `Contributing to InfraWatch` be split into smaller, more focused modules?**
  _Cohesion score 0.11904761904761904 - nodes in this community are weakly interconnected._
- **Why does `Decision` connect `0025. LLM provider interface, with Claude as the default model` to `infrawatch_worker/__main__.py`?**
  _High betweenness centrality (0.076) - this node is a cross-community bridge._
- **Should `InfraWatch 2.0 README overview` be split into smaller, more focused modules?**
  _Cohesion score 0.07007575757575757 - nodes in this community are weakly interconnected._