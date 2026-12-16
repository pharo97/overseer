# <Project> build plan

The team's long-lived memory for **how** we build. Product truth stays in `docs/`. Changes to §1 need the owner's OK; the lead records them here and logs them in `TASK_LOG.md`.

## §1 Locked decisions

| ID | Decision | Why / consequence |
| --- | --- | --- |
| D1 | <e.g. Local first: no cloud deploys or paid keys until the owner says so> | <why, and what it forces> |

## §2 Open decisions

| ID | Question | Who proposes | Needed by |
| --- | --- | --- | --- |
| O1 | <question> | <agent → owner> | <card or phase> |

## §3 Gap map

| Area | Spec status | Gap the team must close | Where |
| --- | --- | --- | --- |
| <Schema> | <what docs define> | <what is missing> | <card> |

## §4 Path ownership

| Agent | Owns | Must not touch |
| --- | --- | --- |
| <agent> | `<paths>` | `<paths>` |

Shared files (lockfile, shared types, app config): one writer at a time.

**Parallel-safe pairs:** <card A + card B>, … Anything not listed runs alone.
