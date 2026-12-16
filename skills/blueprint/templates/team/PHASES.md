# <Project> phases

Each phase maps to agents, skills and a gate the owner approves. **What's actually done is in `TASK_LOG.md`, not here.**

Card states: Backlog → Ready → Running → Review → Done (or Blocked). Cards that span layers get a directive before anyone builds.

| Phase | Scope | Agents (in order) | Skills / reviewers | Gate (owner approves) |
| --- | --- | --- | --- | --- |
| P0 Setup | Docs imported, blueprint, roster, knowledge base | lead, researcher | blueprint, research | Pack reviewed |
| P1 <Foundation> | <…> | <architect → data → backend → frontend → qa> | <…> | <something the owner can see and check> |

## P1 cards

| Card | Title | Owner | Reviewers | Weight | Depends on |
| --- | --- | --- | --- | --- | --- |
| P1-01 | <Scaffold> | <agent> | <…> | Normal | none |
