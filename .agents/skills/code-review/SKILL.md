---
name: code-review
description: Independent review standard for Enerwise OS. Use when reviewing a diff you did not author. No self-review. Block only on live reproductions or concrete invariant violations. Max 1-2 rounds.
---

# Code review

## Independence

The author does not approve their own change. Review the diff, the tests, and the command output. Do not treat `PROGRESS.md` as evidence.

## Block only when

- A command or test fails on the branch, and you reproduced it.
- A hard invariant is broken in code: planner imports operations or `BatteryAdapter`; `app/main.py` imports a network client or a research trainer; a registered adapter is physical; live mode accepts `physical`; customer text promises peak reduction or guaranteed savings; a tracked `.env` or live key appears.
- A required file was deleted or moved, including research artifacts, images, and `enterprise/ENERWISE_ENTERPRISE_BRIEFING.html`.

Style, naming, and optional refactors do not block.

## Rounds

One review round. A second round only to confirm a claimed fix. After that, report remaining failures and stop.

## Check

```bash
PYTHONUTF8=1 python scripts/ci_verify.py
```

If the change touches `personal-power-flow` and `package.json` is present, also run `npm run build` there.
