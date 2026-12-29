---
name: empirical-research
description: Check new Enerwise asks against primary sources, real baselines, and falsifying prototypes before committing complexity. Use when evaluating an idea, a metric, or a proposed subsystem.
---

# Empirical research

## Primary sources

Read the code and the evidence files before the essays.

- Runtime contract: `app/main.py` and `tests/`.
- Boundaries: `tests/test_architecture_invariants.py`, `docs/ARCHITECTURE.md`.
- Claims: `tests/test_text_guardrails.py`, `enterprise/evidence/benchmark_summary.json`.
- Dataset named by that JSON: `app/data/dataset_enerwise_master.csv`.
- Known gaps: `docs/ARCHITECTURE.md`, `enterprise/SECURITY_AND_SAFETY.md`.

`docs/GROKBOT_HANDOFF.md` still says `Ran 23 tests`. That count is stale. Re-run the suite.

## Before adding complexity

1. Name the decision the change is supposed to improve.
2. Find the current baseline in a test, a JSON field, or a command you ran.
3. Write the observation that would falsify the idea.
4. Prefer a small prototype or a failing test in the owning package.
5. Commit the complexity only if the prototype beats the baseline on that observation.

A weather feed, a second adapter, or a new model is a provider, adapter, or `app/ml` change. It is not an endpoint-side network call and not frontend logic.

## Claims

Repeat a euro, kilowatt, or accuracy figure only when a repository file already contains it, and record that path. `enterprise/evidence/benchmark_summary.json` is the published benchmark source. Do not invent savings, prices, peak reduction, or forecast accuracy.
