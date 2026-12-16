# Changelog

## 1.3.0

Smarter, not bigger: every addition is a small standard-library tool with tests, wired into the skills that already existed. Nothing was removed or renamed.

- **Agent evaluation** (`agent-eval`, `evalkit.py`): cases with fixed checks, results tied to hashes of the agent and the case, pass@k and pass^k, and IMPROVED / REGRESSED / UNCHANGED / INCONCLUSIVE verdicts. Agents cannot grade themselves. Boost, forge, grow and the phase gate use the baseline, change, candidate protocol.
- **Workflow engine** (`workflow`, `flow.py`): persistent workflows with dependencies, conditions, retries, loop-backs, owner gates and verify-gated steps; run state in `team/runs/` survives sessions; Mermaid graphs; per-agent first-pass stats. Ships `card`, `phase-gate`, `agent-upgrade` and `recon`.
- **Project map** (`project_map.py`): commands, routes, data models, env var names, CI, deploy targets and ownership in `team/PROJECT-MAP.md`, rebuilt only when files change.
- **Guard hook** (PreToolUse): while Overseer Mode is active, risky commands and edits that would weaken checks become owner prompts, with an audit log. Asks only; fails open; `OVERSEER_GUARD=off`.
- **Guarded playbook** (`playbook.py`): leak guard, salted project ids, confidence scores, promotion only after a second project, lessons rendered as context.
- Forge uses native agent fields (`memory`, `isolation: worktree`, `maxTurns`, `skills`) and has rules for merging and retiring agents instead of adding more.
- The session hook names the project map and open or blocked workflow runs.
- 59 tests and CI on Linux and macOS. The bundle validator checks the Agent Skills spec, hidden Unicode and personal paths.
- Fixed: `sql2mermaid.py --help` crashed; missing paths now give a clear error.
- Docs: `docs/evolution/` (architecture audit, repository research, gap analysis, roadmap), `docs/PLATFORMS.md`, ADRs in `docs/adr/`.

## 1.2.0

- **Learn and grow.** `scout` skill and agent: find skills, plugins, MCP servers, repos and techniques for a project need and safety-vet each one (scripts, hooks, hidden instructions, license, maintenance) before recommending it; results in `team/knowledge/toolbox.md`. `grow` skill: phase retros, lessons fixed where they live, and an opt-in personal playbook and agent templates in `~/.claude/overseer/` that future projects start from.
- Overseer Mode reads the playbook on arrival, scouts during recon, and runs a retro at every gate.
- Scanner flags hidden Unicode, injected instructions, and skill scripts that pipe downloads into a shell, read credentials, or call raw IPs.
- Codex support: `./install.sh --codex` and `--codex-project`, with role files for agent-less runs.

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
