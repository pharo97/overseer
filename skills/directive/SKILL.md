---
name: directive
description: Write a card directive, the single spec an agent builds from, with goal, scope, owned paths, existing context, contracts, out-of-scope, and a machine-decidable acceptance script that exits 0 or 1. Use before any card that spans layers or agents, before dispatching a builder agent, or when the user says "write the spec for this card".
argument-hint: "<card ID> <title>"
---

# Directive

Agents build from the directive, not from chat. A directive is a contract: what to build, where, and the exact command that decides whether it is done.

## Steps

1. **Read** `team/BUILD-PLAN.md` (§1 decisions, §4 ownership), the card in `team/PHASES.md`, the end of `team/TASK_LOG.md`, and the spec sections the card touches.
2. **Copy** `team/directives/TEMPLATE-DIRECTIVE.md` (or the `blueprint` skill's template) to `team/directives/<ID>-<slug>-DIRECTIVE.md`.
3. **Fill every section.** Scope is a checklist. Owned paths must sit inside the owner's §4 row. "What already exists" names real paths, verified with Glob and Grep.
4. **Write the acceptance script** at `tests/accept/<ID>.sh`:
   - exits 0 on pass and non-zero on fail, and prints which check failed;
   - runs the card's specific assertions (a worked example, a row count, a contract snapshot, an `EXPLAIN` using the index, a screenshot diff);
   - includes a **scope guard** on the card branch: `git diff --name-only $(git merge-base HEAD main)` lists only allowed paths, plus `team/TASK_LOG.md` and `team/reports/<ID>-judge.md`;
   - includes a **spec guard**: the diff does not touch `tests/accept/` or spec-encoding tests;
   - every "must find nothing" grep goes through a helper that treats exit code 2 (grep error) as failure, with `LC_ALL=C`.
   Commit it as the card's **spec commit**, before the build starts.
5. **Set the loop weight** (Full, Normal, Light; see the `build-loop` skill). The lead may raise it, never lower it without the owner.
6. **Open questions** that change a locked decision go to the owner. Do not build past them.

## Bad acceptance, sent back

"Looks good", "works on my machine", "tests pass" (which tests?), anything needing judgment to decide. Each needs a command.

## Done when

A builder could start without asking what the problem is, and a judge could decide pass or fail without asking what done means.
