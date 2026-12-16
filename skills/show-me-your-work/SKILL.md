---
name: show-me-your-work
description: "Keep a reviewable decision trail for long, unattended or multi-phase work: a TSV log, one row per decision (what, why, evidence, result), audited against what actually happened and checked by a fresh reviewer before handing back. Use for autonomous runs, loops, migrations, or any work a human reviews after stepping away."
argument-hint: "[log path]"
---

<!-- Adapted from poteto/plugins pstack/show-me-your-work (MIT, Lauren Tan). -->

# Show me your work

A decision trail lets a reviewer reconstruct what was decided, why, and on what evidence, without rereading the transcript. It complements the project's `team/TASK_LOG.md` (one entry per run, see the `task-log` skill): the task log says what got done, this log says how each fork was chosen.

## Format

One TSV file, one row per decision. Columns: `ts`, `phase`, `decision`, `why`, `evidence`, `result`. Cells stay on one line. Evidence is a pointer (commit SHA, PR, `file:line`, artifact path), never a paragraph.

Append rows with the helper, which stamps the time, writes the header once, strips tabs and newlines, and neutralizes spreadsheet formulas:

```bash
bash <this skill's dir>/scripts/log.sh .overseer/decisions.tsv "<phase>" "<decision>" "<why>" "<evidence>" "<result>"
```

Write rows the way you would tell a teammate. Plain words (the `unslop` skill applies). Log forks, completed units with their verification, pivots and reverts with their trigger, blockers. For loops, one row per iteration. Skip the trivial.

## Where it lives

`.overseer/decisions.tsv`, or `.overseer/<task-slug>.tsv` when several efforts run at once. Keep `.overseer/` gitignored. Commit the log only when a reviewer needs the trail to trust the result (a large port, a multi-week migration).

## Rules

- One row, one decision. If it does not fit on a line, the decision is not crisp yet.
- Append only. A wrong call gets a new row that supersedes it.
- Prefer evidence a reviewer can rerun.

## Before handing back

1. **Audit the log against what happened.** Every row maps to a real action; every evidence pointer resolves; every pivot that shaped the work is logged; padding is cut. Fix the log, not the story.
2. **Fresh-eyes review.** Launch a general-purpose subagent on a different model from the one that did the work (`opus` if you ran on `sonnet`, otherwise `sonnet`). It reads the log and the changed files and flags weak evidence, skipped verification, risky choices and gaps a skim would miss.
3. End the reply with an **Attention** section: `reviewed by <model>`, then each flag pointing at specific rows. "No flags" is a valid answer.
