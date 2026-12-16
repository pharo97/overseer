---
name: verify-this
description: "Prove or disprove a specific claim with fresh evidence: restate it falsifiably, capture a baseline and a treatment, compare, and return VERIFIED, NOT VERIFIED or INCONCLUSIVE. Use for \"verify this\", \"prove it works\", \"did this fix it\", before any agent says fixed or done, and whenever a passing typecheck is being used as proof of behavior."
---

<!-- Adapted from poteto/plugins cursor-team-kit/verify-this (MIT, Cursor). -->

# Verify This

Verification is not a recap. It proves or disproves one claim with evidence someone else can rerun. "It compiles" and "tests pass" are evidence about compilation and tests, not about the claim, unless a test directly exercises the claimed behavior.

## Workflow

1. **Restate the claim falsifiably:** condition, metric, threshold. "The checkout page no longer double-charges when the button is clicked twice: two clicks within 500 ms create exactly one charge row."
2. **Pick the smallest surface that could disprove it:** a focused test, a repro script, a curl request, a CLI transcript, a browser screenshot, a timing run, a heap snapshot.
3. **Baseline:** run it against the old state (the merge base, the parent commit, `git stash`, or the broken repro).
4. **Treatment:** run the exact same thing against the new state. Same command, same data, same warmup.
5. **Compare the raw artifacts.** Numbers, output, screenshots, responses.
6. **Return exactly one verdict.**

If the claim is vague ("the code is cleaner"), ask for a measurable version before doing anything.

## Verdicts

- `VERIFIED`: baseline and treatment differ in the predicted direction, past the threshold, with no obvious confound.
- `NOT VERIFIED`: no change, the wrong direction, or short of the threshold.
- `INCONCLUSIVE`: no valid baseline, a noisy signal, a measurement that failed, or an environment difference that spoils the comparison.

## Artifacts

When it is safe to write files, keep them under `.overseer/verify/<claim-slug>/` (`claim.md`, `baseline/`, `treatment/`, `verdict.md`) and make sure `.overseer/` is gitignored. If the artifacts could hold secrets, customer data or private prompts, keep only minimal inline evidence.

## Output

```text
VERIFIED | NOT VERIFIED | INCONCLUSIVE
Claim: <falsifiable claim>

Evidence:
<metric or artifact>: baseline=<...>, treatment=<...>, delta=<...>, threshold=<...>
Rerun: <the exact command>

Reasoning:
<one short paragraph naming the evidence and any confounds>
```

Never soften a negative result. A clear `NOT VERIFIED` is useful.
