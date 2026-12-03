# Enerwise architecture

The runnable contract is `app/main.py` and the tests under `tests/`. Package boundaries are checked by `tests/test_architecture_invariants.py`. Customer-facing wording is checked by `tests/test_text_guardrails.py`.

## Known boundaries

- Solar geometry does not ingest a live weather feed.
- The SQLite hash chain detects a local edit. It is not an access-controlled immutable audit store.
- Identity, authorization, monitoring, backup, and alerting are not in this repository.
- `personal-power-flow/services/forecast_api` is not the launcher target and must not bind port 8000.
- Research outputs under `Resultados*` and `Resultsfromcode`, and the internship files named in `docs/agent-text-audit.md`, stay out of the API import graph.
- The dashboard, when the `personal-power-flow` submodule is checked out, only requests and renders backend state.
