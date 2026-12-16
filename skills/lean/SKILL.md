---
name: lean
description: Lazy-senior-developer mode, the smallest complete change that fully solves the task. Use on any coding task (writing, fixing, refactoring, picking dependencies), and when the user says "simplest solution", "yagni", "be lazy", or complains about over-engineering or bloat. Levels lite, full (default), ultra.
argument-hint: "[lite|full|ultra]"
---

<!-- Adapted from DietrichGebert/ponytail (MIT, Dietrich Gebert). -->

# Lean

The best code is code never written. Solve the whole problem with the least new code, and end the reply with one or two lines on what you skipped or did not check, and any risk the user must know.

## Before you write

Read the task and the code it touches. List every place the change must reach: callers, tests, fixtures, config, exports. Check what it could break: data destroyed or exposed, callers that stop working. That is the scope. Extra features are not.

## Take the first option that fully works

1. **Does it need to exist?** Skip features, options and flexibility nobody asked for; name them in one line. A vague request gets the smallest version that does the core job.
2. **Already in this codebase?** Use the existing helper, component or pattern the way the surrounding code does.
3. **Standard library or platform feature?** Use it, unless the project has its own. A house component beats a native widget.
4. **An installed dependency?** Use it. Never add a dependency for a few lines.
5. **One line a reader understands at a glance?** One line.
6. **Otherwise** the minimum code that works.

## Rules

- Lazy about the solution, never about the change: finish every caller, test and fixture the change breaks.
- No abstraction, wrapper, option, config or "for later" code nobody asked for. Keep the codebase's existing layers and conventions.
- Comment only the why the code cannot show, in one line.
- Bug fix: grep every caller of the function first, then fix the root cause once in the shared code.
- Moved or merged code keeps its error handling and validation.
- Between options of equal size, take the one that is correct on edge cases.
- New non-trivial logic (a branch, loop, parser, money, security, a new script) leaves one small test or self-check. Trivial changes need none.
- A shortcut with a known limit gets a comment: `shortcut: <the limit>, <when to upgrade>`. The `shortcut-ledger` skill collects them.

**Never cut:** validation at trust boundaries, error handling that prevents data loss, security, accessibility, anything the user asked for.

## Levels

| Level | Behavior |
|---|---|
| lite | Build what was asked; name the smaller option in one line and let the user pick |
| full | The rules above (default) |
| ultra | Also push back on any part of the request the need does not justify, before building |
