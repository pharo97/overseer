# <ID> <Title> directive

Written by the architect (or the lead for single-agent cards). Specialists build from this file, not from chat. Save as `team/directives/<ID>-<slug>-DIRECTIVE.md`.

- **Card:** <P1-03>
- **Owner agent:** <agent>
- **Reviewers:** <agents>
- **Loop weight:** <Full | Normal | Light>
- **Status:** draft → approved (by the lead; by the owner when it changes a locked decision)

## Goal
One or two sentences: what will be true when this is done.

## Scope
- [ ] Exactly what to build, as a checklist.
- Paths the owner may touch (inside its BUILD-PLAN §4 row).

## What already exists
Files, tables, types and endpoints this builds on, with paths. Relevant `TASK_LOG.md` entries.

## Inputs and contracts
Shared types, spec sections (`docs/…`), ERD tables, request and response shapes, fixtures.

## Out of scope
What not to do here even if it looks related, and where it will be handled.

## How it will be checked
- **Acceptance command:** `<tests/accept/<ID>.sh>`, exits 0 on pass, 1 on fail. Written and committed before the build; the builder may not change it.
- Other commands that must pass (typecheck, lint, tests, migrations reset).
- Specific assertions (for example "the worked example scores 79").
- Scope guard: the diff touches only the allowed paths plus `team/TASK_LOG.md` and `team/reports/<ID>-judge.md`.
- Reviewers and what each looks for.
- Ground rules this card could break, and the check for each.

## Open questions
For the owner, before or during the build. Answers are recorded here, and in BUILD-PLAN when they become decisions.
