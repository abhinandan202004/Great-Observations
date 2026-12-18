# 0025. LLM provider interface, with Claude as the default model

- **Status:** Accepted
- **Date:** 2026-12-13

## Context

Phase 2 adds root-cause analysis, runbook and communication drafts, and threshold proposals produced by a language model. The specification requires the provider to be swappable through configuration alone (G6.7), and the incident workflow to keep working when the model is unavailable (G6.8). CI and a clean clone must run without a paid key.

## Decision

- One `Provider` interface in `infrawatch_core.rca` takes a fixed set of evidence items, each with a short id, and returns ranked causes: a category from the root-cause taxonomy, a confidence from 0 to 1, a reason and the ids of the evidence that supports it. Drafts and threshold proposals use the same pattern.
- Two providers implement it, chosen by `LLM_PROVIDER`:
  - **`claude`**, through the Anthropic Python SDK, with `claude-opus-5-5` as the default model (`LLM_MODEL`), structured output validated against a Pydantic schema, effort `high` for root-cause analysis and `medium` for drafts, the stable system prompt and taxonomy cached, and the server-side refusal fallback enabled (`LLM_FALLBACKS=off` turns it off; `LLM_EFFORT_RCA` and `LLM_EFFORT_DRAFT` set the efforts). Credentials come from `ANTHROPIC_API_KEY`, passed to the worker container; an `ant` sign-in on the host does not reach it.
  - **`rules`**, an offline, deterministic ranker built from plain rules over the same evidence. It needs no key, is selected in `.env.example` and CI, and is the baseline every benchmark reports beside Claude.
- Every model call runs in the worker. The API reads stored predictions and never waits on a model. A timeout, an API error or a refusal is stored on the prediction as an error, and the interface then says that AI suggestions are unavailable.
- Evidence is sent as data, not instructions. A cause citing an evidence id that was not sent is dropped. Output is rendered as plain text and is never acted on without a person's explicit action.

## Consequences

- A new provider is one class and one configuration value; the swap is covered by a test that changes only the environment.
- With `claude` selected, incident titles, descriptions, alert values, log messages and runbook text are sent to Anthropic. With `rules`, nothing leaves the deployment.
- Suggestions arrive a few seconds after an incident is raised rather than at once; the incident page updates when they do.
- Left out: fine-tuning, agentic investigation loops with tools, and self-hosted open models.
