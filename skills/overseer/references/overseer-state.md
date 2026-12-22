# team/OVERSEER.md template

Overseer Mode keeps its place here. The plugin's session hook reads the frontmatter at the start of every session, so keep it accurate. Update it whenever the stage, phase or card changes, and whenever you start waiting on the owner.

```markdown
---
mode: active
autonomy: autopilot
situation: idea
stage: plan
phase: P0
card: none
updated: 2026-01-01 12:00
---

# Overseer

## Goal
<one sentence: what it is and who it is for>

## Version one is done when
- <observable outcome>

## Now
<one or two lines: what is happening right now>

## Waiting on the owner
- <decision, account, key or approval, or "nothing">

## Next
1. <next step>
2. <after that>

## Session notes
- <date>: <what happened in this session, one line>
```

Field values:
- `mode`: `active` (the hook steers new sessions back into the mode), `paused` (`/overseer pause`), `done`.
- `autonomy`: `autopilot`, `guided`, `teach`.
- `situation`: `idea`, `download`, `half-built`, `structured`, `revamp`.
- `stage`: `arrive`, `understand`, `recon`, `plan`, `setup`, `build`, `gate`.
