---
name: interrogate
description: "Adversarial multi-reviewer critique of a change or design, synthesized into Act on / Consider / Noted / Dismissed with a lead-judgment filter against nitpicks. Use for \"interrogate\", \"challenge this\", \"stress test this\", \"tear this apart\", \"find blind spots\"."
disable-model-invocation: true
argument-hint: "[diff | files | design doc]"
---

<!-- Adapted from poteto/plugins pstack/interrogate (MIT, Lauren Tan). Model diversity adapted to Claude Code subagents. -->

# Interrogate

Several independent reviewers attack the same change. Agreement across them is strong signal; a lone finding is worth reading but weaker. The deliverable is a verdict, not edits.

## 1. Scope

What the user named, otherwise `git diff $(git merge-base HEAD main)...HEAD`, otherwise uncommitted changes. Package the diff plus the context files a reviewer needs.

## 2. Intent

Write one paragraph: what is this change trying to do? Use the user's words, commits and the PR description. Reviewers challenge how well the change achieves the intent, not the intent itself. If you cannot tell, ask.

## 3. Reviewers

Launch three read-only general-purpose subagents in one message. Diversity comes from different models and different lenses:

| Reviewer | `model` | Lens |
|---|---|---|
| A | `opus` | Correctness and security: trace inputs to sinks, edge cases, concurrency, idempotency |
| B | `sonnet` | Structure: boundaries, layering, bolted-on vs integrated, legacy dual paths, complexity budget |
| C | `haiku` or `sonnet` | The hostile user and the next maintainer: what breaks in real use, what will confuse a reader in six months |

Every reviewer gets the same intent, diff and rubric below, and returns findings as: title, `file:line`, the concrete execution path, severity, suggested fix.

**Rubric:** correctness (empty, null, boundary values, races, swallowed errors, runs twice, crashed halfway); root cause vs symptom (guards that mask invariant violations, retries hiding broken contracts, casts silencing modeling errors, instructions where a type or lint would do); structure (validation at boundaries, matching access patterns, old and new APIs both alive); verification (tests of behavior, a test for the bug being fixed, checks of the real thing rather than a proxy); complexity (single-call-site abstractions, config for cases that do not exist, dead code); security (only traceable paths).

## 4. Lead judgment

You are the lead, a pragmatic senior engineer with context the reviewers lack. Filter hard:
- **Nitpick gravity.** Reviewers fill space. If a reviewer found only nits, the code is probably fine; say so.
- **Hypothetical vs actual.** "What if this is null" only counts if a caller can pass null. Trace it.
- **Premature abstraction.** Does this code need to vary a second way? If not, dismiss.
- **"I'd have done it differently"** is not a finding without a concrete problem.
- **Missing context.** Patterns consistent with the codebase, or code the change did not touch, are dismissed gracefully.
- Take security and correctness findings seriously even from one reviewer.

## Output

```
### Intent
### Reviewers      (one line each: model, lens, N findings)
### Act on         (max 5: what, who raised it, why it matters)
### Consider       (the tradeoff for each)
### Noted
### Dismissed      (with the reason, so the user can override)
### Agreement map  (where reviewers agreed and diverged, and what that says)
```

Do not apply changes. Offer to.
