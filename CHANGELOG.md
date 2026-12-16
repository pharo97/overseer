# Changelog

## 1.1.0

- **Overseer Mode**: `/overseer` now takes over a project end to end: arrive, understand (plain-English interview), recon (parallel audit, code-mapping and research agents), plan (one approval), set up the team, build card by card with an independent judge, phase gates with founder briefings.
- Situation playbooks for an idea, a downloaded repo, a half-built app, or an already structured project.
- Autonomy settings: Autopilot, Guided, Teach me. Hard stops for money, accounts, secrets, deploys, deletions and locked decisions.
- `team/OVERSEER.md` state file and a SessionStart hook that resumes the mode in new sessions; `/overseer status` and `/overseer pause`.
- `team/PROJECT-BRIEF.md` template.
- `bless` keeps the audit-only flow. `bounded-loop` is now `seer-loop`.

## 1.0.0

First release.

- `/overseer`: scan, bless, boost, forge, loops, gaps and plan modes, with a deterministic project scanner, scorecard, boost playbook, loop doctor and catalog.
- 25 specialist agent templates forged per project; 5 always-on agents (overseer, judge, researcher, thermo security and quality reviewers).
- Build-before-building workflow: blueprint pack, directives with acceptance scripts, task log, build loop, SQL to Mermaid ERD.
- Research protocol for knowledge gaps, with cited `team/knowledge/` files.
- Review and quality: thermos, interrogate, code-review, deslop, unslop, verify-this, show-me-your-work, principles index.
- Lean code: lean, repo-audit, shortcut-ledger. UI: ui-floor.
- Seer loop: a capped loop with a session-scoped, capped Stop hook that fails open.
- Starter kit: thin `CLAUDE.md`, `AGENTS.md` skeleton, path-scoped rules.
