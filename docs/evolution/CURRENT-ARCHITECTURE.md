# Current architecture (v1.2.0)

An audit of what Overseer is today, traced through the files rather than the README.

## System map

```mermaid
flowchart TB
    subgraph Entry["Entry points"]
        CMD["/overseer (skill)"]
        LOOP["/seer-loop (skill)"]
        DIRECT["Direct skill use<br/>deslop, thermos, verify-this ..."]
    end
    subgraph Core["Overseer core"]
        OS["skills/overseer/SKILL.md<br/>Overseer Mode, 7 stages + power modes"]
        REF["references/<br/>audit checklist, scorecard, boost playbook,<br/>loop doctor, forge, catalog, mode playbook, state"]
        SCAN["scripts/overseer_scan.py<br/>deterministic inventory + security flags"]
        TPL["templates/agents/ x25"]
    end
    subgraph Method["Method skills (instruction-only)"]
        PLAN["blueprint, directive, task-log,<br/>build-loop, research, scout, grow"]
        QUAL["thermos, interrogate, code-review,<br/>verify-this, show-me-your-work"]
        CLEAN["deslop, unslop, lean, repo-audit,<br/>shortcut-ledger, encode-lesson, principles"]
        CRAFT["ui-floor, testing, debugging, spec-writing,<br/>release-checklist, game-dev-loop, architect"]
    end
    subgraph Agents["Plugin agents"]
        AG["overseer, judge, researcher, scout,<br/>thermo-security, thermo-quality"]
    end
    subgraph Hooks
        SS["SessionStart: overseer-session-start.sh"]
        ST["Stop: seer-loop-stop.sh"]
    end
    subgraph State["Project state written by Overseer"]
        TEAM["team/ (brief, plan, phases, task log,<br/>OVERSEER.md, knowledge, directives, reports)"]
        DOT[".overseer/ (scan.json, report.md) gitignored"]
        HOME["~/.claude/overseer/ playbook (prose only)"]
    end
    CMD --> OS --> REF
    OS --> SCAN --> DOT
    OS --> PLAN & QUAL & CLEAN & CRAFT
    OS --> AG
    TPL -- forge --> PROJ[".claude/agents in the project"]
    OS --> TEAM
    SS -. reads .-> TEAM
    LOOP --> ST
```

## Inventory

| Layer | Count | Executable code | Tested |
|---|---|---|---|
| Skills | 28 | 5 scripts (scan, sql2mermaid, log-task, log.sh, validator) | ad hoc during development, no committed suite |
| Plugin agents | 6 | none | validator checks frontmatter |
| Agent templates | 25 | generated once from data | validator checks sections |
| Hooks | 2 | bash | 8 loop cases and 4 session cases, run by hand |
| Installers | install.sh (user, project, codex, codex-project) | bash | run by hand |
| CI | none | | |

## Execution flow today

1. `/overseer` loads a 132-line skill. Stage 1 runs `overseer_scan.py` and writes `.overseer/scan.json` (gitignored, regenerated every time).
2. Stages 2 to 4 are instruction-driven: interview, parallel recon agents, plan documents in `team/`.
3. Stage 5 forges agents by copying templates and filling `{{placeholders}}` by hand.
4. Stage 6 runs cards through build, deslop and judge as prose rules in `build-loop`. Progress lives in `team/TASK_LOG.md` (append-only markdown) and `team/OVERSEER.md` (stage, phase, card).
5. Stage 7 gates run QA and the `grow` retro. Lessons go to project rules; general ones to a prose playbook.
6. The SessionStart hook re-injects the Overseer state when `mode: active`.

## Assessment

### Works reliably (traced and exercised)
- **Scanner**: inventories instruction files, agents, skills, hooks, plugins, MCP, loops, memory files, code signals, hygiene; flags invalid frontmatter, bloat, risky permissions, hidden Unicode, injected instructions and dangerous scripts.
- **Seer loop hook**: capped, session-claimed, exact-promise exit, fails open.
- **Session hook**: silent unless active; paused works.
- **sql2mermaid**, **log-task.sh**, **install.sh**, **validate_bundle.py**.
- **Safety posture in prose**: read-only until approval, hard stops, untrusted content rules, owner installs.

### Partially implemented
- **Project understanding**: the scan is an AI-environment inventory plus coarse code signals. No reusable model of routes, schema, commands, entry points or ownership; every session rediscovers them.
- **Build loop**: well specified, but its state (retries, attempts, gates, which step is next) lives in the model's head and in prose logs. Session recovery depends on the model re-deriving position from `TASK_LOG.md`.
- **Learning**: `grow` describes retros, playbook promotion and privacy stripping, but nothing enforces the privacy rule or tracks confidence. A leak into `~/.claude/overseer/` is one careless sentence away.
- **Codex support**: install paths are correct; behavior differences are described in prose only.
- **Agent upgrades**: `boost` and `grow` edit agents, but nothing shows the edit made the agent better.

### Missing
- **Agent evaluation**: no eval cases, no baseline, no history, no regression detection. "The upgrade helped" is unfalsifiable today.
- **Persistent workflow definitions** with dependencies, conditions, retries, gates and recovery.
- **Committed test suite and CI** for the plugin's own scripts and hooks.
- **Structural enforcement of hard stops** during autopilot (they are prose; a confused model can still push or deploy).
- **Use of native Claude Code agent features**: `memory`, `isolation: worktree`, `maxTurns`, `skills` preload, `disallowedTools` are unused by forged agents.
- **Effectiveness metrics**: first-pass rate, retries and blocks per agent are not computed anywhere.

### Duplication (mostly intentional layering)
- Review depth ladder: `code-review` (one pass) < `code-reviewer` template < `thermos` (two adversarial reviewers) < `interrogate` (three reviewers). Keep, but route explicitly.
- `bless` and `repo-audit` overlap on code findings; `bless` covers the AI environment, `repo-audit` covers code only. Keep, cross-reference.
- `show-me-your-work` decision TSV and `TASK_LOG.md` both log; one is per decision, one per run. Keep.

### Simplify or remove
- Nothing is dead. The main simplification opportunity is moving loop and workflow state out of prose into one small state tool, which lets the prose shrink.

## Design decisions worth preserving
- Instruction-first skills with small stdlib-only scripts (no runtime dependencies, works on macOS and Linux, portable to Codex).
- Builder never judges itself; machine-decidable acceptance; owner approves plans, gates, merges.
- Templates cost zero context until forged.
- Upstream plugins are recommended, not copied.
