---
name: encode-lesson
description: Turn a repeated correction or mistake into the strongest durable guardrail (a type, lint rule, test, hook, database constraint, or a one-rule file in .claude/rules/) instead of another paragraph in CLAUDE.md. Use when the user corrects the same thing twice, says "remember this" or "stop doing X", or when CLAUDE.md is growing with one-off instructions.
argument-hint: "[the lesson]"
---

<!-- Built on poteto/plugins principle-encode-lessons-in-structure and continual-learning (MIT). -->

# Encode a lesson

If you have to tell an agent twice, the instruction is the symptom. Encode the rule where it enforces itself.

## 1. State the lesson as a rule

One sentence, testable: "Money crosses module boundaries as integer minor units, never as a float." Name the failure it prevents and where it happened (`file:line`, commit, or the conversation).

## 2. Pick the strongest rung that works

Agents copy what the surrounding code already does, so a weak guard becomes the next template. Go as high as the situation allows:

1. **Unrepresentable state.** A type, branded primitive or discriminated union that makes the mistake fail to compile.
2. **Database constraint.** `CHECK`, `NOT NULL`, foreign key, unique index, RLS policy.
3. **Lint rule or banned API.** ESLint `no-restricted-imports` / `no-restricted-syntax`, Ruff rule, a custom grep check in CI.
4. **Test.** A test that fails when the rule is broken (including "ground-rule" scans over the source tree).
5. **Hook.** A Claude Code `PreToolUse` or `PostToolUse` hook in `.claude/settings.json` that blocks or warns.
6. **Canonical helper** everyone is told to use, with the old way removed.
7. **A one-rule file** in `.claude/rules/<rule-name>.md` (add `paths:` frontmatter to scope it to the files it governs).
8. **A line in CLAUDE.md or AGENTS.md.** Last resort, for judgment calls only, with an example of the failure.

## 3. Apply it now

Implement the guardrail, run it against the current code, fix or list the existing violations. Then delete any older prose instruction it replaces. Recording without applying does not count.

## 4. Route the rest

- One-off fact about this project: a short bullet in the project's memory (`team/TASK_LOG.md` decision line, or AGENTS.md "Learned facts").
- Recurring workflow: a skill.
- Systemic, cross-project: a principle (see the `principles` skill) or a rule in the Overseer starter.

## Keep instruction files lean

When CLAUDE.md or AGENTS.md passes about 200 lines, or holds rules a machine could check, run this skill over it: move enforceable rules down the ladder, move path-specific guidance into `.claude/rules/` files with `paths:` or nested `AGENTS.md` files, and leave the top file as a map.

## Output

The rule, the rung you chose and why higher rungs did not fit, the files changed, the violations found, and the prose you deleted.
