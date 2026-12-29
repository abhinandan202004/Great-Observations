# Graph Report - Great-Observations  (2026-12-29)

## Corpus Check
- 402 files · ~189,876 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 22 file(s) not represented in the graph (top: (none) 11, .typed 5, .css 2)

## Summary
- 3596 nodes · 8377 edges · 210 communities (155 shown, 55 thin omitted)
- Extraction: 95% EXTRACTED · 5% INFERRED · 0% AMBIGUOUS · INFERRED: 400 edges (avg confidence: 0.91)
- Token cost: 222,340 input · 0 output

## Graph Freshness
- Built from commit: `a8ce4039`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- incidents.py
- Contributing to InfraWatch
- InfraWatch 2.0 README overview
- channels.py
- ADR 0011: Authentication and tokens
- TypeScript Compiler Options
- auth.py
- with
- interval
- args
- attachments.py
- Workflow Permissions
- options
- infrawatch_worker/servicenow.py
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
- chat.py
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
- Direction
- infrawatch-api FastAPI service
- explore.ts
- hosts.ts
- incident.tsx
- Components
- Status
- check-audit.sh
- channels/page.tsx
- infrawatch_api/oncall.py
- ci-passed
- check-telemetry.sh
- environment
- healthcheck
- drafts/page.tsx
- benchmark.py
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
- similar.py
- check-auth.sh
- infrawatch_worker/__main__.py
- vitest
- Deploying InfraWatch on one server
- check-notifications.sh
- infrawatch_demo_app/main.py
- next
- api.ts
- check-escalation.sh
- check-alerts.sh
- similar.ts
- mail.py
- check-hosts.sh
- assist.py
- service.tsx
- record
- check-alert-baseline.sh
- check-dashboard.sh
- check-attachments.sh
- hooks.py
- pytest
- 0025. LLM provider interface, with Claude as the default model
- ADR 0008: Job queue and transactional outbox in PostgreSQL
- query.py
- migrate
- live.py
- policy.py
- check-runbooks.sh
- Product
- check-query.sh
- check-ai.sh
- apm.py
- importer.py
- check-otlp.sh
- live.ts
- infrawatch_api/slos.py
- collections_abc
- ai.py
- oncall/page.tsx
- test_live.py
- check-channels.sh
- infrawatch_api/drafts.py
- alerts.py
- seed.py
- time-picker.tsx
- check-audit-coverage.sh
- 0026. Local embeddings stored in pgvector
- report-metrics.sh
- runbooks.py
- updates.tsx
- 0027. Shadow mode and the accuracy gate
- test_auth.py
- Architecture decision records index
- RCA benchmark: rules, 2026-12-23
- infrawatch_core/rca.py
- check-alerting.sh
- Reporter
- react
- 0024. SLOs, error budgets and uptime checks
- 0023. Rule editing, log rules, silences and signed webhooks
- sqlalchemy
- AlertRuleIn
- test_demo_app_faults.py
- infrawatch_api/uptime.py
- getJson
- getJson
- main
- test_permission_matrix.py
- next
- check-servicenow.sh
- alerting.py
- useUserInvalid
- 0018. OpenTelemetry ingest and the label model
- check-staleness.sh
- fastapi_testclient
- check-logs.sh
- enum
- infrawatch_core/staleness.py
- SignInLimit
- dependencies
- check-traces.sh
- x-python-health
- explorer.test.tsx
- storage.py
- uptime/page.tsx
- Hub
- 0019. Rollups, retention and query sources
- route.test.ts
- infrawatch_worker/uptime.py
- read_access_token
- sniff
- 0021. Shared dashboards built from explorer queries
- 0022. Traces and APM read straight from raw spans
- env.py
- check-uptime-slo.sh
- infrawatch_core/drafts.py
- infrawatch_demo_app/telemetry.py
- 0018_rollup_seen.py
- test_demo_app_faults.py
- logging
- FakeSocket
- services
- Handler
- vitest
- eslint.config.mjs
- Handler
- restore.sh
- backup.sh
- init-env.sh

## God Nodes (most connected - your core abstractions)
1. `getJson()` - 81 edges
2. `record()` - 68 edges
3. `react` - 66 edges
4. `postJson()` - 42 edges
5. `vitest` - 42 edges
6. `require()` - 34 edges
7. `next` - 32 edges
8. `Capability` - 31 edges
9. `useUserInvalid()` - 31 edges
10. `Architecture decision records index` - 30 edges

## Surprising Connections (you probably didn't know these)
- `Decision` --references--> `Provider`  [INFERRED]
  docs/adr/0025-llm-provider-interface-and-claude.md → packages/core/src/infrawatch_core/rca.py
- `7. Progress` --references--> `service_flags()`  [INFERRED]
  docs/phase-2-plan.md → apps/api/src/infrawatch_api/staleness.py
- `test_every_role_has_a_demo_user()` --uses--> `Role`  [INFERRED]
  apps/api/tests/test_seed_data.py → packages/core/src/infrawatch_core/roles.py
- `WebSocket gateway` --implements--> `infrawatch-api FastAPI service`  [INFERRED]
  docs/adr/0009-websockets-for-real-time-updates.md → apps/api/README.md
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

## Communities (210 total, 55 thin omitted)

### Community 0 - "incidents.py"
Cohesion: 0.09
Nodes (43): load_roles(), publish(), add_checklist_item(), add_team(), assign(), AssigneeIn, change_severity(), change_status() (+35 more)

### Community 1 - "Contributing to InfraWatch"
Cohesion: 0.10
Nodes (22): Protect main branch ruleset (ci-passed check), Container image builds for api/worker/agent/demo/web, Contributing to InfraWatch, Development prerequisites (uv, Node 22, Docker 27, Git), Python CI checks (ruff, mypy, pytest), Web CI checks (npm lint, typecheck, test), Working practices (branches, commits, server-side enforcement), Permission policy in infrawatch-core (+14 more)

### Community 2 - "InfraWatch 2.0 README overview"
Cohesion: 0.07
Nodes (31): Compose architecture and principal data entities, Full agreed decision register, Four-stage flow original description, Incident lifecycle and transitions, InfraWatch 2.0 project context, Role/capability permission matrix, Phasing P1/P2/P3 and acceptance checks, Runbook process and controlled taxonomy (+23 more)

### Community 3 - "channels.py"
Cohesion: 0.16
Nodes (14): add_channel(), change_channel(), Channel, ChannelChange, ChannelIn, _check_url(), delete_channel(), list_channels() (+6 more)

### Community 4 - "ADR 0011: Authentication and tokens"
Cohesion: 0.18
Nodes (12): infrawatch-agent package, Short-lived access JWT (15 min), Argon2id password hashing, ADR 0011: Authentication and tokens, HMAC-SHA256 webhook signatures, Per-agent API key, Rotating revocable refresh token, Delivery retry with exponential backoff (1-60s, jitter) (+4 more)

### Community 5 - "TypeScript Compiler Options"
Cohesion: 0.11
Nodes (18): compilerOptions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib, module (+10 more)

### Community 6 - "auth.py"
Cohesion: 0.20
Nodes (10): _hash_refresh(), login(), LoginRequest, logout(), Me, me(), refresh(), _require_csrf_header() (+2 more)

### Community 7 - "with"
Cohesion: 0.20
Nodes (10): with, cache, cache-dependency-path, enable-cache, fetch-depth, name, node-version, path (+2 more)

### Community 8 - "interval"
Cohesion: 0.13
Nodes (34): healthcheck, healthcheck, hostname, image, volumes, healthcheck, healthcheck, image (+26 more)

### Community 9 - "args"
Cohesion: 0.27
Nodes (15): build, build, build, build, MODULE, PACKAGE, PREPARE, args (+7 more)

### Community 10 - "attachments.py"
Cohesion: 0.12
Nodes (15): _add(), attach_file(), attach_logs(), attach_note(), attach_snapshot(), Attachment, download_file(), list_attachments() (+7 more)

### Community 11 - "Workflow Permissions"
Cohesion: 0.29
Nodes (7): secrets, permissions, contents, pull-requests, name, permissions, runs-on

### Community 12 - "options"
Cohesion: 0.05
Nodes (56): logging, restart, logging, restart, logging, restart, environment, logging (+48 more)

### Community 13 - "infrawatch_worker/servicenow.py"
Cohesion: 0.06
Nodes (27): rotations(), sweep(), publish(), _apply(), client_from_env(), call(), _email_resolved(), _explain() (+19 more)

### Community 14 - "ci.yml"
Cohesion: 0.20
Nodes (9): concurrency, cancel-in-progress, group, name, on, pull_request, push, branches (+1 more)

### Community 15 - "CI Web Job"
Cohesion: 0.29
Nodes (7): run, web, working-directory, defaults, name, runs-on, steps

### Community 16 - "Sample"
Cohesion: 0.06
Nodes (32): Buffer, Sample, Collector, host_name(), inventory(), label(), mountpoints(), backoff_delay() (+24 more)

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

### Community 40 - "chat.py"
Cohesion: 0.19
Nodes (15): ChatKind, _looks_public(), Page, payload(), public_address(), url_problem(), test_a_generic_webhook_gets_the_alert_as_fields(), test_a_generic_webhook_may_not_reach_private_or_local_hosts() (+7 more)

### Community 43 - "infrawatch_api/telemetry.py"
Cohesion: 0.11
Nodes (19): change_markers(), ChangeEvent, ChangeMarker, ingest_change(), ingest_logs(), ingest_metrics(), IngestResult, LogBatch (+11 more)

### Community 44 - "otlp_logs"
Cohesion: 0.11
Nodes (15): _attrs(), _body(), _decode(), _hex_to_base64(), log_level(), _native(), otlp_logs(), otlp_metrics() (+7 more)

### Community 45 - "jobs"
Cohesion: 0.29
Nodes (7): name, runs-on, jobs, compose-smoke, python, name, runs-on

### Community 46 - "test_ingest_auth.py"
Cohesion: 0.21
Nodes (12): app(), client(), signed(), test_change_webhook_rejects_a_bad_signature(), test_change_webhook_rejects_a_body_changed_after_signing(), test_change_webhook_rejects_everything_when_no_secret_is_configured(), test_change_webhook_validates_a_correctly_signed_body(), test_ingest_rejects_everything_when_no_keys_are_configured() (+4 more)

### Community 47 - "logs.py"
Cohesion: 0.05
Nodes (28): bucket_seconds(), Count, Facets, Filters, filters(), log_facets(), log_histogram(), parse_cursor() (+20 more)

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
Cohesion: 0.08
Nodes (29): environment, ALERT_EVAL_SECONDS, ANTHROPIC_API_KEY, ANTHROPIC_BASE_URL, DATABASE_URL, DEMO_USER_PASSWORD, INGEST_API_KEYS, JWT_SECRET (+21 more)

### Community 52 - "Direction"
Cohesion: 0.20
Nodes (18): anomalous_since(), centre_and_spread(), Direction, is_anomalous(), robust_z(), end(), series(), test_a_mostly_flat_baseline_falls_back_to_the_mean_deviation() (+10 more)

### Community 53 - "infrawatch-api FastAPI service"
Cohesion: 0.15
Nodes (14): infrawatch-api FastAPI service, infrawatch-demo-app, Audit immutability and non-functional requirements, Transactional audit entry (actor, action, before/after), Audit table UPDATE/DELETE-rejecting trigger, ADR 0012: Immutable audit log, Branch protection on main, ci-passed aggregate status check (+6 more)

### Community 54 - "explore.ts"
Cohesion: 0.11
Nodes (35): Change, chartOption(), Inks, Kind, Plotted, Point, SeriesChart(), inks (+27 more)

### Community 55 - "hosts.ts"
Cohesion: 0.11
Nodes (30): Chart(), Host(), key(), latest(), RANGES, HostPage(), COLUMNS, hostPath() (+22 more)

### Community 56 - "incident.tsx"
Cohesion: 0.11
Nodes (22): Clock(), Act, Incident(), StatusBar(), Task(), Work(), IncidentPage(), RaiseIncidentPage() (+14 more)

### Community 57 - "Components"
Cohesion: 0.07
Nodes (29): Buttons, Cards and sections, Chart series, Charts, Colors, Components, Design System: InfraWatch 2.0, Dialogs (+21 more)

### Community 58 - "Status"
Cohesion: 0.14
Nodes (8): at_least(), classify(), Move, Severity, Status, TransitionError, test_a_channel_is_paged_for_its_minimum_severity_and_worse(), test_every_pair_matches_the_lifecycle_table()

### Community 60 - "channels/page.tsx"
Cohesion: 0.14
Nodes (14): Channel, ChannelsPage(), act(), add(), HINTS, Kind, KINDS, PAGES_FOR (+6 more)

### Community 61 - "infrawatch_api/oncall.py"
Cohesion: 0.08
Nodes (27): list_on_call(), on_call_now(), Person, RotationIn, RotationOut, rotations(), TeamOnCall, undelivered_email() (+19 more)

### Community 62 - "ci-passed"
Cohesion: 0.25
Nodes (9): if, name, needs, runs-on, steps, ci-passed, steps, name (+1 more)

### Community 63 - "check-telemetry.sh"
Cohesion: 0.31
Nodes (7): api(), fault(), check-telemetry.sh script, sql(), utc_now(), wait_for_points_since(), wait_until()

### Community 64 - "environment"
Cohesion: 0.33
Nodes (6): RUSTFS_ACCESS_KEY, RUSTFS_ADDRESS, RUSTFS_CONSOLE_ADDRESS, RUSTFS_CONSOLE_ENABLE, RUSTFS_SECRET_KEY, environment

### Community 65 - "healthcheck"
Cohesion: 0.25
Nodes (8): depends_on, healthcheck, image, ports, migrate, condition, api, depends_on

### Community 66 - "drafts/page.tsx"
Cohesion: 0.27
Nodes (11): AlertFigure(), PointsFigure(), DraftCard(), raise(), send(), DraftsPage(), describe(), Draft (+3 more)

### Community 67 - "benchmark.py"
Cohesion: 0.07
Nodes (24): test_health_reports_ok(), test_unknown_path_is_not_found(), main(), parse(), test_csv_and_json_read_the_same_fields(), main(), call(), compose() (+16 more)

### Community 68 - "agent"
Cohesion: 0.43
Nodes (8): environment, environment, environment, environment, AGENT_SERVICE, CHANGE_WEBHOOK_SECRET, INGEST_API_KEY, INGEST_URL

### Community 69 - "test_otlp.py"
Cohesion: 0.10
Nodes (12): bucket_quantile(), metric_points(), client(), test_a_series_is_labelled_with_its_host_but_not_the_rest_of_the_resource(), test_bucket_quantile_edges(), test_gauge_and_sum_points_keep_their_value(), test_histograms_become_count_sum_and_an_interpolated_p95(), test_json_trace_ids_are_read_as_hex_as_the_otlp_spec_says() (+4 more)

### Community 70 - "environment"
Cohesion: 0.40
Nodes (5): environment, DB_APP_PASSWORD, DB_OWNER_PASSWORD, POSTGRES_INITDB_ARGS, POSTGRES_PASSWORD

### Community 71 - "traces.py"
Cohesion: 0.12
Nodes (8): LogLine, get_trace(), search_traces(), Span, Trace, TraceSummary, window(), test_a_range_ends_now_unless_given_and_spans_at_most_the_week_kept()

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
Nodes (34): DashboardView(), addPanel(), duplicate(), exportFile(), save(), Draft, Editing, cpu (+26 more)

### Community 76 - "timers"
Cohesion: 0.20
Nodes (13): Policy, Timer, _timer(), timers(), at(), test_a_late_acknowledgement_stays_breached(), test_a_regression_to_raised_does_not_restart_the_acknowledge_clock(), test_a_reopen_restarts_the_resolve_clock_from_raised() (+5 more)

### Community 77 - "check-incidents.sh"
Cohesion: 0.38
Nodes (9): code(), expect(), fail(), move(), post(), check-incidents.sh script, team_of(), token() (+1 more)

### Community 78 - "scripts"
Cohesion: 0.20
Nodes (10): scripts, build, dev, e2e, lint, start, test, test:coverage (+2 more)

### Community 79 - "similar.py"
Cohesion: 0.31
Nodes (3): similar_incidents(), SimilarIncident, SimilarOut

### Community 81 - "infrawatch_worker/__main__.py"
Cohesion: 0.04
Nodes (22): base_url(), embed_pending(), local_model(), _model(), http_post(), HealthHandler, main(), periodic() (+14 more)

### Community 82 - "vitest"
Cohesion: 0.10
Nodes (26): devDependencies, jsdom@^29.1.1, @testing-library/dom@^10.4.2, @testing-library/react@^16.3.3, @types/node@^22.20.5, @types/react@^19, @types/react-dom@^19, typescript@^5 (+18 more)

### Community 83 - "Deploying InfraWatch on one server"
Cohesion: 0.07
Nodes (23): 0028. ServiceNow field mapping and state-based synchronisation, Consequences, Context, Decision, 0029. Single-server deployment with Compose and Caddy, Consequences, Context, Decision (+15 more)

### Community 84 - "check-notifications.sh"
Cohesion: 0.28
Nodes (13): addressed(), as(), code(), fail(), mail(), move(), put(), check-notifications.sh script (+5 more)

### Community 85 - "infrawatch_demo_app/main.py"
Cohesion: 0.15
Nodes (14): checkout(), CheckoutResponse, create_app(), health(), post_checkout(), start_fault(), stop_fault(), FaultResponse (+6 more)

### Community 86 - "next"
Cohesion: 0.23
Nodes (10): jetbrains, manrope, metadata, RootLayout(), silkscreen, CurrentNav(), LINKS, NavLinks() (+2 more)

### Community 87 - "api.ts"
Cohesion: 0.13
Nodes (25): Decision(), approve(), reject(), Added, Attachments(), AttachmentView(), FileForm(), submit() (+17 more)

### Community 88 - "check-escalation.sh"
Cohesion: 0.40
Nodes (8): as(), backdate(), escalations(), fail(), raise(), check-escalation.sh script, sql(), token()

### Community 89 - "check-alerts.sh"
Cohesion: 0.44
Nodes (7): cleanup(), fail(), fault(), check-alerts.sh script, sql(), token(), wait_for()

### Community 90 - "similar.ts"
Cohesion: 0.09
Nodes (30): Done, DRAFTED, ReviewForm(), review(), RunbookDraft, RunbookForm(), draftWithAi(), fill() (+22 more)

### Community 91 - "mail.py"
Cohesion: 0.11
Nodes (8): deliver(), message(), retry_delay(), smtp_sender(), row(), test_no_cc_header_when_nobody_is_on_call(), test_retries_back_off_from_thirty_seconds_to_an_hour(), test_the_message_carries_group_to_on_call_cc_and_a_stable_id()

### Community 92 - "check-hosts.sh"
Cohesion: 0.36
Nodes (6): fail(), hosts(), check-hosts.sh script, status_of(), token(), wait_for()

### Community 93 - "assist.py"
Cohesion: 0.14
Nodes (12): ask_for_draft(), ask_for_threshold(), Asked, _asked(), _facts(), latest_threshold_request(), list_updates(), _may_draft() (+4 more)

### Community 94 - "service.tsx"
Cohesion: 0.12
Nodes (26): Canvas(), LatencyHeatmap(), ServiceGraph(), reason(), ServiceFlag, ServiceFlags(), now, WHAT (+18 more)

### Community 95 - "record"
Cohesion: 0.15
Nodes (13): require(), check(), AccessRequestIn, ApprovalIn, approve_request(), create_user(), _create_user(), pending_requests() (+5 more)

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
Cohesion: 0.10
Nodes (17): check_address(), deliver(), describe(), enqueue(), queue_alert(), RefusedAddressError, _send(), signature() (+9 more)

### Community 100 - "pytest"
Cohesion: 0.07
Nodes (28): _Cause, Claude, _effort(), prompt(), provider_from_env(), Ranking, rule_prompt(), _Runbook (+20 more)

### Community 101 - "0025. LLM provider interface, with Claude as the default model"
Cohesion: 0.40
Nodes (4): 0025. LLM provider interface, with Claude as the default model, Consequences, Context, Decision

### Community 102 - "ADR 0008: Job queue and transactional outbox in PostgreSQL"
Cohesion: 0.15
Nodes (13): infrawatch-worker package, Outbox idempotency key, ADR 0008: Job queue and transactional outbox in PostgreSQL, Scheduled periodic tasks, SELECT FOR UPDATE SKIP LOCKED job claim, PostgreSQL LISTEN/NOTIFY channel, InfraWatch incident ticketing as system of record, Optional ServiceNow Table API synchronisation (+5 more)

### Community 103 - "query.py"
Cohesion: 0.11
Nodes (10): plan(), query_labels(), query_metrics(), statement(), ago(), test_a_given_step_rounds_up_to_the_sources_resolution(), test_about_300_points_and_the_step_picks_the_source(), test_p95_reads_raw_samples_for_at_most_a_day() (+2 more)

### Community 104 - "migrate"
Cohesion: 0.29
Nodes (7): condition, db, command, depends_on, image, restart, migrate

### Community 105 - "live.py"
Cohesion: 0.20
Nodes (7): allowed_origins(), Client, _close(), gateway(), _send(), _subscribe(), Subscription

### Community 106 - "policy.py"
Cohesion: 0.16
Nodes (23): set_rotation(), allows(), Capability, permits(), Relation, Scope, scopes(), Role (+15 more)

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
Cohesion: 0.09
Nodes (16): ImportRow, go(), reasons(), run(), _store(), good(), refusal(), test_a_complete_row_is_accepted_and_says_similar_incidents_were_not_recorded() (+8 more)

### Community 113 - "check-otlp.sh"
Cohesion: 0.39
Nodes (5): fail(), gauge(), post(), check-otlp.sh script, sql()

### Community 114 - "live.ts"
Cohesion: 0.16
Nodes (16): LoginPage(), submit(), Reply, request(), upload(), withSignIn(), backoff(), OUTAGE (+8 more)

### Community 115 - "infrawatch_api/slos.py"
Cohesion: 0.07
Nodes (31): add_slo(), _audit(), change_slo(), _conflict(), delete_slo(), _fields(), _figures(), get_slo() (+23 more)

### Community 116 - "collections_abc"
Cohesion: 0.05
Nodes (20): answer_next(), facts_from(), _propose(), AI, facts_prompt(), Rules, update_prompt(), test_stored_facts_come_back_as_they_went_in() (+12 more)

### Community 117 - "ai.py"
Cohesion: 0.08
Nodes (29): AiSettings, _allowed(), CauseOut, EvidenceOut, FeedbackIn, get_ai_settings(), get_rca(), give_feedback() (+21 more)

### Community 118 - "oncall/page.tsx"
Cohesion: 0.19
Nodes (11): shift(), OnCallPage(), TeamRotation(), shift(), asha, ben, Undelivered(), move() (+3 more)

### Community 119 - "test_live.py"
Cohesion: 0.23
Nodes (9): app_client(), client(), event(), sent(), test_a_bad_token_closes_the_connection(), test_a_foreign_origin_is_refused_before_the_handshake(), test_a_subscriber_gets_each_new_event_once_and_skips_ones_it_has(), test_an_overflowing_queue_reports_failure_so_the_hub_can_drop_the_client() (+1 more)

### Community 120 - "check-channels.sh"
Cohesion: 0.35
Nodes (8): add(), cleanup(), fail(), rule(), check-channels.sh script, sql(), token(), wait_for_post()

### Community 121 - "infrawatch_api/drafts.py"
Cohesion: 0.13
Nodes (22): AlertingSettings, AlertRule, AlertRuleChange, create_rule(), decide_proposal(), delete_rule(), dismiss_draft(), Draft (+14 more)

### Community 122 - "alerts.py"
Cohesion: 0.27
Nodes (8): _absent(), _budget_burn(), evaluate(), _fire(), _live_series(), _log_lines(), _samples(), _watch_unruled()

### Community 123 - "seed.py"
Cohesion: 0.17
Nodes (8): DemoCheck, DemoRule, DemoService, DemoSlo, DemoUser, main(), seed(), test_every_role_has_a_demo_user()

### Community 124 - "time-picker.tsx"
Cohesion: 0.23
Nodes (14): Changes, PickerProps, RangeForm(), useWindow(), namedRange(), RANGES, readWindow(), REFRESHES (+6 more)

### Community 125 - "check-audit-coverage.sh"
Cohesion: 0.83
Nodes (3): fail(), check-audit-coverage.sh script, sql()

### Community 126 - "0026. Local embeddings stored in pgvector"
Cohesion: 0.40
Nodes (4): 0026. Local embeddings stored in pgvector, Consequences, Context, Decision

### Community 128 - "runbooks.py"
Cohesion: 0.14
Nodes (14): get_runbook(), _latest(), Review, review_runbook(), ReviewIn, RunbookIn, RunbookOut, search_runbooks() (+6 more)

### Community 129 - "updates.tsx"
Cohesion: 0.16
Nodes (8): StakeholderUpdates(), ready, update, Update, UpdateForm(), askAi(), Asked, Drafted

### Community 131 - "0027. Shadow mode and the accuracy gate"
Cohesion: 0.40
Nodes (4): 0027. Shadow mode and the accuracy gate, Consequences, Context, Decision

### Community 132 - "test_auth.py"
Cohesion: 0.19
Nodes (8): check_password(), client(), test_app_refuses_to_start_with_a_short_secret(), test_me_needs_a_bearer_token(), test_password_round_trip_and_missing_hash(), test_refresh_and_logout_need_the_csrf_header(), test_repeated_failures_block_one_email_until_the_window_passes(), test_signing_in_clears_the_failures()

### Community 133 - "Architecture decision records index"
Cohesion: 0.20
Nodes (11): Bounded per-connection send queue (100 msgs), 20-second WebSocket heartbeat, Incident event sequence number, WebSocket gateway, ADR 0009: WebSockets for real-time updates, ADR 0010: Event fan-out with LISTEN/NOTIFY, Incident event log, ADR 0014: Defer full dashboard builder to Phase 3 (+3 more)

### Community 134 - "RCA benchmark: rules, 2026-12-23"
Cohesion: 0.50
Nodes (3): By root cause, Every case, RCA benchmark: rules, 2026-12-23

### Community 135 - "infrawatch_core/rca.py"
Cohesion: 0.12
Nodes (19): collect(), _latest(), _minutes(), Unusual, unusual(), test_a_metric_far_from_its_baseline_is_unusual(), Cause, checked() (+11 more)

### Community 136 - "check-alerting.sh"
Cohesion: 0.33
Nodes (8): alerts(), cleanup(), error_lines(), fail(), field(), check-alerting.sh script, sql(), token()

### Community 137 - "Reporter"
Cohesion: 0.23
Nodes (6): now(), Reporter, sign(), test_flush_signs_changes_and_keeps_data_when_the_api_is_down(), handler(), scenario()

### Community 138 - "react"
Cohesion: 0.11
Nodes (26): LogRow(), COLUMNS, FiguresTable(), SortableHead(), TracePage(), SpanRow(), at(), span() (+18 more)

### Community 139 - "0024. SLOs, error budgets and uptime checks"
Cohesion: 0.40
Nodes (4): 0024. SLOs, error budgets and uptime checks, Consequences, Context, Decision

### Community 140 - "0023. Rule editing, log rules, silences and signed webhooks"
Cohesion: 0.40
Nodes (4): 0023. Rule editing, log rules, silences and signed webhooks, Consequences, Context, Decision

### Community 142 - "sqlalchemy"
Cohesion: 0.04
Nodes (25): upgrade(), upgrade(), upgrade(), upgrade(), upgrade(), upgrade(), upgrade(), upgrade() (+17 more)

### Community 144 - "AlertRuleIn"
Cohesion: 0.26
Nodes (6): AlertRuleIn, normalise(), rule_problem(), rule(), test_a_rule_that_cannot_run_is_refused_in_words(), test_each_kind_takes_only_what_it_uses()

### Community 145 - "test_demo_app_faults.py"
Cohesion: 0.22
Nodes (5): summarise(), done(), test_request_rate_uses_the_real_window_length(), test_summarise_of_an_empty_window_has_no_latency(), test_summarise_reports_rate_errors_and_p95()

### Community 146 - "infrawatch_api/uptime.py"
Cohesion: 0.07
Nodes (25): change(), EnabledIn, get_servicenow(), _instance(), Issue, _load(), retry(), ServiceNow (+17 more)

### Community 147 - "getJson"
Cohesion: 0.09
Nodes (26): AccessRequestsPage(), Pending, ROLES, Issue, ServiceNow, ServiceNowPage(), ended, failing (+18 more)

### Community 148 - "getJson"
Cohesion: 0.11
Nodes (19): AlertRulesPage(), condition(), Proposal, Settings, span(), answer(), auto, errors (+11 more)

### Community 151 - "main"
Cohesion: 0.31
Nodes (7): call(), fail(), main(), change(), receive(), token(), watch()

### Community 152 - "test_permission_matrix.py"
Cohesion: 0.25
Nodes (4): _path(), test_each_role_gets_the_matrix_answer(), test_no_token_is_refused_before_any_role_check(), _url()

### Community 153 - "next"
Cohesion: 0.24
Nodes (6): nextConfig, HomePage(), Links(), OBSERVABILITY, TICKETING, next

### Community 154 - "check-servicenow.sh"
Cohesion: 0.20
Nodes (17): cleanup(), copies(), fail(), link(), move(), now(), raise(), record() (+9 more)

### Community 155 - "alerting.py"
Cohesion: 0.24
Nodes (13): breaches(), firing_since(), rolling_counts(), Rule, end(), series(), test_a_breach_lasting_the_duration_fires_from_its_first_sample(), test_a_breach_shorter_than_the_duration_does_not_fire() (+5 more)

### Community 156 - "useUserInvalid"
Cohesion: 0.12
Nodes (21): DashboardsPage(), add(), create(), importFile(), HOURS, Rule, scope(), Silence (+13 more)

### Community 157 - "0018. OpenTelemetry ingest and the label model"
Cohesion: 0.50
Nodes (4): 0018. OpenTelemetry ingest and the label model, Consequences, Context, Decision

### Community 158 - "check-staleness.sh"
Cohesion: 0.36
Nodes (10): cleanup(), emails(), fail(), flags(), new_service(), run_job(), sample(), check-staleness.sh script (+2 more)

### Community 160 - "check-logs.sh"
Cohesion: 0.33
Nodes (6): cursor(), fail(), get(), send(), check-logs.sh script, token()

### Community 161 - "enum"
Cohesion: 0.24
Nodes (9): moves(), State, state_for(), test_an_unknown_state_is_ignored(), test_every_remote_change_only_makes_moves_the_lifecycle_allows(), test_our_own_state_echoed_back_changes_nothing(), test_resolved_there_steps_through_the_rest_of_the_lifecycle(), test_servicenow_never_closes_an_incident() (+1 more)

### Community 162 - "infrawatch_core/staleness.py"
Cohesion: 0.33
Nodes (4): Reason, stale(), test_each_reason_applies_only_past_its_own_limit(), test_never_recorded_is_stale()

### Community 164 - "dependencies"
Cohesion: 0.29
Nodes (7): dependencies, echarts@^6.1.0, next@16.4.5, react@19.3.0, react-dom@19.3.0, echarts, react-dom

### Community 165 - "check-traces.sh"
Cohesion: 0.46
Nodes (7): fail(), fault(), first_trace(), get(), check-traces.sh script, since(), token()

### Community 166 - "x-python-health"
Cohesion: 0.11
Nodes (17): name, volumes, agent-2-buffer, agent-3-buffer, agent-buffer, db-data, objectstore-data, x-api-build (+9 more)

### Community 167 - "explorer.test.tsx"
Cohesion: 0.50
Nodes (4): drawn, replace, series(), stubApi()

### Community 169 - "storage.py"
Cohesion: 0.24
Nodes (6): _bucket(), _client(), get(), _get(), put(), _put()

### Community 170 - "uptime/page.tsx"
Cohesion: 0.17
Nodes (12): Check, CheckBody, CheckForm(), INTERVALS, percent(), responseLink(), state(), down (+4 more)

### Community 172 - "0019. Rollups, retention and query sources"
Cohesion: 0.50
Nodes (4): 0019. Rollups, retention and query sources, Consequences, Context, Decision

### Community 175 - "infrawatch_worker/uptime.py"
Cohesion: 0.09
Nodes (12): _check_address(), http_probe(), _NoRedirects, Result, check(), site(), test_a_2xx_answer_is_up_and_timed(), test_a_metadata_address_is_refused_before_anything_is_sent() (+4 more)

### Community 176 - "read_access_token"
Cohesion: 0.53
Nodes (4): issue_access_token(), read_access_token(), test_access_token_is_accepted_until_it_expires(), test_access_token_with_another_secret_or_algorithm_is_refused()

### Community 179 - "sniff"
Cohesion: 0.36
Nodes (3): sniff(), test_allowed_files_are_recognised_by_their_bytes(), test_everything_else_is_refused()

### Community 180 - "0021. Shared dashboards built from explorer queries"
Cohesion: 0.50
Nodes (4): 0021. Shared dashboards built from explorer queries, Consequences, Context, Decision

### Community 181 - "0022. Traces and APM read straight from raw spans"
Cohesion: 0.50
Nodes (4): 0022. Traces and APM read straight from raw spans, Consequences, Context, Decision

### Community 183 - "check-uptime-slo.sh"
Cohesion: 0.26
Nodes (10): add(), drafts(), fail(), field(), last(), nanos(), check-uptime-slo.sh script, sql() (+2 more)

### Community 184 - "infrawatch_core/drafts.py"
Cohesion: 0.27
Nodes (6): Comparator, Recommender, Statistical, test_a_steady_metric_still_gets_a_proposal_scaled_to_its_level(), test_no_proposal_without_enough_history_or_any_scale(), test_the_proposal_sits_well_clear_of_the_history_on_the_rule_side()

### Community 185 - "infrawatch_demo_app/telemetry.py"
Cohesion: 0.20
Nodes (9): _attrs(), Checkout, resource_spans(), trace_spans(), span(), checkout(), test_a_checkout_is_four_spans_across_two_services_in_one_chain(), test_a_failed_or_slow_payment_shows_in_the_spans() (+1 more)

### Community 186 - "0018_rollup_seen.py"
Cohesion: 0.25
Nodes (3): downgrade(), rollups(), upgrade()

### Community 187 - "test_demo_app_faults.py"
Cohesion: 0.38
Nodes (4): FaultActiveError, Faults, test_cpu_spike_starts_burners_and_stop_ends_them(), test_only_one_fault_runs_at_a_time_and_it_expires()

### Community 188 - "logging"
Cohesion: 0.23
Nodes (3): main(), _NoHealthFilter, main()

### Community 190 - "services"
Cohesion: 0.17
Nodes (12): hostname, image, volumes, hostname, image, volumes, image, ports (+4 more)

### Community 193 - "vitest"
Cohesion: 0.11
Nodes (14): AiSettingsPage(), gate(), Score, Settings, share(), settings, summary, timer (+6 more)

### Community 196 - "eslint.config.mjs"
Cohesion: 0.33
Nodes (5): eslintConfig, eslint@^9.39.5, eslint-config-next@16.4.5, eslint, eslint-config-next

## Knowledge Gaps
- **59 isolated node(s):** `infrawatch-api`, `infrawatch-worker`, `infrawatch-agent`, `infrawatch-demo-app`, `infrawatch-workspace` (+54 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1162 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **55 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Architecture decision records index` connect `Architecture decision records index` to `Contributing to InfraWatch`, `InfraWatch 2.0 README overview`, `0027. Shadow mode and the accuracy gate`, `ADR 0011: Authentication and tokens`, `0025. LLM provider interface, with Claude as the default model`, `ADR 0008: Job queue and transactional outbox in PostgreSQL`, `Phase 1 implementation plan`, `0024. SLOs, error budgets and uptime checks`, `0023. Rule editing, log rules, silences and signed webhooks`, `infrawatch-api FastAPI service`, `0026. Local embeddings stored in pgvector`?**
  _High betweenness centrality (0.049) - this node is a cross-community bridge._
- **What connects `infrawatch-api`, `infrawatch-worker`, `infrawatch-agent` to the rest of the system?**
  _59 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `incidents.py` be split into smaller, more focused modules?**
  _Cohesion score 0.08999122036874452 - nodes in this community are weakly interconnected._
- **Why does `Provider` connect `infrawatch_worker/__main__.py` to `infrawatch_core/drafts.py`, `collections_abc`, `0025. LLM provider interface, with Claude as the default model`, `infrawatch_core/rca.py`?**
  _High betweenness centrality (0.046) - this node is a cross-community bridge._
- **Should `Contributing to InfraWatch` be split into smaller, more focused modules?**
  _Cohesion score 0.09846153846153846 - nodes in this community are weakly interconnected._
- **Why does `Decision` connect `0025. LLM provider interface, with Claude as the default model` to `infrawatch_worker/__main__.py`?**
  _High betweenness centrality (0.045) - this node is a cross-community bridge._
- **Should `InfraWatch 2.0 README overview` be split into smaller, more focused modules?**
  _Cohesion score 0.06722689075630252 - nodes in this community are weakly interconnected._