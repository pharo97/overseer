# Loop doctor

A loop without a cap, a checkable exit and an independent judge is a slot machine on your usage. Find every loop, then make each one safe.

## Find

- Stop and SubagentStop hooks in project and user settings (the scanner lists them).
- Loop state files: `.claude/ralph*`, `.claude/*loop*.md`, `.cursor/ralph/`.
- Shell scripts that call `claude -p` in `while` or `for`.
- CI workflows that run Claude on schedule or on every event.
- Agents whose instructions say "keep going until" with no limit.
- `team/LOOP.md` or similar written designs.

## Check each loop

| Check | Pass |
|---|---|
| Fit | Repeated work, automatable verification, budget, agents can run things (the `build-loop` four conditions) |
| Cap | A hard iteration cap (default 10, max 50) and a wall-clock limit |
| Exit | A machine-decidable condition: a command's exit code or an exact promise string, not "when it looks good" |
| Judge | The thing that decides "done" is not the thing that did the work |
| Spec guard | The loop cannot edit its own acceptance tests |
| Scope | Session-scoped: one session's loop does not capture another |
| Damping | Same failure twice escalates; repeated blocks freeze the loop |
| Gate | A human approves merges, deploys and anything irreversible |
| Failsafe | If the hook breaks (missing `jq`, corrupt state), it lets the session stop rather than trapping it |

## Fix

- Replace an uncapped Ralph-style hook with the bundle's `bounded-loop` skill (session-claimed, capped, exact promise).
- Move "done" from the agent's self-report to an acceptance command run by the `judge` agent.
- For building many cards, use the `build-loop` skill instead of a raw loop.
- Scheduled agents: limit to maintenance (checks, dependency review, research refresh), never unattended feature builds or deploys.
- Never edit a hook the owner did not ask you to touch without showing the diff first.
