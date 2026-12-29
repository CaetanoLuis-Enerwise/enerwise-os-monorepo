---
name: design-principles
description: Durable architectural trade-offs, defaults, and hard invariants for Enerwise OS. Use when choosing a design, adding a module, or deciding whether a change belongs on the production path.
---

# Design principles

Judgment only. Mechanical checks live in `tests/`, `scripts/ci_verify.py`, and `.github/workflows/tests.yml`.

## Defaults

- Production path: FastAPI in `app/main.py`. Dashboard in `personal-power-flow` requests and renders backend state.
- Put behavior in the package that owns it: `app/ml` forecasts, `app/energy` plans, `app/market` ingests, `app/operations` telemeters, safes, and audits, `agentic_loops` orchestrates, `enterprise/` holds commercial evidence.
- New device: adapter class. New data source: provider class. Handlers in `app/main.py` do not open the network.
- Prefer a failing test or a type over a new essay. `AGENTS.md` already records the product rules.

## Hard invariants

- ML forecasts. It does not dispatch a battery. `optimize_battery_schedule()` has no path to `BatteryAdapter`.
- Battery commands stay deterministic and bounded by SoC, power, reserve, and `evaluate_command_safety`.
- Missing, stale, malformed, or unavailable market data degrades to `safe_mode` with `hold`. Do not invent a price or a forecast.
- Registered adapters stay `physical=false`. Live modes stay `shadow` or `simulated`. Physical dispatch stays unavailable.
- Research trees (`Resultados*`, `Resultsfromcode`, root experiment scripts) stay out of the API import graph. Do not delete or move them.

## Trade-offs

- Shadow-mode recommendation over claimed autonomy.
- Safe hold over a guessed market-aware schedule.
- Cited repository figures over new commercial numbers.
- Keep `personal-power-flow/services/forecast_api` off port 8000.
