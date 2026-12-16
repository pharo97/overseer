# Capability gap analysis

Mission capabilities against what Overseer does today. Status: **Strong**, **Partial**, **Missing**. Evidence points at files.

| # | Capability | Status | Evidence | Gap | Fix (roadmap item) |
|---|---|---|---|---|---|
| 1 | Audit codebase and AI environment | Strong | `overseer_scan.py`, `audit-checklist.md` | Code side is coarse (counts, big files) | R2 project map |
| 2 | Understand agents, skills, hooks, workflows, memory | Strong | scanner sections per type | Results are not persisted between sessions | R2 |
| 3 | Deep project intelligence (routes, schema, commands, deploys) | Partial | stack detection only | No reusable model; rediscovered every session | R2 |
| 4 | Identify weaknesses | Strong | scorecard, boost playbook | | |
| 5 | Create specialized agents | Strong | 25 templates, `agent-forge.md` | Forged agents ignore native `memory`, `isolation`, `maxTurns`, `skills` | R5 |
| 6 | Upgrade agents, prove it helped | **Missing** | `boost`, `grow` edit agents with no measurement | No evals, baselines, history or regression detection | R3 agent evaluation |
| 7 | Capability matching, avoid proliferation | Partial | `catalog.md` maps signals to roles | No consolidation rules, no evidence of use | R5 + R3 stats |
| 8 | Persistent multi-agent workflows | Partial | `build-loop` prose, `TASK_LOG.md` | No definitions, dependency scheduling, retry state, gates or resume as data | R4 workflow engine |
| 9 | Autonomous execution and verification loops | Strong (loop) / Partial (team) | `seer-loop` hook; judge agent | Parallel lanes are prose; no step state | R4, R5 |
| 10 | Memory: project, agent, cross-project | Partial | `team/`, prose playbook | No agent memory; cross-project privacy unenforced; no confidence | R5 agent memory, R6 playbook |
| 11 | Continuous optimization with evidence | Missing | | No metrics on retries, first-pass rate, blocks | R3 + R4 stats |
| 12 | Research and discover capabilities | Strong | `research`, `scout` with vetting | | |
| 13 | Security: approval for destructive ops | Partial | prose hard stops | Not enforced structurally in autopilot; lint configs and acceptance scripts editable | R7 guard hook |
| 14 | Audit trail and rollback | Partial | task log, safety commits per card | Guard decisions not logged | R7 |
| 15 | Platform portability | Partial | Codex install, prose notes | No capability matrix or spec-compliance check | R8 |
| 16 | Overseer's own quality | **Missing** | no committed tests, no CI | Regressions in hooks or scanner would ship silently | R1 |

## Biggest risks if left alone
1. **Unverifiable upgrades** (#6): Overseer could make agents worse while reporting progress. This contradicts its own core rule.
2. **Fragile long runs** (#8): a compacted context or a new session can lose which step, attempt or gate a card was on.
3. **Silent privacy leaks** (#10): the cross-project playbook has no guard.
4. **No tests on the plugin itself** (#16): every later change raises the chance of breaking hooks that run on every session.
