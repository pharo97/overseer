---
name: code-review
description: Everyday single-pass review of a diff or PR for correctness, security, compatibility, performance, tests and maintainability, with labeled comments. Use when reviewing a change before merge or when asked for a second opinion. Escalate to the thermos skill for risky changes (auth, money, data migrations, anything public).
---

# Code review

## Scope

What the user named, otherwise the branch diff against its base, otherwise uncommitted changes. Read the code around the diff: callers of changed functions, the functions they call, and the tests.

## Order

1. Correctness and data loss
2. Security and authorization
3. Backward compatibility and breaking changes
4. Performance and scale
5. Tests
6. Maintainability
7. Style

Never lead with formatting when there is a correctness bug.

## Checklist

- Does it do what the description says?
- Edge cases: empty, null, zero, large, duplicate, concurrent.
- Errors surfaced, not swallowed.
- Authorization on every path; tenant boundaries respected.
- No secrets or unnecessary personal data in code, logs or errors.
- Queries indexed, no N+1, migrations safe and reversible.
- External calls have timeouts and bounded retries.
- Tests check behavior, and the bug being fixed has a test.
- Observable in production; rollback path exists.
- No new slop (run the `deslop` checklist mentally).

## Comment labels

`blocker`, `important`, `nit`, `question`, `praise`. Each comment names the problem, why it matters, and a concrete fix or snippet. Every blocker needs a concrete failure case.

## Output

One paragraph summary and a merge recommendation, then findings by label, then open questions. Found a secret in the diff? Report its location and recommend rotating it; never repeat the value.

Diff too big to review well (roughly 800+ changed lines across unrelated concerns)? Ask for it to be split.
