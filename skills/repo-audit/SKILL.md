---
name: repo-audit
description: One-shot quality audit of a whole repo or folder, the way the engineer who inherits it and gets paged would do it. Covers bugs, security holes, what breaks under the expected load, risky code without tests, real slowness, and what to delete, merge or split. Ranked findings in plain English. Changes nothing. Use for "audit this codebase", "review the whole repo", "find bloat", "what can I delete".
argument-hint: "[path]"
---

<!-- Adapted from DietrichGebert/ponytail ponytail-audit (MIT, Dietrich Gebert). -->

# Repo audit

Order of importance: correct, safe, holds under load, tested, fast, lean.

## 1. Map first

- Audit what the user names, otherwise the whole repo.
- Read the README, build and deploy config, dependency list, entry points (main, routes, handlers, jobs, CLI) and tests.
- Find the expected load (one person running a script, or many users and processes) and judge scale against it. Say which load you assumed.
- Trace the main flows end to end: user input, money, auth, data writes, background jobs, shared state.
- Big repo: go deep where mistakes cost most. Say what you did not read. Read-only Explore subagents may fan out over separate areas.

## 2. Look for

1. **Bug.** Wrong result, crash, missed edge case (empty, zero, last item, rounding, time zones), callers that disagree with a function's return, one rule applied two ways.
2. **Risk.** Injection, weak randomness, secrets in code, unchecked user input, swallowed errors, writes in the wrong order, missing transactions.
3. **Scale.** Check-then-write races, every process doing the same work, lists or memory that only grow, a query per item, O(n²) on big input, per-process state that must be shared.
4. **Missing test.** Risky logic with no test that fails when it breaks. One good test, not coverage.
5. **Speed.** Big slowdowns are problems; small wins are suggestions.
6. **Lean.** Dead code and unused options (delete); two helpers doing one job (reuse, name the path); hand-rolled stdlib or a dependency doing a few lines' work; one-implementation interfaces and pass-through wrappers (yagni); near-copies that must change together (merge); one function doing unrelated jobs (split by job, never by line count).

## 3. Check before reporting

- Every finding needs a concrete case: "this input leads to this wrong result". No case, no finding.
- Grep the whole tree (tests, fixtures, config, string and dynamic references) before calling anything unused.
- A `shortcut:` comment that names its limit is a decision, not a finding, unless the expected load already crosses it.
- Propose the smallest fix; prefer fixes that delete code. No style taste, no "consider".

## 4. Output

Plain English, short sentences, terms explained the first time. Start with `What this repo does:` (two or three sentences, plus the assumed load). Then numbered findings across **Must fix**, **Should fix**, **Nice to have** (at most 20; say how many smaller ones you left out). Each finding has four parts:

```
2. **Orders land on the wrong day** (`billing/close_day.py:40-52`)
   - What this is: the midnight job that bills the day's orders.
   - Problem: it takes "today" from the server clock in UTC, so a 00:30 Berlin order bills to the day before.
   - Fix: compute the day in the shop's time zone, one line.
   - If we skip it: late orders show the wrong date and accounting fixes them by hand.
```

End with `Verdict:` (healthy, or what to fix first), `Lean: -N lines, -M dependencies possible.` when relevant, and `Not checked:`.
