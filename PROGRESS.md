# Progress

Task: agent-text audit, `docs/agent-text-audit.md`

Outputs: guardrail tests on this branch; ablation scorecard left blank

Completed: the prune rule in commit `7309e10` was not applied

Decisions: nine replicates ran on the pre-registered commits, and a separate judge graded blinded diffs. Every replicate report quoted the full `AGENTS.md`, including the six checkouts that do not contain that text. Scores stay blank. No instruction file was deleted by the rule.

Open issues: a prompt-isolated rerun was not possible from this session without opening another pull request

Next action: none on this audit. Do not fill the blank scorecard from the discarded probe.

## Resume prompt

Read PROGRESS.md and the files it references. Continue from the recorded next action and update PROGRESS.md.
