---
name: seer-loop
description: "Start a capped, self-repeating work loop: a Stop hook feeds the same task back after every turn until a completion promise is genuinely true or the iteration cap is hit. Use for mechanical, test-gated sweeps (type-error burn-down, lint fixes, migrations, failing test suites) when the user asks for a loop, seer loop, ralph loop, or \"keep going until the tests pass\"."
disable-model-invocation: true
argument-hint: "\"<task>\" [--max N] [--promise TEXT]"
---

<!-- Mechanism adapted from poteto/plugins ralph-loop (MIT). Ported to Claude Code's Stop hook. -->

# Seer loop

A loop is worth it only when all four hold. Check them first and say which fails if any does:
1. The task repeats in the same shape.
2. Success is machine-decidable: one command exits 0 when done.
3. The budget can take N turns.
4. You can run the command and read its output.

## Start

1. Agree the parameters:
   - `max_iterations`: required, default 10, at most 50. A loop without a cap is not allowed.
   - `completion_promise`: default `DONE`.
   - `check`: the command that proves completion (for example `pnpm typecheck && pnpm test`).
2. Write `.claude/overseer/loop.md` in the project:

   ```markdown
   ---
   iteration: 1
   max_iterations: 10
   completion_promise: "DONE"
   session_id:
   ---

   <task prompt>

   Completion check: <check command>. Run it every iteration. Output <promise>DONE</promise> only when it exits 0.
   ```

3. Make sure `.claude/overseer/` is gitignored. Confirm the loop is active (task, cap, promise, check), then start working.

The plugin's Stop hook (`hooks/seer-loop-stop.sh`) claims the loop for the first session that stops, increments the counter, and feeds the prompt back with an `[Overseer loop iteration N/M]` header. It ends the loop when your last message contains the exact promise, when the cap is reached, or when the state file is corrupt.

## Rules inside the loop

- Output `<promise>DONE</promise>` only when the check command really exited 0 in this iteration. A false promise to escape the loop is a failure.
- Never edit the check command, the tests that encode the spec, or the state file's cap to make the loop finish.
- Same failure twice in a row: stop guessing, follow the `debugging` skill, and log the hypothesis.
- One row per iteration in `.overseer/decisions.tsv` (the `show-me-your-work` skill), if the run is long.

## Cancel

Delete `.claude/overseer/loop.md`. The next stop ends normally.

When a loop ends (promise, cap or corrupt state), the hook moves the state to `.claude/overseer/loop.ended.md` and prints the reason, so you can see how far it got. The hook needs `jq`; without it the loop never continues and the session stops normally.
