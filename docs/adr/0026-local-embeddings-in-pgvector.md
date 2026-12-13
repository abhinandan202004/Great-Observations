# 0026. Local embeddings stored in pgvector

- **Status:** Accepted
- **Date:** 2026-12-13

## Context

Similar-incident retrieval (G6.1) and runbook retrieval after approval (G5.6) need text embeddings. Anthropic offers no embeddings API. A hosted embeddings service would need a second key, send incident text to another party, and fail whenever its network path fails. The database already has the pgvector extension (ADR 0006).

## Decision

- Embeddings come from **BAAI bge-small-en-v1.5** (384 dimensions), run on the CPU with fastembed inside the worker. The model is copied into the worker image at build time, so a start never downloads it.
- Vectors are stored in one `embeddings` table, keyed by kind (`incident` or `runbook`), source and model, with an HNSW index on cosine distance.
- Every 5 s the worker embeds each incident and each approved runbook version that has no vector for the current model. Approving a runbook therefore makes it retrievable within 30 s, with no separate queue. The model is fixed in code (`infrawatch_core.embedding`): a new model is a code change and a migration for its dimensions, after which the worker embeds everything afresh by the same rule.
- Similarity is reported as 1 − cosine distance.

## Consequences

- No key, no per-call cost, and incident text stays in the deployment.
- The worker needs about 300 MB more memory (allow at least 1 GB on a cloud host) and its image is about 130 MB larger. Embedding one text takes tens of milliseconds on an ordinary CPU.
- Retrieval quality is that of a small general-purpose model; it can be replaced as above.
- Left out: hosted embeddings, hybrid scoring with full-text search, and re-ranking.
