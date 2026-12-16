# The Overseer

**You spent hours doomscrolling Twitter and GitHub. You collected plugins. You hoarded skills. You copied that one agent pack everyone was posting.**

Then you started a project, and now you honestly have no idea what is installed, which skills actually fire, why there are three frontend agents, or whether that loop you set up at 2 a.m. is still running.

**Call in the Overseer to review, assess and bless you. Then let it take over.**

The Overseer is a massive fusion of some of the best Claude Code repos out there, packaged and redesigned for the average Claude user. It is built for vibe coders, founders and non-technical builders who want to ship like a senior team without first learning how a senior team works.

```
/overseer
```

One command. The Overseer takes over.

---

## Overseer Mode

You might have an idea and an empty folder. You might have a repo you downloaded from GitHub. You might have a half-built app held together by vibes. Run `/overseer` and it:

1. **Reads everything.** Your files, your setup, your installed agents and skills, your code. A real scanner, not guesses.
2. **Asks you a few plain questions.** What you are building, who it is for, what "it works" means to you, and how hands-on you want to be.
3. **Sends out its scouts.** Several agents at once audit your setup, map the code, and research what your project depends on (that payment API, that framework version, that rule in your industry) from primary sources.
4. **Writes the plan.** A plain-language project brief, phases that each end in something you can see, architecture decisions, diagrams, a task log, and a list of the few things only you can do. You approve it once.
5. **Builds your team.** Custom agents for *your* project, made from 25 specialist templates and filled with your stack, your folders and your rules. Plus a judge that checks the work and a researcher that looks things up.
6. **Builds the thing.** Card by card: a spec with a real pass/fail check, the right agent builds it, a fresh agent cleans it up, the judge decides. Every finished card is logged and saved as an undo point.
7. **Shows you.** At the end of each phase you get something to click, plus a founder briefing: where we are, what is done, what is next, what it needs from you.

Close your laptop, come back tomorrow, and it picks up where it left off.

### You choose how hands-on

| Setting | What happens |
|---|---|
| **Autopilot** | It runs the phase and reports at the gate |
| **Guided** | It stops after every piece of work |
| **Teach me** | Guided, plus a plain explanation of what just happened and why it matters |

### It always asks you first

Spending money or creating accounts. Your secrets (you paste keys yourself, never into chat). Deploying, publishing or pushing. Deleting anything of yours. Changing a decision you locked. Anything touching real users or real payments.

### What you end up with

```
team/
  PROJECT-BRIEF.md     the one-pager: what, for whom, version one, stack, costs
  OVERSEER.md          where the Overseer is, so any session can resume
  BUILD-PLAN.md        decisions, open questions, who owns which folders
  PHASES.md            phases and cards, each with a gate you approve
  TASK_LOG.md          what is actually done, one entry per agent run
  LOOP.md              how the team builds and checks work
  OWNER-INPUTS.md      the accounts and keys only you can create, step by step
  architecture/        decisions and Mermaid diagrams
  ERD.mermaid          your database, drawn from the real schema
  directives/          one spec per card, with a pass/fail check
  knowledge/           researched facts, with sources
.claude/agents/        your custom agent team
AGENTS.md, CLAUDE.md   lean instructions every agent reads
```

---

## Just want the tools?

Already know what you are doing? Every piece works on its own.

| Command | What happens |
|---|---|
| `/overseer status` | Founder briefing |
| `/overseer pause` | Stop steering new sessions; `/overseer` resumes |
| `/overseer bless` | Audit and grade your setup, no takeover |
| `/overseer scan` | Fast inventory and flags |
| `/overseer boost` | Apply the fixes you approved from a bless |
| `/overseer forge database-architect fullstack-engineer` | Custom agents for this project |
| `/overseer loops` | Find and fix every agent loop |
| `/overseer gaps` | Find and research what the project is missing |
| `/overseer plan` | Just the planning pack |
| `/seer-loop "fix all type errors" --max 10` | A capped loop that keeps going until a real check passes |

### Get blessed

`/overseer bless` grades your setup with evidence and gives you a tier:

| Tier | Meaning |
|---|---|
| **Blessed** | Nothing to add. Ship it. |
| **Anointed** | Strong. A few boosts away. |
| **Promising** | Good bones, scattered setup. |
| **Wandering** | You collected a lot and wired little of it. |
| **Lost in the Scroll** | No judgment, just a plan. |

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

No plugin system? Clone the repo and run `./install.sh --user` (skills and agents into `~/.claude`) or `./install.sh --project path/to/project` (the starter kit). Add `--dry-run` first if you like. Overseer Mode's resume hook and the seer loop need the plugin install.

---

## What's inside

### The Overseer
`overseer` skill with Overseer Mode and a session hook that resumes it, the auditor agent, `scripts/overseer_scan.py` (Python standard library, read-only), scorecard, boost playbook, loop doctor, catalog and **25 agent templates**:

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
`seer-loop` plus a Stop hook: capped (max 50), session-scoped, exits only on an exact promise you can't fake past a real check, and fails open if anything breaks.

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
