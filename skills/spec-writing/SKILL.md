---
name: spec-writing
description: Turn an idea, request or vague feature into a buildable specification with scope, non-goals, acceptance criteria, edge cases and risks. Use before building anything non-trivial, when a request is ambiguous, or when the user describes a feature in plain English. For multi-layer cards in a project with a team/ folder, use the directive skill instead.
---

# Spec writing

## Structure

1. **Problem and user.** Who has the problem, how they solve it today, what it costs them.
2. **Desired outcome.** What is true when this is done, in one or two sentences.
3. **Scope and non-goals.** What is in, and what is explicitly out (and where it will be handled).
4. **User stories.** As a [user], I want [capability], so that [outcome].
5. **Acceptance criteria.** Observable and testable statements.
6. **Technical constraints.** Existing types, APIs, schema, performance budgets, compatibility.
7. **Edge cases.** Empty, error, loading, permission denied, duplicate, concurrent, offline, very large.
8. **Success metric.** One primary number and any guardrail numbers.
9. **Risks and open questions.** With who must answer each.

## Acceptance criteria rules

- Observable from outside the code, written from the user's side.
- Cover failure and empty states, authorization, and performance where it matters.
- Bad: "works well", "improve performance". Good: "a user with an expired session lands on login, and returns to the page they asked for after signing in".
- At least one criterion should be checkable by a command (a test, a script, a curl) so an agent can verify it without judgment.

## Quality bar

An engineer can start without a follow-up meeting, and a tester can verify completion without guessing what done means.
