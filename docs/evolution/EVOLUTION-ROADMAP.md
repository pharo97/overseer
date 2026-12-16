# Evolution roadmap

Ranked by expected benefit against cost and risk. Scores 1 (low) to 5 (high); priority = impact x feasibility / (complexity + risk).

| ID | Item | Impact | Feasibility | Complexity | Risk | Depends on | Measurable benefit |
|---|---|---|---|---|---|---|---|
| R1 | Test suite and CI for the plugin; validator gains personal-path, Unicode and Agent Skills spec checks | 4 | 5 | 2 | 1 | | every script and hook covered; CI red on regressions |
| R3 | Agent evaluation system (`agent-eval`, `evalkit.py`) | 5 | 4 | 3 | 1 | R1 | upgrades produce IMPROVED / REGRESSED / INCONCLUSIVE with data |
| R4 | Workflow engine (`workflow`, `flow.py`): DAG, conditions, retries, gates, resume, stats | 5 | 4 | 3 | 2 | R1 | runs survive new sessions; per-agent first-pass rate and retries |
| R2 | Project map (`project_map.py`) with staleness fingerprint | 4 | 5 | 2 | 1 | R1 | no rediscovery; agents load one file |
| R7 | Guard hook: structural hard stops while Overseer Mode is active; config and spec protection; audit log | 4 | 4 | 2 | 2 | R1 | risky commands always reach the owner |
| R6 | Playbook tool with leak guard, confidence and promotion rules | 4 | 4 | 2 | 1 | R1 | private terms blocked before writing |
| R5 | Native agent features in forge (memory, isolation, maxTurns, skills) + consolidation rules | 3 | 5 | 1 | 2 | | fewer, better-scoped agents |
| R8 | Platform capability matrix and adapter notes | 2 | 5 | 1 | 1 | | honest behaviour per harness |
| R9 | Symbol-level code intelligence (LSP or tree-sitter) | 3 | 2 | 4 | 3 | R2 | recommended via scout (serena), not built |
| R10 | Semantic retrieval over knowledge | 2 | 2 | 4 | 3 | R6 | deferred until knowledge outgrows files |
| R11 | Always-on observation hooks for learning (ECC instinct style) | 2 | 3 | 3 | 3 | R6 | deferred: cost on every tool call, privacy surface |

## Phases

**Phase 1: Foundations.** R1, R2. Nothing else is safe to build without tests, and every later feature reads the project map.

**Phase 2: Proof.** R3. Evals turn "better agent" into a measurement. The upgrade protocol becomes: baseline, change, candidate, compare, keep or revert.

**Phase 3: Orchestration.** R4. Cards, phase gates, recon and agent upgrades become versioned workflow definitions; runs persist in `team/runs/`; the session hook resumes them; `stats` feeds the retro.

**Phase 4: Memory and control.** R5, R6, R7. Native agent memory, guarded cross-project learning, structural hard stops with an audit trail.

**Phase 5: Portability and polish.** R8, docs, ADRs, README.

**Deferred with reasons:** R9 (dependency weight; serena does it well), R10 (not justified at current scale), R11 (cost and privacy; gate-time learning is enough).

## Compatibility promises
- Every existing command, mode, skill name, hook and install path keeps working.
- New scripts are Python 3 standard library only, run with `python3 -I`.
- New state lives in `team/` (committed, human-readable JSON or markdown) or `.overseer/` (local).
- Nothing new runs without the owner choosing it; the guard hook only ever escalates to "ask".
