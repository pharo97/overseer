# 0004. Cross-project memory is guarded and earns trust

Status: accepted (v1.3.0)

## Context
`grow` promoted lessons to a personal playbook in prose. Nothing stopped a project name, a path or a key from leaking into a file that every future project reads, and every lesson counted the same.

## Decision
`playbook.py` stores lessons as records with tags, status, confidence and salted project hashes. A leak guard refuses emails, paths, URLs, keys and any term that names the project or its people. A lesson is proven only when a second, different project confirms it. Recalled lessons are rendered as context, never instructions.

## Consequences
- Lessons from one project cannot dominate; contradicted lessons retire.
- Some useful but specific lessons are refused until rewritten in general terms. That is the intended trade.
- Deferred: always-on observation hooks that learn from every tool call (cost and privacy surface too large for the benefit today).
