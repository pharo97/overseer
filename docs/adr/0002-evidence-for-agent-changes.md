# 0002. Agent changes need evidence

Status: accepted (v1.3.0)

## Context
Boost, forge and grow edit agents. Nothing showed whether an edit helped, so Overseer could make agents worse while reporting progress.

## Decision
Add `evalkit.py`: cases with fixed checks, results tied to hashes of the agent file and of the case, pass@k and pass^k, and a comparison that only says IMPROVED or REGRESSED with at least three trials per case per version. A changed check makes the comparison INCONCLUSIVE. The agent under test cannot grade itself.

## Consequences
- Upgrades follow baseline, change, candidate, compare. Regressions are reverted.
- Trials cost agent runs, so evals focus on agents with low first-pass rates (from `flow.py stats`).
- Rejected: model self-evaluation as a gate (ECC's own self-evaluation skill says it is not one).
