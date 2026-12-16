---
name: shortcut-ledger
description: Collect every `shortcut:` comment (deliberate simplifications that name their limit and upgrade trigger) into one debt ledger and flag the ones with no trigger. Report only. Use for "list the shortcuts", "what did we defer", "tech debt ledger".
disable-model-invocation: true
argument-hint: "[marker word, default shortcut]"
---

<!-- Adapted from DietrichGebert/ponytail ponytail-debt (MIT, Dietrich Gebert). -->

# Shortcut ledger

Deliberate shortcuts are marked `shortcut: <the limit>, <when to upgrade>`. This collects them so a deferral cannot quietly become permanent.

## Scan

```bash
git grep -nE '(#|//|/[*]|--) ?(shortcut|ponytail):'
```

Outside git: `grep -rnE` with the same pattern, skipping `node_modules`, `.git`, build output and caches. If the user names another marker (`TODO`, `HACK`), grep that instead. Skip hits that are not deferrals.

## Output

Grouped by file, one row per marker:

`<file>:<line>, <what was simplified>. ceiling: <the limit>. upgrade: <the trigger>.`

Tag any marker with no upgrade trigger as `no-trigger`; those are the ones that rot. Add `git blame -L<n>,<n>` owners if asked.

End with `<N> markers, <M> with no trigger.` or `No shortcut debt.` Write it to `SHORTCUTS.md` only if the user asks.
