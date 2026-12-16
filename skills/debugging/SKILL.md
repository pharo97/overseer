---
name: debugging
description: Systematic debugging for anything broken, failing, flaky or behaving unexpectedly. Reproduce, isolate, form one hypothesis at a time, instrument, fix the root cause, verify, add a regression test. Use whenever a test fails, a build breaks, or behavior surprises you, and when the same fix attempt has failed twice.
---

# Debugging

## Procedure

1. **Reproduce** reliably. Write the exact command or steps. If you cannot reproduce it, you cannot verify a fix.
2. **Capture** the exact error, stack trace, environment, versions and recent changes (`git log -p -5`, `git diff`).
3. **Narrow** the scope: which layer, file, request or input triggers it? Find the smallest input that reproduces it. `git bisect` when it used to work.
4. **One hypothesis at a time.** Write it down before testing it.
5. **Instrument before changing code.** Add logging or a breakpoint, read the actual values. Do not guess.
6. **Fix the root cause**, not the symptom (see the `fix-root-causes` principle). A null check that silences a crash is a symptom fix.
7. **Check for the pattern.** Grep for the same mistake elsewhere and fix all instances.
8. **Verify** the original case and nearby edge cases (the `verify-this` skill for anything non-trivial).
9. **Regression test** that fails before the fix and passes after.
10. **Remove** debug output.

## Questions

- What changed recently?
- Local, staging, or only production? Consistent or intermittent? All users or a subset?
- What do the logs and traces actually say?
- Fails after a restart? Suspect stale state (caches, lock files, config, serialized state) before code.

## Rules

- Never change several things at once.
- Never silence an error to make the symptom go away.
- Same failure twice in a row: stop, re-read the evidence, and form a new hypothesis rather than retrying a variant of the old fix.
