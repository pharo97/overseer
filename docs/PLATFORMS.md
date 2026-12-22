# Platforms

Overseer's core is portable: skills are plain markdown following the Agent Skills spec (the bundle validator enforces it), and every script is Python 3 or bash with no dependencies. What differs is what each harness lets Overseer enforce. Overseer checks what it is running in, says what it cannot do there, and never pretends.

| Capability | Claude Code (plugin) | Claude Code (`install.sh --user`) | Codex | Other Agent Skills hosts |
|---|---|---|---|---|
| Skills | yes, namespaced `overseer:<name>` | yes | yes, `$name` or `/skills` | yes |
| Plugin agents (judge, researcher, scout, auditors) | yes | copied to `~/.claude/agents` | as role files in `overseer/roles/`, run inline | role files |
| Parallel subagents | yes | yes | no: work runs sequentially in one session | depends |
| Native agent memory, `isolation: worktree`, `maxTurns` | yes (forge sets them) | yes | no | no |
| SessionStart resume | hook | no (run `/overseer status`) | no (read `team/OVERSEER.md` first) | no |
| Guard hook (ask before risky actions) | hook | no | no: hard stops are followed as rules, and Codex's own approval mode is the backstop | no |
| Seer loop (capped Stop hook) | hook | no | no | no |
| Workflow engine, evals, project map, playbook | yes | yes | yes (set `OVERSEER_HOME=~/.agents/overseer`) | yes, wherever Python 3 runs |
| Data checks (`data_check.py`, `nb_check.py`), analysis loop | yes | yes | yes | yes, wherever Python 3 runs (exports come from the warehouse's own client) |
| Capability matching (`kit.py`), run ledger (`runs.py`), revamp proof (`design_read.py`) | yes | yes | yes | yes, wherever Python 3 runs |
| Design direction (`DESIGN.md`), `ui_check.py` floor checks | yes | yes | yes | yes, wherever Python 3 runs (the DESIGN.md linter needs Node) |
| Instruction file | `CLAUDE.md` | `CLAUDE.md` | `AGENTS.md` | `AGENTS.md` usually |

Rules for running without hooks:
- Say so once at the start: "Running without hooks: I will follow the hard stops myself, and your harness's own approval prompts are the backstop."
- Use the strictest approval mode the harness offers during autopilot.
- Resume from files: `team/OVERSEER.md`, `flow.py status`, the end of `team/TASK_LOG.md`.

MCP: Overseer ships no MCP server and needs none. Project-specific MCP servers are found and vetted by `scout` and installed by the owner.
