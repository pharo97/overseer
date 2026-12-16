---
name: build-loop
description: "Run project cards through plan → build → de-sloppify → judge, one card at a time, with a machine-decidable acceptance command, a judge who is never the builder, retry caps, risk-weighted checking, anchors, and safe parallel lanes in git worktrees. Use when building a planned project card by card, setting up team/LOOP.md, or deciding how much checking a change needs."
disable-model-invocation: true
argument-hint: "[card ID | setup]"
---

# Build loop

`setup` writes this as `team/LOOP.md` (with the project's numbers filled in) for the owner to approve. A card ID runs that card.

## When a loop fits

All four must hold, or build by hand:
1. The work repeats in one shape (many cards).
2. Verification is automatable: every directive names one acceptance command.
3. The budget can take it, under a cap the owner sets.
4. Agents can run things and see results (shell, local database, browser, tests).

## Two levels of feedback

- **Execution** (agents): build a card until its acceptance command passes.
- **Judgment** (the owner): approves phase plans, directives that change locked decisions, phase gates, and every merge to `main`. The machine never decides whether the goal is right, and never merges.

## Shape

```
PLAN ─► BUILD ─► DE-SLOPPIFY ─► JUDGE ─ pass ─► PR ─► OWNER MERGES ─► next card
                                  └─ fail: retry BUILD with the judge's report (max 3)
```

1. **Plan.** The architect writes the directive (the `directive` skill) with a machine-decidable acceptance script, committed first as the spec commit.
2. **Build.** The owner agent works on branch `card/<id>-<slug>` (its own worktree when lanes run in parallel). It may not change the acceptance script or spec tests.
3. **De-sloppify.** A fresh agent runs the `deslop` skill over the card's changed files. No new behavior.
4. **Judge.** The `judge` agent, never the builder, runs the acceptance command, the full checks (build, typecheck, lint, tests), the ground-rule checks and the reviewers the directive names. It writes `team/reports/<ID>-judge.md`. Deterministic checks decide; blocking reviewer findings fail the card. High-risk user-facing cards (auth, money, prices, email, public pages) get a second independent judge; both must pass.
5. **PR.** The lead opens it with the directive, the log entry and the judge report. The owner merges.
6. **Log.** Every role appends its own `team/TASK_LOG.md` entry (the `task-log` skill).

To keep this shape across sessions, run each card as a `card` run with the `workflow` skill (`flow.py start card ...`): it records attempts, loop-backs and gates in `team/runs/`, refuses to mark a step done until its verify command passes, and resumes from disk. The `card` workflow is this loop written as data; adjust it per project in `team/workflows/card.json`.

## Weight by risk

| Weight | Steps | For |
|---|---|---|
| Full | Tests first → build → de-sloppify → independent judge (second judge if user-facing and high risk) | Schema, access rules, auth, money, scoring maths, anything showing prices |
| Normal | Tests first → build → one combined judge (acceptance plus a deslop read) | Scaffolding, shared types, UI ports, glue |
| Light | Build or measure → the lead checks against the directive | Research, spikes, reports |
| Gate | Full QA pass over the phase | End of each phase |

The directive names the weight. The lead may raise it, never lower it without the owner. The builder never judges its own card.

## Anchors

Reconcile against external facts, not only assertions: a worked example from the spec with its known answer, the table count in the schema doc, seed counts, response shapes against the API doc, screenshots against approved references, measured budgets.

## Damping

| Rule | Default |
|---|---|
| Retries per card | 3. The same failure twice brings in the `debugging` skill or a debugger agent |
| Escalation | After 3 failed judgments the card is Blocked and the loop stops for the owner |
| Scope guard | Touching files outside the owner's paths fails the judge |
| Spec guard | Changing acceptance scripts or spec tests fails the judge |
| Usage | Do not start a card above the owner's usage cap (for example 75% of the 5-hour window, 70% weekly) |
| Wall clock | 60 minutes per attempt, then stop and report |
| Progress | Two Blocked cards in a row freeze the loop; the lead runs `/overseer loops` and reports |

## Parallel lanes

Read-only agents (reviewers, research, audits) may always run side by side. Builders run in parallel only when all hold:
1. One git worktree per lane, each on its own `card/<id>-<slug>` branch cut from `main`.
2. The cards' path-ownership rows do not overlap, and the pair is listed as parallel-safe.
3. Neither needs the other's result.
4. One lane at a time may change the lockfile or shared types.
5. Usage headroom for every lane; at most 3 lanes.
6. PRs merge one at a time, each rebased first; the next lane reruns its acceptance after each merge.

## Landing in stages

1. **By hand** for the first card or two: dispatch each role interactively and confirm the judge really decides.
2. **Subagent loop** for the rest of the phase, stopping at each PR.
3. **Scheduled** only for maintenance (nightly full checks, weekly dependency and research refresh), never for building.

## Failure modes this guards against

Platitude goals (one exit-code command per card); the builder grading itself (separate judge); gaming the verifier (spec files off limits); spinning (retry cap, freeze); the wrong goal run to completion (the owner approves plans, gates and merges).
