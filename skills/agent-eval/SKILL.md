---
name: agent-eval
description: "Measure whether an agent is good and whether a change made it better. Builds eval cases from real tasks and past failures, each with a fixed machine-decidable check; runs trials; records results against a hash of the agent file; reports pass@k and pass^k; and compares baseline to candidate as IMPROVED, REGRESSED, UNCHANGED or INCONCLUSIVE. Use before and after upgrading, boosting or forging an agent, when a judge keeps failing one agent's work, at phase gates, or when someone asks whether an agent is any good."
argument-hint: "[setup <agent> | run <agent> | compare <agent> | report <agent>]"
---

# Agent eval

An agent upgrade without a measurement is a guess. This skill turns "the new prompt is better" into a number taken the same way twice, and refuses to call it when the evidence is thin. It puts two principles into practice: **prove it works** and **fix root causes** (see the `principles` skill).

The tool is `scripts/evalkit.py` (standard library only). Run it from the project root:

```bash
EK="python3 -I ${CLAUDE_PLUGIN_ROOT}/skills/agent-eval/scripts/evalkit.py"
```

## Cases

A case lives in `team/evals/<agent>/<case>.json`: the exact **task** the agent gets, a fixed **check** (shell command, exit 0 means pass), and a **kind**:
- `capability`: something the agent should be able to do. Low pass rates are expected at first.
- `regression`: something it already does and must keep doing. A single failure blocks the change.

Where cases come from, best first:
1. **Real failures.** Every judge FAIL and every blocked card in `team/TASK_LOG.md` is a candidate. Turn the reproduction into the check.
2. **Real cards** that went well, frozen as regression cases.
3. **The agent's own contract**: one case per item in its "must not" list (for example, "edits nothing outside its owned paths": `git diff --name-only | grep -v '^src/api/' | wc -l | grep -qx 0`).

Five to ten cases per agent is enough. Checks reuse the project's own commands from `team/PROJECT-MAP.md` (a test filter, a typecheck, a grep, a file count). Prefer narrow checks: one behaviour per case.

```bash
$EK new backend rejects-unpaid-order --kind regression \
  --check "pnpm vitest run tests/orders.test.ts -t 'unpaid'" \
  --task "Add the refund endpoint from team/directives/P2-04.md without changing order validation." \
  --source "judge report P2-03 FAIL"
```

## Rules that keep it honest

- **The agent under test never writes or edits its cases or checks.** The lead or the `judge` writes them. evalkit hashes each case: if a check changes between baseline and candidate, the comparison is INCONCLUSIVE.
- **Model or human grading** goes through `record ... --grader <name>`. The grader can never be the agent itself; evalkit refuses.
- **Fresh context per trial.** Dispatch the agent anew for each trial and reset the working tree between trials (run trials in a throwaway worktree: `git worktree add .overseer/eval-wt HEAD`, then `--cwd .overseer/eval-wt`; remove it afterwards with `git worktree remove`).
- **Three trials per case per version** by default. Fewer gives INCONCLUSIVE, never a verdict.
- Results are append-only in `team/evals/history.jsonl`. Output tails are trimmed and obvious secrets are redacted, but keep checks quiet anyway.

## Upgrade protocol (used by boost, forge and grow)

1. **Baseline.** With the current agent file, run every case for that agent three times: dispatch, then `$EK check <agent> <case>`.
2. **Change** the agent (one idea per change: a decision rule, a must-not item, a Read first file). Show the owner the diff.
3. **Candidate.** Run the same cases three times again.
4. **Decide:** `$EK compare <agent>`.
   - **IMPROVED** (exit 0): keep it. Note the numbers in the task log.
   - **UNCHANGED** (exit 0): keep only if the agent got shorter or simpler.
   - **REGRESSED** (exit 4): revert the agent file. Write down why in the retro.
   - **INCONCLUSIVE** (exit 3): more trials, or fix the case. Do not keep the change on hope.
5. `$EK report <agent>` shows pass@k (can it do this at all) and pass^k (does it do it every time) per version. Pass^k is the number that matters for autopilot.

## Cost control

Each trial is a full agent run. Evaluate the agents that matter: the ones the judge fails most often (see `flow.py stats` in the `workflow` skill), and any agent about to be edited. Skip agents with one or two runs ever. Pick cases that run in under a minute.

## Output

Report in plain words: which agent, versions compared, the verdict, the per-case table, and what you did about it (kept or reverted). Append a task log entry with the verdict.
