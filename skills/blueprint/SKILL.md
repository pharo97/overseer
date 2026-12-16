---
name: blueprint
description: "Before building, lay down the project's written memory: a team/ folder with the build plan (locked and open decisions, gap map, file ownership), phases and cards, ERD and flow diagrams, an architecture decision pack, ADRs, owner inputs, a knowledge base and an append-only task log. Use when starting a new project, when a project has code but no plan, docs or memory, or when the user says \"plan this properly\", \"set up the project\", or \"blueprint\"."
argument-hint: "[product brief or docs path]"
---

# Blueprint

Agents do not remember earlier sessions. Files do. A blueprint is the set of files that lets any agent, in any session, answer three questions without the chat history: what are we building, what has been decided, and where are we.

Never start writing product code in a project that lacks these. Planning files are cheap; rewrites are not.

## The pack

| File | Holds | Who writes it |
|---|---|---|
| `CLAUDE.md` | The map: where things live, routing rules, roster, ground rules, conventions. Short. | lead |
| `team/PROJECT-BRIEF.md` | The plain-language one-pager: what, for whom, version-one scope, stack and why, phases, team, owner tasks, risks, costs | lead (the owner approves it) |
| `team/BUILD-PLAN.md` | §1 locked decisions (D1…), §2 open decisions (O1…), §3 gap map, §4 path ownership and parallel-safe pairs | lead (locked decisions need the owner's OK) |
| `team/PHASES.md` | Phases P0…Pn, each with scope, agents in order, skills and reviewers, and a gate the owner approves; cards per phase | lead |
| `team/TASK_LOG.md` | What is actually done. Append only, one entry per run, newest last | every agent |
| `team/LOOP.md` | How we build: plan → build → de-sloppify → judge, weights, damping, parallel lanes (copy from the `build-loop` skill) | lead |
| `team/OWNER-INPUTS.md` | What only the human can provide: accounts, keys, approvals, content, by phase | lead |
| `team/architecture/00-decisions.md` | Architecture pack entry: index of system docs and the decisions waiting on the owner, each with a recommendation | architect |
| `team/architecture/01-system.md` … | System and sequence diagrams per main flow, failure table, capacity, data and identity, limits and resilience | architect |
| `team/ERD.mermaid` | The schema diagram, generated from the source of truth, never hand-edited | data owner |
| `team/adr/NNN-<slug>.md` | One decision each: context, options, decision, consequences | architect |
| `team/directives/<card>-DIRECTIVE.md` | One spec per card (the `directive` skill) | architect |
| `team/knowledge/` | Research with sources (the `research` skill) | researcher |
| `team/reports/` | Judge and audit reports | judge |
| `docs/` | Product source material from the owner. Read-only for agents | owner |

Templates for every file are in `templates/`. Copy, then fill. Delete sections that do not apply rather than leaving placeholders.

## Procedure

1. **Ingest.** Read everything the owner provided (brief, docs, demos, zips, existing code). Put owner material in `docs/` and treat it as read-only. Log the import in `TASK_LOG.md`.
2. **Gap map first.** Before designing, list what the spec defines well and what it leaves open (BUILD-PLAN §3). Each gap gets an owner and the card that closes it. Knowledge gaps go to the `research` skill.
3. **Decisions.** Write each foundational choice as a row: ID, decision, why and consequence. Unsure ones go to §2 Open with who proposes and by when. Anything expensive to reverse gets an ADR.
4. **Diagrams.** Mermaid, committed as text:
   - `erDiagram` for the data model. If the schema lives in SQL or an ORM, generate the diagram with a script (`team/scripts/`) so it cannot drift. Put the regenerate command in the file's first comment.
   - `flowchart` for the system: clients, services, stores, external APIs, queues.
   - `sequenceDiagram` for each main flow, including the failure path.
   - `stateDiagram-v2` for any entity with a lifecycle (orders, bookings, subscriptions).
5. **Architecture pack.** Capacity at three scales (for example 1k, 10k, 100k users) with the first bottleneck at each; access rules per table; limits per endpoint; retries and what happens when each dependency is down. Mark modeled numbers as modeled.
6. **Ownership.** BUILD-PLAN §4: which agent owns which paths, which paths are shared, which card pairs may run in parallel. This is what makes parallel work safe.
7. **Phases and cards.** Small phases, each ending in a gate the owner can check by looking at something. Cards are small enough for one agent run; each names its owner, reviewers and loop weight.
8. **Owner inputs.** Everything an agent cannot do: create accounts, accept terms, enter keys, approve decisions, supply content. Keys go in a gitignored `.env.local`, never in chat.
9. **Roster.** Forge project agents with the Overseer (`/overseer forge`), each following the seven-section standard in the `overseer` skill's `references/agent-standard.md`.
10. **Ground rules.** The handful of product rules that block a merge (for example "facts come from data, never from a model", "money is never a float"). Encode each as a test or lint where possible (the `encode-lesson` skill).
11. **Gate.** Show the owner the pack: decisions needing answers, the phase plan, the owner inputs. Nothing is built until P1 is approved.

## Rules

- `docs/` is the owner's. Engineering notes live in `team/`.
- Locked decisions change only with the owner's OK, recorded in BUILD-PLAN and logged.
- `TASK_LOG.md` is the answer to "where are we". Read its end at the start of every session.
- Keep `CLAUDE.md` a map. Detail lives in the files it points to.
