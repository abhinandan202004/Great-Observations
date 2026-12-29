# InfraWatch 2.0: Phase 2 implementation plan

> **Status: approved on 2026-12-13.** All five milestones are implemented; section 7 records each one. Decisions marked *(ADR)* are recorded in [`docs/adr/`](adr/).

## 1. Scope

Phase 2 delivers the AI layer: every acceptance check tagged **[P2]** (12 checks: G2.5, G5.6 and G6.1 to G6.10), and the accuracy figure of the release check **G10.3**. ServiceNow synchronisation and cloud deployment remain in Phase 3.

The layer is built on the Phase 1 product without changing its rules. AI output is a suggestion that a person reads, edits, and saves, sends or applies with an explicit action; nothing the model returns changes an incident, a rule or a message by itself.

## 2. Decisions confirmed on 2026-12-13

| # | Item | Decision |
|---|---|---|
| 1 | Embeddings *(ADR 0026)* | A local model, **BAAI bge-small-en-v1.5** (384 dimensions) run with fastembed, copied into the worker image at build time. No key and no per-call cost; incident text stays in the deployment. Vectors are stored in pgvector. On a cloud host the worker needs about 300 MB more memory (allow at least 1 GB) and its image is about 130 MB larger. |
| 2 | LLM providers *(ADR 0025)* | Two providers behind one interface, chosen by `LLM_PROVIDER`: `claude`, through the Anthropic Python SDK, and `rules`, an offline, deterministic ranker. `.env.example` selects `rules`, so a clean clone, and CI, need no key. |
| 3 | Default model | **Claude Opus 5.5** (`claude-opus-5-5`), configurable through `LLM_MODEL`. Effort `high` for root-cause analysis and `medium` for drafts, configurable. |
| 4 | G6.3 accuracy target | **Top-3 accuracy of at least 70%** on the held-out set, as fixed on 2026-11-09 before any evaluation. Synthetic-corpus and live-fault results are reported separately. |
| 5 | Shadow mode *(ADR 0027)* | Predictions are stored and shown only to Admins until the scoreboard shows top-3 accuracy of at least 70% over at least 20 scored incidents; only then may an Admin switch suggestions on for everyone. |
| 6 | Where the model is called | Only in the worker. The API reads stored results and never waits on a model, so an LLM outage cannot slow or block the incident workflow. |
| 7 | Paid evaluation runs | A benchmark run against Claude (about 40 calls, about USD 2 with Opus 5.5) is made only with the owner's approval and key. |

## 3. Technical approach

| Concern | Approach | Rationale |
|---|---|---|
| Embedding queue | The worker embeds, every 5 s, each incident and each approved runbook version that has no vector for the current model | Approval needs no extra queue table, and changing the model re-embeds by the same rule. |
| Similarity | Cosine distance over an HNSW index; score = 1 − distance | Exact enough at demo scale and fast at any size the project targets. |
| Evidence | For each incident, from 30 minutes before it was raised to 5 minutes after: fired alerts, per-metric anomaly scores, the commonest error-log messages, change events and the five most similar approved runbooks, each with a short id | The same evidence goes to either provider and is stored with the prediction, so results can be replayed and compared. |
| Structured output | `messages.parse()` with a Pydantic schema; causes citing an evidence id that was not sent are dropped | The panel only ever links to evidence that exists. |
| Untrusted input | Log lines and runbook text are sent as data, never as instructions; output is rendered as plain text | Model input partly comes from outside the system. |
| Failures | A timeout, an API error or a refusal is stored on the prediction as an error | The panel reads "AI suggestions are unavailable"; the incident is unaffected. |
| Access | Viewers and stakeholders see no AI panel, since evidence includes logs | Keeps G8.5 true. |

## 4. Milestones

### M11. Embeddings, similar incidents and import

- `embeddings` table with an HNSW cosine index, keyed by model; the embedding job in the worker, which embeds afresh for a new model.
- `GET /incidents/{id}/similar`: the five closest earlier incidents with score, link and approved root-cause category.
- `python -m infrawatch_api.importer <file> --as <admin>`: validates each row with the API's own models, audits it, and reports rows accepted and rejected with reasons.
- Web: a similar-incidents panel on the incident page, and one-click picks in the runbook form.

**Verifies:** G5.6 (retrievable within 30 s of approval), G6.1, G6.9.

### M12. Root-cause analysis, shadow mode and feedback

- `infrawatch_core.rca`: evidence, causes, the provider interface and the rule-based provider, inside the 95% coverage floor.
- The Claude provider, the evidence collector and the RCA job in the worker; `predictions` and `prediction_feedback` tables; the `ai_mode` setting.
- `/admin/ai` scoreboard: top-1 and top-3 accuracy against approved runbooks, per provider, with counts.
- Web: the RCA panel with ranked causes, a labelled confidence meter, linked evidence, an "AI-generated" label, thumbs up and down, and the unavailable state.

**Verifies:** G6.2, G6.4, G6.5, G6.7, G6.8.

### M13. Drafts and AI thresholds

- Runbook draft from the incident's timeline, notes, attachments and RCA, filling the form for the writer to edit and submit.
- Stakeholder communication draft for Comms, the Incident Commander and the caller, copied or sent only by an explicit, audited action.
- An LLM recommender writing into the existing threshold-proposal flow; proposals take effect only on an Admin's approval.

**Verifies:** G2.5, G6.6.

### M14. Benchmark and accuracy

- A seeded synthetic corpus of labelled past incidents and approved runbooks across all seven categories, loaded through the importer.
- A held-out set of 40 cases, including decoys, committed before any run.
- `scripts/ai/benchmark.py`, writing a report per provider to `docs/benchmark/`; the figures script gains a top-3 accuracy line.
- Changed on 2026-12-18: each case's telemetry is replayed through the ingest API onto a fresh service, instead of injecting faults into the demo app one after another. Back-to-back injections on one service share the 30-minute evidence window, the demo app reaches only four of the seven categories, and a run would take two to three hours. The `bad-config` and `memory-leak` faults are therefore not built.

**Verifies:** G6.3, and the accuracy figure of G10.3.

### M15. Staleness job

- An hourly worker job flagging services with no telemetry for 1 hour, no change event for 30 days or no approved runbook for 90 days.
- Flags shown on the service and fleet pages and to Admins; each new flag emails the owning team once per service, reason and day.

**Verifies:** G6.10. It depends on nothing else in Phase 2 and may be delivered earlier.

## 5. Check coverage summary

| Milestone | Checks verified |
|---|---|
| M11 | G5.6, G6.1, G6.9 |
| M12 | G6.2, G6.4, G6.5, G6.7, G6.8 |
| M13 | G2.5, G6.6 |
| M14 | G6.3, G10.3 (accuracy figure) |
| M15 | G6.10 |

All 12 P2 checks are assigned exactly once.

## 6. Risks and mitigations

| Risk | Mitigation |
|---|---|
| The demo application has few fault types, so a rule could score well by spotting one signal | Two more faults in M14, and decoy signals in the held-out set; the rule-based result is published beside Claude's as the baseline. |
| Model cost or outages during development and CI | CI and clean clones use the rule-based provider; Claude runs only where a key is configured, and every failure is stored, not raised. |
| Incident text and logs leave the deployment when Claude is used | Stated in ADR 0025 and the README; the rule-based provider keeps everything local. |
| Prompt injection through log lines or runbook text | Input is passed as data; output is validated against the evidence sent and is only ever shown to a person, never acted on. |
| Changing the embedding model invalidates stored vectors | Vectors are keyed by model; the rebuild command re-embeds everything. |

## 7. Progress

| Milestone | State | Notes |
|---|---|---|
| M11 | Implemented | `embeddings` (pgvector, HNSW, keyed by model) filled by the worker every 5 s from the model baked into its image; `GET /incidents/{id}/similar` lists the five closest resolved or closed incidents by their text or approved runbooks, with score and root cause, to detail roles only; `python -m infrawatch_api.importer` loads past incidents with approved runbooks, one audited transaction per row, refusing duplicates by `ref`. Verified by `scripts/check-ai.sh` in CI (runbooks embedded about 6 s after approval). On the incident page, "Similar past incidents" lists them closest first with the match and root cause in words, asking again every 3 s for up to 30 s while a new incident is embedded; the runbook form lists them first among its similar-incident picks. |
| M12 | Implemented | `infrawatch_core.rca` (evidence with short ids, causes, the provider interface, the rule-based ranker, and the check that drops causes citing evidence not sent); the worker collects evidence (alerts, unusual metrics, commonest error and warning messages, changes, similar approved runbooks) and stores one prediction per incident and provider, or the error that stopped it; the Claude provider uses structured output, effort `high`, a cached system prompt and the server-side refusal fallback. `GET /incidents/{id}/rca`, `PUT /incidents/{id}/rca/feedback` and `GET`/`PUT /ai-settings` (scoreboard and the shadow-mode gate). Verified by `scripts/check-ai.sh` in CI, including a run with the model unreachable. Web: a "Likely root causes" section on the incident page (each cause with its confidence in words and a meter, its reason, and its cited evidence, logs linked to the evidence window and runbooks to their incident; Helpful and Not helpful votes once live; labelled AI-generated, and saying when suggestions are unavailable), and `/admin/ai` with the shadow/live switch, the accuracy gate in words and the per-provider scoreboard. |
| M13 | Implemented | `ai_requests` queues what people ask for, and the worker answers it with the configured provider or stores the error. Runbook draft (`POST`/`GET /incidents/{id}/drafts/runbook`), for the incident's resolvers once Resolved, written from the status timeline, notes, attachment titles and, in live mode only, the root-cause analysis; it is shown only to the person who asked and is never saved as a runbook. Stakeholder update draft (`.../drafts/update`) for Comms and the Incident Commander, from status and impact only; `POST /incidents/{id}/stakeholder-updates` sends the edited update through the outbox to every Business stakeholder, the involved teams in CC, audited as the sender's action. `POST /alert-rules/{id}/proposals/ai` adds a proposal (`llm:<model>`, or `statistical` offline) to the existing queue, applied only on an Admin's approval. Verified by `scripts/check-ai.sh`. Web: "Draft with AI" on the runbook form fills it for the writer and asks before replacing their own words; "Stakeholder updates" on the incident page lists what was sent (in the status-only view too) and holds the form that drafts, edits and, after a confirmation, sends one; "Suggest with AI" on a threshold rule adds to the proposals waiting for approval. |
| M14 | Implemented (rules run) | `bench/heldout.json`: 40 cases across all seven root causes, with decoy signals, fixed before any run and identified in each report by its SHA-256. `scripts/ai/corpus.py`: 35 labelled past incidents with approved runbooks (five per root cause), imported through the importer. `scripts/ai/benchmark.py` replays each case onto a fresh service through the ingest API, raises it as Production Support, scores the worker's analysis and writes `docs/benchmark/<date>-<provider>.md`; `scripts/report-metrics.sh` quotes the newest report per provider. Rule-based baseline (2026-12-23): top 3 in 31 of 40 (77.5%), top 1 in 15 of 40. The Claude provider has not been benchmarked, because its calls are paid: it is tested against a fake client only, so G6.3 and the accuracy figure in G10.3 rest on the rule-based provider. |
| M15 | Implemented | `service_flags`, kept up to date by an hourly worker job (`STALENESS_SECONDS`, and once at start): no telemetry for 1 hour, no change event for 30 days, or no approved runbook for 90 days (limits in `infrawatch_core.staleness`). Something never recorded is flagged but not emailed about; something that went stale emails the owning team at most once per service, reason and day, and services in the Unassigned team are never emailed about. `GET /service-flags` serves everyone who sees telemetry, Admins included; "Needs attention" shows them on the services, infrastructure and single-service pages. Verified by `scripts/check-staleness.sh` in CI. |
