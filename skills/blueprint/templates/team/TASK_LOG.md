# Task log

**The record of what's actually done.** To answer "where are we", read the end of this file. It survives context resets and new sessions.

Rules:
- Every agent (and the lead, for its own work) appends **one entry before it finishes**: one run, one entry, never batched, never edited afterwards. Newest at the bottom.
- Get the time with `date "+%Y-%m-%d %H:%M %Z"`.
- Status is `done`, `partial` or `blocked`. `done` needs its verification command and result.

Entry format:

```
## YYYY-MM-DD HH:MM TZ · <agent> · <card ID> · <done|partial|blocked>
- Directive: team/directives/<file> (or "none")
- Changed: <paths>
- Verified: <command> → <result>
- Decisions: <what was decided, or "none">
- Blocking / next: <what's open, who's next>
```

---
