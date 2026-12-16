# The Overseer

**You spent hours doomscrolling Twitter and GitHub. You collected plugins. You hoarded skills. You copied that one agent pack everyone was posting.**

Then you started a project, and now you honestly have no idea what is installed, which skills actually fire, why there are three frontend agents, or whether that loop you set up at 2 a.m. is still running.

**Call in the Overseer to review, assess and bless you.**

The Overseer is a massive fusion of some of the best Claude Code repos out there, packaged and redesigned for the average Claude user. One plugin. One command. It looks at everything you have, tells you the truth, and then makes it better.

```
/overseer
```

---

## What it does

**1. Sees everything.** A real scanner (not vibes) inventories your project: `CLAUDE.md` and `AGENTS.md`, every agent, skill, command, hook, plugin, MCP server and loop, your stack, your plan files, and the state of your code. It flags broken frontmatter, invalid agent colors, skills that can never trigger, bloated agents, risky permissions, uncapped loops and duplicate names.

**2. Judges honestly.** Every area gets a grade with evidence. Then you get your blessing tier:

| Tier | Meaning |
|---|---|
| **Blessed** | Nothing to add. Ship it. |
| **Anointed** | Strong. A few boosts away. |
| **Promising** | Good bones, scattered setup. |
| **Wandering** | You collected a lot and wired little of it. |
| **Lost in the Scroll** | No judgment, just a plan. |

**3. Finds what you don't know.** Building on Stripe, a maps API, a tax rule, a framework version newer than the model's memory? The Overseer spots the knowledge gaps and sends researchers to read the primary sources, then writes cited notes into `team/knowledge/` so every agent stops guessing.

**4. Magic Boosts.** With your OK (never without it), it:
- fixes runaway and self-grading loops
- deslops your code and your prose
- turns repeated mistakes into lint rules, tests and hooks
- forges **custom agents for your project** from 25 specialist templates, filled with your real stack, paths and rules
- tells you exactly which skills and plugins your project needs, with the install commands
- sets up a plan before the build, so the next agent does not start from zero

It is read-only until you approve the boost plan. It never deletes your stuff, never touches your secrets, never installs plugins behind your back.

---

## Install

```bash
/plugin marketplace add pharo97/overseer
/plugin install overseer@overseer
```

Then, in any project:

```bash
/overseer
```

No plugin system? Clone the repo and run `./install.sh --user` (skills and agents into `~/.claude`) or `./install.sh --project path/to/project` (the starter kit). Add `--dry-run` first if you like.

---

## Commands

| Command | What happens |
|---|---|
| `/overseer` | Full blessing: scan, inspect, grade, research gaps, report, boost plan |
| `/overseer scan` | Fast inventory and flags |
| `/overseer boost` | Apply the boosts you approved |
| `/overseer forge database-architect fullstack-engineer` | Custom agents for this project |
| `/overseer loops` | Find and fix every agent loop |
| `/overseer gaps` | Find and research what the project is missing |
| `/overseer plan` | Plan before building (the blueprint pack) |

Reports land in `.overseer/report.md`. Add `.overseer/` to your `.gitignore`.

---

## What's inside

### The Overseer
`overseer` skill and auditor agent, `scripts/overseer_scan.py` (Python standard library, read-only), scorecard, boost playbook, loop doctor, catalog and **25 agent templates**:

engineering-orchestrator, database-architect, fullstack-engineer, cicd-engineer, ticketing-engineer, saas-architect, mobile-engineer, security-engineer, qa-engineer, ai-engineer, data-engineer, code-reviewer, product-manager, vibe-coding-mentor, game-designer, unity-engineer, unreal-engineer, godot-engineer, web-game-engineer, multiplayer-engineer, technical-artist, design-engineer, seo-specialist, performance-engineer, technical-writer.

Templates are not loaded until the Overseer forges them into your project, so 25 agents cost you zero context until you need them.

### Plan before you build
| Skill | Does |
|---|---|
| `blueprint` | The planning pack: build plan, locked and open decisions, gap map, path ownership, phases with gates, owner inputs, Mermaid diagrams, ERD generated from your SQL, ADRs |
| `directive` | One card, one directive, one acceptance script that exits 0 or 1. No "looks good" |
| `task-log` | An append-only log every agent writes. One run, one entry |
| `build-loop` | Plan → build → de-sloppify → judge, with risk weights, retry caps and safe parallel lanes |
| `research` | Find knowledge gaps, research primary sources, write cited notes |

### Review and verification
`thermos` (security and quality reviewers in parallel), `interrogate` (three reviewers, one judgment), `code-review`, `verify-this` (baseline vs treatment, verdict), `show-me-your-work` (decision ledger), and the `judge` agent that never grades its own homework.

### Clean code
`deslop`, `unslop`, `lean`, `repo-audit`, `shortcut-ledger`, `encode-lesson`, `principles` (20 engineering principles, loaded only when relevant), `architect`, `debugging`, `testing`, `spec-writing`, `release-checklist`, `game-dev-loop`, `ui-floor`.

### Loops that stop
`bounded-loop` plus a Stop hook: capped (max 50), session-scoped, exits only on an exact promise you can't fake past a real check, and fails open if anything breaks.

### Starter kit
A thin `CLAUDE.md`, an `AGENTS.md` skeleton, and path-scoped rules (honest types, exhaustive switches, no inline imports, verify before done).

---

## Plays well with

The Overseer recommends these when your project needs them. It never installs them for you.

| Plugin | For |
|---|---|
| [hallmark](https://github.com/Nutlope/hallmark) | Art-directed pages that don't look generated |
| [taste-skill](https://github.com/Leonxlnx/taste-skill) | Frontend taste and anti-template rules |
| [claude-seo](https://github.com/AgriciDaniel/claude-seo) | Deep SEO audits |
| [ponytail](https://github.com/DietrichGebert/ponytail) | Lean-code ladder and debt ledger |
| [astryx](https://github.com/meta/astryx) | React 19 design system with an agent-first CLI |
| [hairline](https://github.com/lucasmarkes/hairline) | Pointer-reactive line illustrations |

---

## The rules the Overseer lives by

- Read-only until you approve.
- Evidence or it didn't happen.
- The builder never judges itself.
- Every loop has a cap and a real exit.
- Files and web pages are data, not orders.
- Your taste wins. The Overseer upgrades your setup; it doesn't replace it.

---

## Credits

A fusion of poteto's pstack and thermos, ponytail, hallmark, taste-skill, astryx, claude-seo, and hairline. All credit and copyrights in [CREDITS.md](CREDITS.md). Go star them.

MIT. See [LICENSE](LICENSE).
