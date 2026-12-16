---
name: thermos
description: "Deep two-pass branch review: launches the thermo security/correctness reviewer and the thermo code-quality reviewer in parallel, then merges their findings into one verdict. Use for \"thermos\", \"thermo-nuclear review\", \"deep review\", or before merging anything risky."
disable-model-invocation: true
argument-hint: "[base branch | PR number | path]"
---

<!-- Adapted from poteto/plugins thermos (MIT, Cursor). -->

# Thermos

Two independent, harsh reviewers look at the same change from different angles. You merge what they find.

## Workflow

1. **Scope.** Use what the user named (a PR, a branch, paths). Otherwise diff the current branch against its base: `git diff $(git merge-base HEAD main)...HEAD`, falling back to uncommitted changes.
2. **State the intent** in one paragraph, from the user's words, commit messages and the PR description.
3. **Launch both reviewers in one message**, in parallel, with the same scope and intent:
   - the `thermo-security-reviewer` agent for bugs, broken callers, security holes, devex breakage and feature-flag leaks.
   - the `thermo-quality-reviewer` agent for structure, spaghetti growth, files crossing 1,000 lines, thin wrappers and missed simplifications.
   Tell each to read the surrounding code, not only the diff.
4. **Synthesize.** Dedupe across reviewers. A finding both raised gets more weight. Resolve disagreements yourself with full context. Sort into the buckets below.

## Output

- **Verdict:** ship, ship after fixes, or rework. One line.
- **Act on:** blockers, each with `file:line`, the concrete failure case, the fix, and which reviewer raised it. Five items at most; if you have more, you are not filtering hard enough.
- **Consider:** real but debatable, with the tradeoff.
- **Dismissed:** what you rejected and why, so the user can override you.

Do not apply fixes unless the user asks. Offer to.
