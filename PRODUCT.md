# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users

Two audiences, weighted equally:

- **On-call responders** are the users of the app screens: Production Support, SREs and developers, working mid-incident. They scan dense telemetry under time pressure, decide whether an alert is real, raise and work incidents, and write the runbook that closes them. Other roles are Admin, Incident Commander, Comms, Read-only viewer and Business stakeholder; viewers and stakeholders see incident status and impact only, never logs or attachments. *Team lead* is a membership attribute that grants assignment and runbook approval within a team.
- **Portfolio reviewers** are hiring managers and engineers evaluating the project through its demo, README, specification and architecture page. They judge it as a real tool, and they need the four-stage flow to be legible quickly.

## Product Purpose

InfraWatch 2.0 joins observability, incident ticketing, enforced post-incident runbooks and AI-assisted root-cause analysis in one application, so context is not lost between a dashboard and a ticket, and what one incident teaches reaches the next responder.

The workflow has four stages:

1. **Observe:** a shared, read-only view of health: infrastructure and application metrics, logs, traces, change events, uptime checks and SLOs.
2. **Raise:** an alert creates a *draft*, and nobody is notified until Production Support raises it (P1 and P2 may page chat channels on firing). Incidents can also be raised directly, with evidence attached.
3. **Collaborate:** the incident is emailed to the owning team's group address with the on-call engineer in CC. Teams work in parallel against a seven-state progress bar, with escalation for unacknowledged incidents.
4. **Learn:** an incident cannot be closed until its runbook is written, reviewed and approved, by someone other than its writer. Approved runbooks form the knowledge base.

Success for the first release is a reproducible, end-to-end demonstration at small scale, with the architecture kept open for a production product.

## Positioning

The enforced learning loop: signal → draft → incident → a mandatory, approved runbook, in one application, with those runbooks grounding root-cause suggestions for later incidents. InfraWatch does not claim a new category. Commercial observability vendors integrate with ServiceNow, and PagerDuty, BigPanda, Moogsoft and ServiceNow AIOps occupy event correlation.

## Operating Context

- Responders arrive from a page (Slack, Teams, a signed webhook or email) or from the drafts queue, and move between drafts, the incident, the explorer, logs, traces and service pages while the incident is live.
- The stack runs locally with Docker Compose: API, worker, web, collector agent, TimescaleDB and a demo app with a fault-injection command that produces realistic incidents on demand.
- ServiceNow synchronisation through the Table API is optional; the product has its own ticketing.

## Capabilities and Constraints

- Built from scratch: its own collector agent, OTLP ingest, storage, alerting and UI. It is not layered on Prometheus, Grafana or Loki.
- Alert rules: threshold, statistical anomaly, absence, log, and SLO burn (multi-window burn rate). Silences mute pages, not drafts. AI-suggested thresholds are applied only after an Admin approves them.
- AI is human-in-the-loop: every output is labelled AI-generated and editable, is never sent, saved as final or applied without an explicit human action, runs in shadow mode until accuracy meets a target fixed in advance, and the incident workflow continues when the model is unavailable. Phase 2 (AI) is not built yet.
- Permissions follow a fixed matrix per role; every route is in it.
- Terminology: *draft* (an alert awaiting review), *raise*, *silence*, *runbook*, *on-call*, *SLO*, *error budget*, *burn*.
- Undecided: the AI accuracy target, and the production deployment target.

## Brand Commitments

- Name: InfraWatch 2.0.
- Voice: professional and formal in developer-facing materials (README, docs, comments, commit messages). Interface copy states facts in words: a state is said, never shown by colour alone.
- Binding visual reference: `src/Final theme.png`, applied as one theme on every page.

## Evidence on Hand

- `docs/specification.html` (requirements and the 62 acceptance checks), `docs/phase-1-plan.md`, `docs/architecture.html`, and the decision records in `docs/adr/`.
- The demo app and its fault injection, the seeded demo data, and the `scripts/check-*.sh` end-to-end checks.
- Absent, never to be invented: real customers, users, testimonials, logos, uptime or accuracy figures, benchmarks, pricing, and deployment claims.

## Product Principles

1. **Nothing pages without a person.** Alerts become drafts; a human decides what reaches a team, and silences never hide evidence.
2. **Every incident teaches.** Closure waits on an approved runbook; the knowledge base is the product's memory.
3. **AI earns trust before it is shown.** Measured in shadow mode, labelled, editable, never acting alone.
4. **Evidence travels with the incident.** Snapshots, log lines, traces and links are attached, not described.
5. **Honest about scope.** Claims match what is built; the README marks what is planned.

## Accessibility & Inclusion

WCAG 2.2 AA. State is never carried by colour alone; every page is keyboard-complete, with native dialogs, labelled meters and charts that have text alternatives.
