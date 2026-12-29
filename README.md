# InfraWatch 2.0

Unified observability, incident management and enforced post-incident learning in a single application.

> **Project status: Phases 1 and 2 complete (milestones M0 to M15, with the O1 to O7 observability overhaul).** Every capability below marked as built runs from a clean clone with Docker Compose and is checked in CI. Of Phase 3, ServiceNow synchronisation is built and checked against a stand-in, not yet against a real instance, and the deployment files are ready but no public site is running. The authoritative requirements are in [`docs/specification.html`](./docs/specification.html), the delivery record is in [`docs/phase-1-plan.md`](./docs/phase-1-plan.md), [`docs/phase-2-plan.md`](./docs/phase-2-plan.md) and [`docs/phase-3-plan.md`](./docs/phase-3-plan.md), and design decisions are recorded in [`docs/adr/`](./docs/adr/).

---

## Table of contents

1. [Overview](#overview)
2. [Quick start](#quick-start)
3. [Capabilities](#capabilities)
4. [Architecture](#architecture)
5. [Technology stack](#technology-stack)
6. [Incident lifecycle](#incident-lifecycle)
7. [Roles](#roles)
8. [Runbooks and the knowledge base](#runbooks-and-the-knowledge-base)
9. [AI layer](#ai-layer)
10. [Repository layout](#repository-layout)
11. [Testing and continuous integration](#testing-and-continuous-integration)
12. [Walkthrough and figures](#walkthrough-and-figures)
13. [Roadmap](#roadmap)
14. [Acceptance criteria](#acceptance-criteria)
15. [Contributing](#contributing)
16. [License](#license)

---

## Overview

Observability tooling and IT service management tooling are usually separate products. An engineer who notices a problem in a dashboard must open a ticket by hand, copy context into it, find the right team and, afterwards, reconstruct what happened. Context is lost, response is slower, and the knowledge gained in each incident rarely reaches the next engineer who faces something similar.

InfraWatch 2.0 joins these concerns in one workflow with four stages:

| Stage | Description |
|---|---|
| **Observe** | A shared view of system health: host and application metrics, logs, traces, change events, uptime checks and service level objectives. |
| **Raise** | An alert creates a *draft*. Production Support reviews it and raises an incident, or raises one directly, with evidence attached. Nobody is emailed about a draft. |
| **Collaborate** | The incident is emailed to each owning team's group address with the on-call engineer in CC. Teams work in parallel against a seven-state progress bar, and unacknowledged incidents escalate along the rotation. |
| **Learn** | An incident cannot be closed until a runbook has been written, reviewed and approved by someone other than its writer. Approved runbooks form the knowledge base. |

The platform is built from scratch, with its own collector agent, OpenTelemetry ingest, storage, alerting and user interface. It is not layered on Prometheus, Grafana or Loki. The product does not claim a new category: commercial observability vendors integrate with ServiceNow, and several products occupy event correlation. Its distinguishing mechanism is the enforced learning loop from signal to an approved runbook in one application.

## Quick start

Requirements: Docker with Compose v2, and about 4 GB of free memory. No other tooling is needed to run the product.

```bash
git clone <repository-url> infrawatch
cd infrawatch
cp .env.example .env
docker compose up --build --wait
docker compose exec api python -m infrawatch_api.seed
```

The first build takes a few minutes; later starts take seconds. The seed command is safe to run more than once.

Sign in at `http://localhost:3000` with any demo account below. Every account uses the password in `DEMO_USER_PASSWORD` in `.env` (`local-dev-demo-password` in the example file).

| Account | Role |
|---|---|
| `support@infrawatch.local` | Production Support |
| `developer@infrawatch.local` | Developer, lead of the Payments Platform team |
| `sre@infrawatch.local` | SRE, lead of the Core Infrastructure team |
| `admin@infrawatch.local` | Admin |
| `commander@infrawatch.local` | Incident Commander |
| `comms@infrawatch.local` | Comms |
| `viewer@infrawatch.local` | Read-only viewer |
| `stakeholder@infrawatch.local` | Business stakeholder |

Then follow one incident through the whole lifecycle:

1. Inject a fault into the demo checkout service:
   ```bash
   docker compose exec demo-app python -m infrawatch_demo_app.fault error-burst --minutes 4
   ```
   The faults are `cpu-spike`, `error-burst`, `bad-deploy` and `dependency-latency`; `stop` ends one early.
2. Within about two minutes the error-rate rule fires. As `support`, open **Drafts** and raise the draft as an incident.
3. Open **Mailpit** (`http://localhost:8025`) to see the group email with the on-call in CC.
4. As `developer`, move the incident through Acknowledged to Resolved, and write the runbook.
5. As `commander`, approve the runbook; as `support`, the caller, close the incident.

Local endpoints:

| Service | Address |
|---|---|
| Web application | `http://localhost:3000` |
| API and interactive documentation | `http://localhost:8000/docs` |
| Demo application | `http://localhost:8080/health` |
| Mailpit inbox | `http://localhost:8025` |
| RustFS console (object storage) | `http://localhost:9001` |

## Capabilities

**Observability** (built)
- Own collector agent reporting CPU, memory, disk and network per host, with a bounded on-disk buffer.
- OpenTelemetry ingest over OTLP/HTTP for metrics, logs and traces (`/v1/metrics`, `/v1/logs`, `/v1/traces`), alongside the agent's own endpoints; labels are kept on every series and log line.
- A server health suite: a fleet page of every host's health and a detail page per host.
- A metrics explorer (group, filter, rate, long ranges from rollups), prebuilt per-service dashboards and shared dashboards.
- A logs explorer (search, attributes, counts, live tail) and traces with APM figures and a service map; logs link to their traces.
- Uptime checks that probe HTTP(S) URLs on a schedule, and service level objectives (availability, latency, uptime) with error budgets.
- Change events for deployments, configuration and feature flags, shown on charts.
- A fault-injection command on the demo application that produces realistic incidents on demand.

**Alerting** (built)
- Threshold, statistical anomaly, absence, log and SLO burn-rate rules, managed in the web application by Admins.
- An alert creates a *draft*; nobody is emailed until Production Support raises it. Repeat firings fold into the open draft or its incident.
- Threshold suggestions from a statistical recommender, applied only after an Admin approves them.
- P1 and P2 alerts page each team's Slack or Teams channel; generic webhooks are signed with HMAC-SHA256; each channel has a minimum severity.
- Silences mute pages for a service, a rule or labelled series; silenced alerts stay visible.

**Incident management** (built)
- Seven-state lifecycle, severity P1 to P4 and SLA timers with breach flags.
- Parallel team tasks under one incident, with assignment inside each team.
- Attachments: frozen metric snapshots, log excerpts, files and screenshots up to 10 MB, links and notes.
- Group email per team with the on-call engineer in CC; on-call rotations with automatic escalation.
- Live incident pages over WebSocket, recovering missed updates after a dropped connection.
- Closure only by the caller, after runbook approval; the caller may reject a resolution and reopen.
- An insert-only audit log of every change, with before and after.

**Knowledge** (built)
- Structured runbooks with a controlled root-cause taxonomy, versions, reviews and full-text search.
- Similar past incidents for each incident, scored by a local embedding model over incident text and approved runbooks; an approved runbook is searchable within 30 s.
- Import of past incidents and their runbooks from sanitised JSON or CSV, reporting each row accepted or rejected:
  `docker compose exec -T api python -m infrawatch_api.importer - --as admin@infrawatch.local < past.json`

**AI**
- Similar past incidents, ranked root-cause analysis with cited evidence, runbook and stakeholder-update drafts, AI threshold proposals, shadow-mode evaluation and an offline benchmark. See [AI layer](#ai-layer).
- Services with no recent telemetry, change event or approved runbook are flagged, and their team is emailed.

**Integration** (built; tested against a stand-in)
- Optional two-way ServiceNow synchronisation through the Table API: each new incident gets a record, and status changes travel both ways. ServiceNow can never close an incident that has no approved runbook. Failures are retried and shown to Admins. See [ADR 0028](./docs/adr/0028-servicenow-mapping-and-state-based-sync.md).

## Architecture

The full architecture page, with a diagram of every service, store and flow, is [`docs/architecture.html`](./docs/architecture.html). In summary:

```mermaid
flowchart LR
    subgraph Sources
        DEMO[Demo app\nfault injection] --> AGENT[Collector agent]
        OTEL[OpenTelemetry\nSDKs and collectors]
        CICD[Change-event\nwebhooks]
    end

    subgraph Backend["Backend (FastAPI)"]
        API[API\ningest, OTLP, auth, RBAC,\nWebSocket, audit]
        WORKER[Worker\nalert rules, SLOs, uptime probes,\nSLA, escalation, email, chat]
    end

    subgraph Persistence
        PG[(PostgreSQL\nTimescaleDB)]
        OBJ[(RustFS\nattachments)]
    end

    AGENT --> API
    OTEL --> API
    CICD --> API
    API <--> PG
    API <--> OBJ
    WORKER <--> PG
    UI[Next.js web app] <-->|REST + WebSocket| API
    WORKER --> MAIL[SMTP\nMailpit locally]
    WORKER --> CHAT[Slack, Teams,\nsigned webhooks]
    WORKER -->|probes| URLS[Monitored URLs]
    WORKER <-.->|optional| SNOW[ServiceNow\nTable API]
```

**Design principles**

- **Server-side enforcement.** State transitions, permissions, mandatory fields and closure rules are enforced in the API, never only in the interface.
- **Nothing pages without a person.** Alerts become drafts; a human decides what reaches a team.
- **Degrade gracefully.** Failure of the mail provider, a chat channel or the LLM does not block the incident workflow; outgoing messages are queued and retried.
- **Configuration over code.** SMTP target, SLA values, escalation, retention and taxonomy are configuration.
- **Reproducibility.** One command starts the system from a clean clone; every quoted figure is produced by a script in the repository.

## Technology stack

| Concern | Choice |
|---|---|
| Backend | Python 3.12, FastAPI, SQLAlchemy Core, Alembic |
| Frontend | Next.js (App Router), React, ECharts |
| Database | PostgreSQL with TimescaleDB (hypertables, continuous aggregates, retention) |
| Object storage | RustFS (S3-compatible; replaces the archived MinIO, see ADR 0017) |
| Email (development) | Mailpit |
| Real-time transport | WebSockets fed by PostgreSQL LISTEN/NOTIFY |
| Authentication | Local accounts, short-lived JWTs, rotating HttpOnly refresh cookies, role-based access control |
| Deployment | Docker Compose; Caddy for HTTPS on a server ([guide](./docs/deployment.md)) |
| Testing | pytest, Vitest, Playwright, and live check scripts against the running stack |
| CI | GitHub Actions |

## Incident lifecycle

```mermaid
stateDiagram-v2
    [*] --> Raised
    Raised --> Acknowledged
    Acknowledged --> Investigating
    Investigating --> Mitigating
    Mitigating --> Monitoring
    Monitoring --> Resolved
    Resolved --> Investigating: caller rejects (reason required)
    Resolved --> Closed: caller closes after runbook approval
    Closed --> [*]
```

Regression to an earlier active state is permitted with a recorded reason. The API rejects every transition that is not defined. Only the caller (the user who raised the incident) can close it.

**Severity, SLA and escalation defaults** (editable by an Admin on the SLA policy page)

| Severity | Acknowledge within | Resolve within | Escalate if unacknowledged |
|---|---|---|---|
| P1 | 5 minutes | 4 hours | 10 minutes |
| P2 | 15 minutes | 8 hours | 10 minutes |
| P3 | 1 hour | 3 days | 60 minutes |
| P4 | 4 hours | 7 days | Never |

## Roles

Production Support, Developer, SRE, Admin, Incident Commander, Comms, Read-only viewer and Business stakeholder. *Team lead* is a membership attribute that grants assignment rights within a team and runbook approval rights. Business stakeholders and read-only viewers see incident status and impact only, without logs or attachments. The permission matrix is in the specification, and [`apps/api/tests/test_permission_matrix.py`](./apps/api/tests/test_permission_matrix.py) checks every route against every role.

## Runbooks and the knowledge base

The runbook is the gate between **Resolved** and **Closed**, and the primary source of retrieval and evaluation data. It is therefore structured.

| Field | Required |
|---|---|
| Timeline | Yes |
| Root cause and category (controlled taxonomy) | Yes |
| Contributing factors | Yes |
| Remediation and prevention | Yes |
| Workaround applied | Yes |
| Similar incidents | Yes |

The resolver writes the runbook, a team lead or Incident Commander approves it or returns it with comments (never its own writer), and only then can the caller close the incident. Submission with any required field empty is rejected by the server. Versions and reviews are insert-only.

Root-cause categories: Code or deploy; Configuration; Capacity or infrastructure; Dependency or third party; Data; Security; Process or human.

## AI layer

The layer has two tiers.

1. **Retrieval.** Runbooks and incidents are embedded and stored with pgvector. A new incident retrieves its most similar predecessors.
2. **Reasoning.** A provider-agnostic LLM interface receives the current evidence and the retrieved runbooks and returns a ranked list of probable root causes, each with a confidence value and the specific supporting evidence.

Principles:

- **Human in the loop.** Every AI output is labelled as AI-generated, is editable, and is never sent, saved as final or applied without an explicit human action.
- **Measured before trusted.** Predictions run in shadow mode and are scored against the approved runbook's root cause. User-facing suggestions are enabled only after top-3 accuracy reaches at least 70% on a held-out set.
- **Resilient.** If the model is unavailable, the incident workflow continues and the interface says that suggestions are unavailable.
- **Cold start.** With no history, data comes from a synthetic corpus, live fault injection on the demo application, and an import command for sanitised past incidents.

Every new incident gets its similar past incidents and a ranked root-cause analysis with the evidence each cause cites; Admins see the analysis in shadow mode and switch it on for everyone at `/admin/ai` once the accuracy target is met. "Draft with AI" fills the runbook and stakeholder-update forms for a person to edit and submit or send, and "Suggest with AI" proposes an alert threshold that waits for an Admin. `LLM_PROVIDER` in `.env` chooses the provider: `rules` (the default) runs offline; `claude` sends incident text, evidence and log lines to Anthropic and needs `ANTHROPIC_API_KEY`.

**Benchmark.** `python scripts/ai/benchmark.py` replays the 40 held-out cases in `bench/heldout.json` through the running stack, each on a fresh service, and writes a report for the configured provider to `docs/benchmark/` (top-1 and top-3 accuracy, per root cause and per case, and the cost for Claude). With `LLM_PROVIDER=claude` it makes one paid API call per case.

The rule-based provider ranked the true cause in its first three in 31 of 40 cases (77.5%, target 70%) and first in 15 of 40 ([report](./docs/benchmark/2026-12-23-rules.md)). These are synthetic cases, not live incidents. The Claude provider is tested against a fake client only and has no accuracy figure yet.

## Repository layout

The layout is described in [ADR 0002](./docs/adr/0002-repository-layout-and-python-workspace.md).

```text
infrawatch/
├── apps/
│   ├── api/            FastAPI service: REST, OTLP ingest, WebSocket, migrations, seed
│   ├── web/            Next.js application, with Vitest and Playwright tests (e2e/)
│   ├── worker/         Alert evaluation, SLOs, uptime probes, SLA, escalation, email, chat
│   ├── agent/          Collector agent
│   └── demo-app/       Simulated checkout service with fault injection
├── packages/
│   └── core/           Pure domain logic: state machine, permissions, SLA, escalation,
│                       alerting, anomaly detection, SLO burn rates
├── deploy/             Container images, database initialisation, server setup, backup and restore
├── docs/
│   ├── specification.html
│   ├── architecture.html
│   ├── phase-1-plan.md
│   └── adr/            Architecture decision records
├── scripts/            Live checks against the running stack, and the figures report
├── .github/workflows/  CI pipeline
├── compose.yaml
├── compose.prod.yaml   Additions for a public server
├── pyproject.toml      uv workspace and shared Python tool configuration
├── uv.lock
├── .env.example
├── PRODUCT.md          Product context for design work
├── DESIGN.md           The interface's design system
├── CONTRIBUTING.md
└── README.md
```

## Testing and continuous integration

Every push runs, in GitHub Actions:

- **Lint and types:** Ruff and mypy (strict) for each Python package; ESLint and TypeScript for the web application.
- **Unit tests:** pytest and Vitest with coverage; the core domain logic (state machine, permissions, SLA and escalation) must keep at least 95% coverage.
- **Integration against real services:** the Compose stack starts from `.env.example` alone, every health check must pass within two minutes, the seed runs twice, and the `scripts/check-*.sh` suite exercises the API against real PostgreSQL/TimescaleDB, RustFS and Mailpit: telemetry, OTLP, alerting, notifications, escalation, attachments, runbooks, live updates, uptime and SLOs, and audit coverage.
- **End to end:** Playwright runs the full loop in real browsers, from fault injection to caller closure, inside an eight-minute limit, plus the observability pages.
- **Secrets:** a gitleaks scan.

A failing check blocks merging to the main branch. To run the live checks locally, start the stack, seed it, and run any script from the repository root, for example `bash scripts/check-incidents.sh`.

## Walkthrough and figures

- **Walkthrough.** Every Playwright run of the full loop records each person's browser (Production Support, the developer and the Incident Commander) as a video. CI keeps them as the `walkthrough` artifact; locally, with the stack running:
  ```bash
  cd apps/web && npm ci && npx playwright install chromium
  E2E_BASE_URL=http://localhost:3000 npm run walkthrough
  ```
  The videos are written to `apps/web/walkthrough/`.
- **Figures.** `bash scripts/report-metrics.sh --since '30 days'` reports MTTA in drills (from raising to the first acknowledgement) and duplicate reduction (alert firings against drafts to review) from the running stack's own records. It prints "no drills" rather than a number when there is no data. Figures from automated runs measure the test's own speed, not a person's; quote only figures from drills worked by people.

## Roadmap

| Phase | Theme | State |
|---|---|---|
| **P1** | Incident loop and observability | Complete: environment, telemetry and OTLP, server health, explorer and dashboards, logs, traces and APM, alerting and channels, SLOs and uptime, draft-to-raise flow, lifecycle, attachments, email, on-call and escalation, runbooks with approval and closure rules, RBAC and audit, tests and CI |
| **P2** | AI layer | Built, as recorded in [`docs/phase-2-plan.md`](./docs/phase-2-plan.md): embeddings and similar incidents, ranked RCA with evidence, runbook and comms drafts, shadow mode, feedback, offline benchmark, staleness job, import path |
| **P3** | Reach | ServiceNow synchronisation and the deployment files are built, as recorded in [`docs/phase-3-plan.md`](./docs/phase-3-plan.md). Outstanding: a run against a real ServiceNow instance, and putting the site online |

## Acceptance criteria

The project is accepted against 62 pass/fail checks, grouped into eleven gates. The full wording is in the specification, where the checks can be ticked off interactively; [`docs/phase-1-plan.md`](./docs/phase-1-plan.md) records which milestone verifies each one.

| Gate | Area | Checks | State |
|---|---|---|---|
| G0 | Environment | 3 | Verified in CI |
| G1 | Telemetry | 6 | Verified in CI |
| G2 | Dashboards and alerting | 6 | Verified in CI |
| G3 | Incident lifecycle | 9 | Verified in CI |
| G4 | Attachments, notifications and on-call | 7 | Verified in CI |
| G5 | Runbooks | 6 | Verified in CI |
| G6 | AI and root cause analysis | 10 | Verified; G6.3 with the rule-based provider |
| G7 | ServiceNow synchronisation | 3 | G7.3 verified; G7.1 and G7.2 pass against a stand-in, a real instance is outstanding |
| G8 | Security and audit | 5 | Verified in CI |
| G9 | Quality and CI | 4 | Verified in CI |
| G10 | The demonstration | 3 | Verified; the accuracy figure in G10.3 is the rule-based provider's |

## Contributing

Development setup, the checks enforced by CI, working practices and the branch protection settings are described in [CONTRIBUTING.md](./CONTRIBUTING.md). Product context for design work is in [PRODUCT.md](./PRODUCT.md), and the interface's design system in [DESIGN.md](./DESIGN.md). Proposed changes to the requirements should be raised against the specification.

## License

To be determined.
