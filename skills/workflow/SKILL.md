---
name: workflow
description: "Run multi-agent work as persistent, version-controlled workflows: steps with agents, dependencies, conditions, retries, loop-backs, machine verification and owner gates, with state saved after every step so any session can resume. Ships card, analysis, phase-gate, agent-upgrade, revamp and recon workflows; writes Mermaid graphs and per-agent stats. Use when running cards or phase gates in Overseer Mode, resuming interrupted work, designing a repeatable multi-agent process, or asking which agent fails most."
argument-hint: "[start <workflow> | next <run> | status | stats | new <name>]"
---

# Workflow

Long runs fail in the gaps between sessions: a compacted context forgets which attempt this was, which gate is pending, what the judge said. This skill moves that state out of the model and into files. The model decides what to do; `flow.py` remembers where things stand and refuses steps that are not ready. It puts **sequence verifiable units**, **make operations idempotent** and **prove it works** into structure.

```bash
FLOW="python3 -I ${CLAUDE_PLUGIN_ROOT}/skills/workflow/scripts/flow.py"
```

## Bundled workflows

| Workflow | Steps | Use |
|---|---|---|
| `card` | directive, build, cleanup, judge, security (if `sensitive`), owner-review (unless `autonomy=autopilot`), log | Every build card (the `build-loop` shape) |
| `analysis` | question, directive, analyse (retries 2), judge (loops back to analyse), owner-review (gate unless autopilot), log | Every analysis card (`analysis-loop`) |
| `phase-gate` | qa, security, agent-regressions, demo (owner gate), retro, next-phase (owner gate) | End of every phase |
| `agent-upgrade` | cases, baseline, change (owner gate), candidate, compare (loops back to change), log | Any agent edit with evidence (`agent-eval`) |
| `revamp` | record, review-look and review-flow in parallel, direction, approve-direction (owner gate), first-page, approve-first-page (owner gate), rest, prove (loops back to rest), accept (owner gate), log | An existing site gets a new look, a better flow or an upgrade (`revamp`) |
| `recon` | scan and map, then audit, explore, scout, research in parallel, then synthesize | Overseer Mode stage 3 |

`$FLOW graph card` draws any of them. Project-specific workflows go in `team/workflows/<name>.json` and override bundled ones with the same name. They are committed, so changes to the process are reviewed like code.

## Running one

```bash
$FLOW start card --var card=P1-03 --var owner=backend --var "acceptance=pnpm vitest run tests/orders.test.ts" --var autonomy=guided --var sensitive=yes
$FLOW next card-p1-03          # what is ready now; several ready steps may run in parallel
$FLOW begin card-p1-03 build   # dispatch the agent, then:
$FLOW done card-p1-03 build    # runs the step's verify command; only exit 0 passes
$FLOW fail card-p1-03 judge --reason "judge: refund amount not validated (team/reports/P1-03-judge.md)"
$FLOW approve card-p1-03 owner-review --by <owner's name>
$FLOW status                   # every open run; use at the start of a session to resume
```

The loop for the lead:
1. `next`. For each ready step, `begin`, then dispatch its agent (fresh context, with the directive path, owned paths, and on a retry the `retry_reason` from `status`). Independent ready steps run in parallel, each builder in its own worktree.
2. When the agent returns, `done` (verification decides) or `fail` with the reason.
3. A `fail` on a step with `on_fail` loops back to that earlier step and re-runs everything after it, using the earlier step's retry budget. Out of budget means **blocked**: stop and tell the owner in plain words.
4. A gated step waits in `awaiting_approval` until `approve --by <person>`. Agents cannot approve; the tool refuses agent names.

## Writing a workflow

```json
{
  "name": "release", "version": 1, "inputs": ["version"], "command_vars": [],
  "steps": [
    {"id": "checks", "agent": "judge", "verify": "pnpm test && pnpm build", "retries": 1},
    {"id": "notes", "agent": "lead", "depends_on": ["checks"], "does": "Release notes from the task log."},
    {"id": "approve", "agent": "owner", "depends_on": ["notes"], "gate": "owner"},
    {"id": "tag", "agent": "lead", "depends_on": ["approve"], "when": "not dry_run"}
  ]
}
```

Fields: `id`, `agent` (`lead`, `owner`, or an agent name; `{{vars}}` allowed), `does`, `depends_on`, `when` (`var`, `not var`, `var == value`, `var != value`, joined with `and`/`or`; never code), `retries` (0 to 5), `verify` (shell command; `{{vars}}` are shell-quoted unless listed in `command_vars`), `on_fail` (an earlier step this one depends on), `gate: "owner"`. `$FLOW validate <name>` checks ids, dependencies, cycles, conditions and loop-back targets.

Keep workflows short. A step is a unit someone can verify. If a step needs a paragraph of instructions, that belongs in a directive or a skill, and the step points to it.

## Safety

- `verify` runs a shell command from a committed workflow file. Review workflow files like code; never start a workflow from a file you did not read.
- One run stops at 60 attempts in total, whatever the retry settings.
- State writes are atomic, and the event log in each run file is the audit trail: who approved what, every failure reason, every retry.

## Stats

`$FLOW stats` reads every run: per agent, steps, attempts, first-pass rate, failures, blocks. The agents with the lowest first-pass rate are where `agent-eval` and `grow` should look first.
