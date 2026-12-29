---
name: project-goals
description: Priority order, subsystem success metrics, and verification bars for Enerwise OS. Use when ranking work, judging done, or deciding what evidence a claim needs.
---

# Project goals

## Priority

1. Safety and fail-closed behavior: planner does not dispatch; physical mode stays closed; bad inputs block or hold.
2. Truthful commercial evidence: figures come from a repository file, named next to the figure.
3. Shadow-mode product path: assessment, plan, control-cycle, live-cycle, audit.
4. Preserve research artifacts and internship files listed in `tests/test_architecture_invariants.py`.

## Success bars

- Forecasting (`app/ml`): `/predict` returns the requested horizon, or `503` when the engine is offline. Do not invent a forecast.
- Planning (`app/energy`): schedule respects SoC, power, and reserve. `force_hold` emits only `hold`.
- Market (`app/market`): unavailable external prices yield `safe_mode=true` and a hold plan, not HTTP 500.
- Operations (`app/operations`): stale telemetry, emergency stop, and unknown adapters do not apply a command. Shadow receipts stay `applied=false`.
- Assessment (`app/assessment`): example HTML reports peak reduction `0.0 kW`. Visible pro-forma text does not name taxes.
- Evidence: published one-pager figures match `enterprise/evidence/benchmark_summary.json`. That file records `maximum_monthly_peak_reduction_kw` of `0.0` for every scenario.

## Verification

From the repository root, after `python -m pip install -r requirements.txt`:

```bash
PYTHONUTF8=1 python scripts/ci_verify.py
```

That gate compiles `app/`, `agentic_loops/`, and `tests/`, imports `app.main`, and runs `python -m unittest discover -s tests -v`. Zero discovered tests is a failure.

Frontend build, only when the change touches `personal-power-flow` and `personal-power-flow/package.json` exists: `npm run build` in that directory. The submodule is often unchecked out; absence is not a backend failure.

This repository defines no ruff, mypy, or other third-party linter. Do not treat an invented lint run as proof of done.
