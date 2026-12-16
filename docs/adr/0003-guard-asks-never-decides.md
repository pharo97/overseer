# 0003. The guard hook only escalates to the owner

Status: accepted (v1.3.0)

## Context
Hard stops (push, deploy, delete, secrets) were prose. A confused run in autopilot could still act. Agents also weaken lint and test configs to make checks pass.

## Decision
A PreToolUse hook, active only while Overseer Mode is active (or `OVERSEER_GUARD=on`), answers "ask" for risky commands and for edits to existing lint, test, CI, eval, workflow, run and directive files. It never answers "allow" or "deny", fails open on errors, and logs each escalation to `.overseer/guard.jsonl`. `OVERSEER_GUARD=off` disables it.

## Consequences
- The owner sees every risky action as a permission prompt, even in autopilot.
- A false positive costs one click, not a blocked run.
- Rejected: a blocking gate on every first command (adds a round trip to everything), and "deny" decisions (Overseer is not the owner's security boundary; the harness permissions are).
