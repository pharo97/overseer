---
name: task-log
description: Append one entry to team/TASK_LOG.md, the project's append-only record of what is actually done (who, which card, what changed, how it was verified, decisions, what is next). Use at the end of every agent run and every lead planning step, and read the end of the log at the start of a session to answer "where are we".
argument-hint: "<agent> <card> <done|partial|blocked>"
---

# Task log

Chat history disappears. `team/TASK_LOG.md` does not. It is how the next session, and the next agent, knows what happened.

## Rules

- One run, one entry, appended **before you finish**. Never batched, never edited afterwards, newest at the bottom.
- Status `done` needs the verification command and its result. Without them, the status is `partial`.
- `blocked` names what blocks it and who can unblock it.
- No secrets, keys or personal data in entries.

## Append

```bash
bash <this skill's dir>/scripts/log-task.sh <agent> <card> <done|partial|blocked> \
  "<directive path or none>" "<changed paths>" "<command → result>" "<decisions or none>" "<blocking / next>"
```

The script creates `team/TASK_LOG.md` with its header if it is missing, stamps the local time, and appends:

```
## YYYY-MM-DD HH:MM TZ · <agent> · <card> · <status>
- Directive: …
- Changed: …
- Verified: …
- Decisions: …
- Blocking / next: …
```

Writing the entry by hand in that exact format is fine too.

## Reading it

At the start of a session, `tail -60 team/TASK_LOG.md` before anything else. The last entries tell you the current card, what is blocked, and who is next.
