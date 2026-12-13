# 0027. Shadow mode and the accuracy gate

- **Status:** Accepted
- **Date:** 2026-12-13

## Context

The specification requires predictions to be measured before they are trusted: in shadow mode they are stored and hidden, a scoreboard compares them with the approved runbook's root cause (G6.4), and user-facing suggestions are enabled only after accuracy meets a target set in advance. The target was fixed on 2026-11-09: top-3 accuracy of at least 70%.

## Decision

- An `ai_mode` setting is either `shadow` (the default) or `live`. In shadow mode the API returns predictions only to Admins; every other role sees no AI panel. Predictions are made and stored the same way in both modes.
- The scoreboard, at `/admin/ai`, scores each prediction against the root-cause category of the incident's approved runbook, once one exists: top-1 and top-3 accuracy, per provider and model, with the number of incidents scored.
- An Admin may switch to `live` only while the scoreboard shows top-3 accuracy of at least 70% over at least 20 scored incidents for the configured provider. The API refuses the switch otherwise. Switching back to `shadow` is always allowed. Each switch is audited.
- Thumbs up or down on a suggestion is stored with the prediction's id and the user; it informs evaluation but does not change the score.

## Consequences

- A fresh deployment shows no AI suggestions to responders until the model has earned them on that deployment's own incidents.
- The synthetic corpus and benchmark runs (M14) let a demonstration reach the threshold without waiting for months of real incidents; benchmark and live results are reported separately.
- Left out: per-team or per-service gates, automatic switching, and accuracy decay alerts.
