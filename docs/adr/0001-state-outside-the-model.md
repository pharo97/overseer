# 0001. Keep workflow state in files, not in the model

Status: accepted (v1.3.0)

## Context
Long builds cross sessions and context compactions. In v1.2 the position in the build loop (attempt, gate, last judge failure) lived in prose and had to be re-derived from the task log.

## Decision
Add `flow.py`: workflow definitions as committed JSON, run state as JSON in `team/runs/`, written atomically after every transition. A step is done only when its verify command exits 0. Owner gates are a step state that only a named person can clear.

## Consequences
- Any session resumes with `flow.py status`; the session hook names open and blocked runs.
- The event log is an audit trail and the source of per-agent stats.
- Cost: one more tool the lead must call. Mitigated by keeping the CLI small and the bundled workflows short.
- Rejected: LangGraph or Temporal as dependencies (too heavy for a plugin, and not available in every harness).
