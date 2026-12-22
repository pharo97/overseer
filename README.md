# The Overseer

<p align="center"><img src="assets/overseer.webp" alt="The Overseer: a hooded figure holding a glowing orb inside golden orbits" width="100%"></p>

**You spent hours doomscrolling Twitter and GitHub. You collected plugins. You hoarded skills. You copied that one agent pack everyone was posting.**

Then you started a project, and now you honestly have no idea what is installed, which skills actually fire, why there are three frontend agents, or whether that loop you set up at 2 a.m. is still running.

**Call in the Overseer to review, assess and bless you. Then let it take over.**

The Overseer is a massive fusion of some of the best Claude Code repos out there, packaged and redesigned for the average Claude user. It is built for vibe coders, founders and non-technical builders who want to ship like a senior team without first learning how a senior team works, and for data people (analysts, analytics engineers, pipeline builders) who want numbers and tables they can stand behind.

```
/overseer
```

One command. The Overseer takes over.

**New in 1.6:** the Overseer picks the right agents, skills, flows, loops and plugins for *your* project, gets smarter every time you run it, and has a new mode, `/overseer revamp`, for the site you already have. See the [changelog](CHANGELOG.md).

---

## Overseer Mode

You might have an idea and an empty folder. You might have a repo you downloaded from GitHub. You might have a half-built app held together by vibes. You might have a dbt project, a folder of notebooks and a dashboard nobody quite trusts. Run `/overseer` and it:

1. **Reads everything.** Your files, your setup, your installed agents and skills, your code. A real scanner, not guesses.
2. **Asks you a few plain questions.** What you are building, who it is for, what "it works" means to you, and how hands-on you want to be. For data work: where the data lives, whether there is a safe dev target, who uses the numbers, and whether any of it is personal.
3. **Sends out its scouts.** Several agents at once audit your setup, map the code (or trace your data lineage, without touching the warehouse), and research what your project depends on (that payment API, that framework version, that rule in your industry) from primary sources.
4. **Writes the plan.** A plain-language project brief, phases that each end in something you can see, architecture decisions, diagrams, a task log, and a list of the few things only you can do. If it has screens, a design direction too: you pick from two or three, and it becomes the `DESIGN.md` every agent builds from. You approve it once.
5. **Builds your team.** Custom agents for *your* project, made from 26 specialist templates and filled with your stack, your folders and your rules. Plus a judge that checks the work and a researcher that looks things up.
6. **Builds the thing.** Card by card: a spec with a real pass/fail check, the right agent builds it, a fresh agent cleans it up, the judge decides. For data, the check is a test on the table, a diff that proves a refactor changed nothing, or a script that recomputes the headline number. Every finished card is logged and saved as an undo point.
7. **Shows you.** At the end of each phase you get something to click (or an answer you can act on, or a table you can trust), plus a founder briefing: where we are, what is done, what is next, what it needs from you.

Close your laptop, come back tomorrow, and it picks up where it left off.

### It brings the right kit

A design project and a data pipeline should not get the same help. The Overseer reads your project, matches it against its own directory, and shows you a short list with a reason beside every item: the agents to build, the skills to use, the checks to copy in, and the plugins worth installing (you install them, never it).

It also tells you when work deserves more than a prompt:

- An **agentic flow** when several roles have to work in order, with a check or your approval in between.
- A **loop** when the same small fix repeats and a command can say "done". Never "until it looks good".
- **Neither**, when just doing it is better. That is most of the time, and it will say so.

### Run it again. And again.

Every run is remembered in `team/evolution.jsonl`. The next `/overseer` opens with a comparison: what got better, what slipped, whether the things you agreed to last time actually helped, and what you agreed to and never did. Then it picks **one** thing to improve. What did not help gets dropped. What you turned down stays turned down unless something new makes it worth asking again.

```mermaid
flowchart LR
    A["/overseer"] --> B["Scan and match<br/>the kit for this project"]
    B --> C["Compare with last run<br/>better, worse, not done"]
    C --> D["One focus<br/>you approve it"]
    D --> E["Do it, check it"]
    E --> F["Record the run<br/>numbers, decisions, reasons"]
    F -. "next time starts here" .-> A
```

### Revamp the site you already have

`/overseer revamp` is for people with a site that works but looks dated, generic or confusing. It records the design you really have, reviews the look and the flow separately, and then asks you one question:

| You choose | What changes | What stays |
|---|---|---|
| **Keep my direction and colours** | Layout, flow, hierarchy, motion | Your palette, fonts and personality |
| **Make something new** | The whole look, picked from two or three directions | Your content, pages and links |
| **Simply upgrade it** | Type, spacing, motion, phone layout, accessibility | Your look and your flow |

Then it builds page by page, shows you the most important page first, and proves it kept its word: a check fails if a new colour sneaks into a "keep", if the old brand lingers in a "new", or if a page or a focus style quietly disappears.

### It learns and grows

The Overseer gets better with every project, the way a senior team does.

- **Scouts for better tools.** When your project needs something (payments, maps, testing, design polish), it searches for skills, plugins, MCP servers and repos that already solve it. Then it **vets every one before recommending it**: it reads the code without running it, hunts for hidden instructions and credential theft, and checks the license and whether anyone still maintains it. You get a short, honest recommendation and the install command. You decide what gets installed.
- **Runs a retro at every phase gate.** It reads what went wrong in the task log and the judge's reports, and fixes the cause where it lives: a lint rule, a test, a sharper agent, a new teammate.
- **Remembers across projects (with your OK).** Lessons that would help any project with the same stack, plus agent templates that proved themselves, go into your personal playbook. The next project starts smarter. A leak guard refuses anything private (names, paths, emails, URLs, keys), and a lesson only counts as proven once a second project confirms it.

```mermaid
flowchart LR
    B["Build a phase"] --> R["Retro<br/>what went wrong and why"]
    R --> F["Fix it in this project<br/>rule, test, hook, agent upgrade"]
    R --> S["Scout a tool<br/>vetted before it is recommended"]
    R --> P["Your playbook<br/>lessons and agent templates"]
    P -. "next project starts here" .-> N["Next project"]
    F --> B
    S --> B
```

### You choose how hands-on

| Setting | What happens |
|---|---|
| **Autopilot** | It runs the phase and reports at the gate |
| **Guided** | It stops after every piece of work |
| **Teach me** | Guided, plus a plain explanation of what just happened and why it matters |

### It always asks you first

Spending money or creating accounts. Your secrets (you paste keys yourself, never into chat). Deploying, publishing or pushing. Deleting anything of yours. Changing a decision you locked. Anything touching real users or real payments.

In Claude Code this is enforced, not just promised: while Overseer Mode is on, a guard hook turns every push, deploy, recursive delete, destructive SQL, production dbt run or full refresh, cloud storage delete, `--no-verify`, secrets file, and edit to an existing lint, test or CI config into a permission prompt for you, and logs it. It can only ask, never approve. `OVERSEER_GUARD=off` turns it off.

### It proves it got better

"I improved your agent" means nothing without a measurement. Before the Overseer changes an agent, it writes eval cases from that agent's real failures, each with a fixed pass or fail check the agent can't touch. It runs them before and after the change, three times each, and keeps the change only if the numbers say **IMPROVED**. **REGRESSED** gets reverted. Too little data gets **INCONCLUSIVE**, never a guess.

### It never loses its place

Every card and phase gate runs as a saved workflow in `team/runs/`: which step, which attempt, what the judge said, who approved what. Close the laptop mid-card and the next session picks up exactly there. A step only counts as done when its check passes, so nobody (human or agent) can just say it's finished.

### It knows your project

On arrival it builds a project map (`team/PROJECT-MAP.md`): your real commands, routes, database tables, environment variable names (never values), CI and deploy targets, and who owns what. In data projects it also lists your dbt models by layer, sources and tests, Airflow DAGs, Dagster assets, Prefect flows and notebooks. Every agent it briefs starts from the map instead of rediscovering your codebase, and the map rebuilds itself only when files change.

### It works for data people too

Point it at a pipeline repo, a dbt project or a folder of notebooks and it knows what it is looking at. The project map lists your dbt models by layer (staging, intermediate, marts), your sources and tests, your Airflow DAGs and Dagster assets, and your notebooks. It never opens `profiles.yml` or any file with warehouse credentials.

- **Pipelines and models** get the checks data work actually needs: tests on every table's key, totals that reconcile between layers, freshness, and for a refactor a before and after diff that proves the data did not change. "dbt run succeeded" never counts as done.
- **Analyses** run as their own loop: pin the question and the decision it feeds, define the metric before looking, query from saved files, run sanity checks (double-counting joins, missing rows, the wrong denominator), then answer with a confidence level and caveats. A script recomputes the headline number, and a separate judge checks that the answer really follows from the numbers.
- **Notebooks** have to rerun top to bottom with no secrets, saved errors or one person's file paths before they count as evidence.
- **Production stays yours.** Agents work on a dev target. Production dbt runs, `--full-refresh`, BigQuery deletes, cloud storage deletes, Airflow triggers and in-place table rewrites all come to you as a permission prompt.
- **New teammates:** a `data-analyst` agent template alongside `data-engineer`, plus vetted recommendations for Anthropic's data plugin, dbt's official MCP server, SQLFluff and nbstripout.

### It knows what good looks like

Apps built by AI tend to look the same: purple gradients, three identical feature cards, an emoji for every icon. For anything with screens, the Overseer settles the look during planning, not card by card. It gives every screen a job (persuade, operate, read, or experience), sets how bold, how animated and how dense it should be, offers you two or three directions, and writes your pick to `DESIGN.md` in the open format other design tools also read. Then every UI card has to pass a floor check that fails the card on things like missing focus styles, no reduced-motion fallback, or hard-coded colours, and every UI phase gets a scored design audit at the gate.

The `ui-craft` skill covers the part people feel but cannot name: what should move and for how long, menus that open from the button you pressed, layouts that survive a very long name. When you correct the same thing twice, it becomes a rule in `DESIGN.md`.

Want to go deeper? The Overseer has vetted four design toolkits and recommends one when your project needs it: **ui-ux-pro-max** for choosing a direction, **emil** for motion and feel, **interfaces** or **Impeccable** for review and polish. It tells you exactly what each one installs (Impeccable adds hooks on every edit) before you decide.

### What you end up with

```
team/
  PROJECT-BRIEF.md     the one-pager: what, for whom, version one, stack, costs
  OVERSEER.md          where the Overseer is, so any session can resume
  BUILD-PLAN.md        decisions, open questions, who owns which folders
  PHASES.md            phases and cards, each with a gate you approve
  TASK_LOG.md          what is actually done, one entry per agent run
  EVOLUTION.md         every Overseer run: what changed, what helped, what is next
  revamp/              before and after records (revamps)
  LOOP.md              how the team builds and checks work
  OWNER-INPUTS.md      the accounts and keys only you can create, step by step
  architecture/        decisions and Mermaid diagrams
  ERD.mermaid          your database, drawn from the real schema
  directives/          one spec per card, with a pass/fail check
  knowledge/           researched facts, with sources
  tools/ui_check.py    the floor check UI cards must pass (UI projects)
  tools/data_check.py  result diffs and number checks (data projects)
  tools/nb_check.py    notebook hygiene check (data projects)
  analyses/            one file per question: definitions, checks, answer
.claude/agents/        your custom agent team
PRODUCT.md, DESIGN.md  who it is for and how it looks (UI projects)
AGENTS.md, CLAUDE.md   lean instructions every agent reads
```

---

## How it works

### Overseer Mode, start to finish

```mermaid
flowchart TD
    A["You type /overseer"] --> B{"Has it been here before?<br/>team/OVERSEER.md"}
    B -- "yes, work is open" --> R["Resume at the saved stage"]
    B -- "yes, nothing open" --> EV["Evolve pass<br/>compare, pick one focus"] --> G
    B -- "no" --> C["1. Arrive<br/>scan files, setup, code"]
    C --> D{"What are you starting from?"}
    D -- "an idea" --> E["2. Understand<br/>a few plain questions"]
    D -- "a downloaded repo" --> S["Safety read of scripts<br/>and dependencies"] --> E
    D -- "a half-built app" --> E
    D -- "already structured" --> R
    D -- "a site to revamp" --> RV["Record the design, review look and flow,<br/>ask: keep, new or upgrade"] --> G
    D -- "a pipeline, dbt project<br/>or notebooks" --> DT["Find the dev target,<br/>map lineage and tests"] --> E
    E --> F["3. Recon<br/>auditors, code mapper and<br/>researchers run in parallel"]
    F --> G["4. Plan<br/>brief, phases, decisions,<br/>diagrams, owner inputs"]
    G --> H{"You approve?"}
    H -- "change it" --> G
    H -- "yes" --> I["5. Set up the team<br/>safety commit, instructions,<br/>tailored agents, build loop"]
    I --> J["6. Build<br/>card by card"]
    R --> J
    J --> K["7. Phase gate<br/>QA, demo, founder briefing"]
    K --> RR["Record the run"] --> L{"Continue?"}
    L -- "next phase" --> J
    L -- "done" --> M["Version one shipped"]
```

### Every card goes through the same loop

```mermaid
flowchart LR
    D["Directive<br/>spec plus a pass or fail check"] --> B["Owner agent builds"]
    B --> C["Fresh agent cleans up<br/>deslop"]
    C --> J{"Judge runs the check<br/>never the builder"}
    J -- "PASS" --> L["Log it in TASK_LOG<br/>commit as an undo point"]
    J -- "FAIL, under 3 tries" --> B
    J -- "same failure twice" --> X["Debugging skill"] --> B
    J -- "3 fails" --> K["Blocked: Overseer<br/>explains it to you"]
    L --> N["Next card"]
```

### What it never does without you

```mermaid
flowchart LR
    O["Overseer"] --> Q{"Does this involve money, accounts,<br/>secrets, deploys, deleting your files,<br/>a locked decision, or real users?"}
    Q -- "yes" --> U["Stops and asks you"]
    Q -- "no" --> W["Keeps working<br/>at your chosen autonomy"]
```

### What is inside the plugin

```mermaid
flowchart TB
    subgraph PLUGIN["The Overseer plugin"]
        direction TB
        OV["overseer skill<br/>Overseer Mode and power commands"]
        SC["scanner<br/>overseer_scan.py"]
        subgraph AG["Always-on agents"]
            A1["overseer auditor"]
            A2["judge"]
            A3["researcher"]
            A4["thermo security reviewer"]
            A5["thermo quality reviewer"]
            A6["scout"]
        end
        subgraph SK["Skills"]
            P1["Plan: blueprint, directive,<br/>task-log, build-loop, research"]
            P2["Review: thermos, interrogate,<br/>code-review, verify-this"]
            P3["Clean: deslop, unslop, lean,<br/>repo-audit, encode-lesson, principles"]
            P4["Craft: design-direction, revamp, ui-craft, ui-floor, testing,<br/>debugging, spec-writing, release-checklist, game-dev-loop"]
            P5["Grow: scout, grow"]
            P7["Data: analysis-loop, data-checks"]
            P6["Prove and run: agent-eval, workflow"]
        end
        subgraph TL["Tools (Python, no dependencies)"]
            T1["project_map.py"]
            T2["flow.py workflows"]
            T3["evalkit.py evals"]
            T4["playbook.py memory"]
            T5["ui_check.py floor check"]
            T6["data_check.py, nb_check.py"]
            T7["kit.py matching, runs.py ledger"]
            T8["design_read.py revamp proof"]
        end
        TP["26 agent templates<br/>loaded only when forged"]
        subgraph HK["Hooks"]
            H1["SessionStart: resume Overseer Mode"]
            H2["Stop: seer loop"]
            H3["PreToolUse: guard asks you first"]
        end
    end
    subgraph PROJECT["Your project"]
        T["team/ plan pack<br/>brief, phases, logs, diagrams, knowledge"]
        CA[".claude/agents<br/>your tailored team"]
        IN["AGENTS.md, CLAUDE.md, rules"]
    end
    OV --> SC
    OV --> AG
    OV --> SK
    TP -- "forge" --> CA
    OV -- "writes" --> T
    OV -- "writes" --> IN
    H1 -. "reads" .-> T
    OV --> TL
    TL -- "writes" --> T
```

### Picking up where it left off

```mermaid
sequenceDiagram
    participant You
    participant Hook as SessionStart hook
    participant O as Overseer
    participant Team as Your agent team
    You->>Hook: open Claude Code tomorrow
    Hook->>O: Overseer Mode is active, phase P1, card P1-03
    You->>O: continue
    O->>O: read team/OVERSEER.md, open runs in team/runs, the end of TASK_LOG
    O->>Team: dispatch the next card
    Team-->>O: built, cleaned, judged PASS
    O->>You: founder briefing at the phase gate
```

---

## Just want the tools?

Already know what you are doing? Every piece works on its own.

| Command | What happens |
|---|---|
| `/overseer revamp` | Redesign or upgrade an existing site: keep the direction, make something new, or simply upgrade (`rvamp` works too) |
| `/overseer evolve` | Compare with the last run and improve one thing |
| `/overseer status` | Founder briefing |
| `/overseer pause` | Stop steering new sessions; `/overseer` resumes |
| `/overseer bless` | Audit and grade your setup, no takeover |
| `/overseer scan` | Fast inventory and flags |
| `/overseer boost` | Apply the fixes you approved from a bless |
| `/overseer forge database-architect fullstack-engineer` | Custom agents for this project |
| `/overseer loops` | Find and fix every agent loop |
| `/overseer gaps` | Find and research what the project is missing |
| `/overseer plan` | Just the planning pack |
| `/overseer scout payments` | Find and safety-vet tools for a need, or `scout vet <repo-url>` before you trust one |
| `/overseer grow` | Retro, fixes, and your cross-project playbook |
| `/seer-loop "fix all type errors" --max 10` | A capped loop that keeps going until a real check passes |
| `/analysis-loop "did the new checkout raise conversion?"` | One careful analysis: definitions first, sanity checks, an answer with confidence, a script that reproduces it |
| `/data-checks pipeline` | The pass/fail checks for a model or pipeline card (tests, reconciliation, idempotency, refactor diff) |
| `/design-direction` | Pick a visual direction for anything with screens and write `DESIGN.md` |
| `/ui-craft review` | Polish review: motion, type, layout, copy. Also `variants`, `stress` and `learn` |
| `python3 data_check.py diff before.csv after.csv --key id` | Prove a refactor did not change the data (exit 0 or 1) |
| `python3 nb_check.py notebooks/` | Notebooks rerun cleanly, no secrets, no saved errors |
| `python3 ui_check.py scan src/` | The UI floor: focus, reduced motion, tokens, no `transition: all` |
| `python3 ui_check.py removed --base main` | Accessibility a change quietly deleted |
| `python3 design_read.py read src/` | Your real palette, fonts, sizes and near-duplicates |

With the plugin installed, skills may appear as `/overseer:<name>` (for example `/overseer:analysis-loop`). The Python checkers need only Python 3: they live in the plugin under `skills/data-checks/scripts/`, `skills/ui-floor/scripts/` and `skills/revamp/scripts/`, and Overseer Mode copies them into your project's `team/tools/` so your checks and CI can run them.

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

Inside Claude Code:

```bash
/plugin marketplace add pharo97/overseer
/plugin install overseer@overseer
```

Or from your terminal:

```bash
claude plugin marketplace add pharo97/overseer
claude plugin install overseer@overseer
```

Then, in any project:

```bash
/overseer
```

### Codex

The skills follow the open agent skills standard, so they run in OpenAI Codex too. Clone the repo, then:

```bash
./install.sh --codex
```

That installs them for you in `~/.agents/skills`. Use `./install.sh --codex-project path/to/repo` to install into one repo instead. Start with `$overseer` in Codex. Codex has no subagents or hooks, so the Overseer plays each role itself one at a time and resumes from `team/OVERSEER.md` when you call it. Workflows, evals, the project map and the playbook all work there; the guard, the resume hook and the seer loop are Claude Code only. Full matrix: [docs/PLATFORMS.md](docs/PLATFORMS.md).

### Manual install

No plugin system? Clone the repo and run `./install.sh --user` (skills and agents into `~/.claude`) or `./install.sh --project path/to/project` (the starter kit). Add `--dry-run` first if you like. Overseer Mode's resume hook and the seer loop need the plugin install.

---

## What's inside

### The Overseer
`overseer` skill with Overseer Mode, a session hook that resumes it and a guard hook that keeps risky actions in your hands, the auditor and scout agents, the `scout` and `grow` skills (with a leak-guarded playbook), `scripts/overseer_scan.py` and `scripts/project_map.py` (Python standard library, read-only), scorecard, boost playbook, loop doctor, catalog and **26 agent templates**:

engineering-orchestrator, database-architect, fullstack-engineer, cicd-engineer, ticketing-engineer, saas-architect, mobile-engineer, security-engineer, qa-engineer, ai-engineer, data-engineer, data-analyst, code-reviewer, product-manager, vibe-coding-mentor, game-designer, unity-engineer, unreal-engineer, godot-engineer, web-game-engineer, multiplayer-engineer, technical-artist, design-engineer, seo-specialist, performance-engineer, technical-writer.

Templates are not loaded until the Overseer forges them into your project, so 26 agents cost you zero context until you need them.

### Plan before you build
| Skill | Does |
|---|---|
| `blueprint` | The planning pack: build plan, locked and open decisions, gap map, path ownership, phases with gates, owner inputs, Mermaid diagrams, ERD generated from your SQL, ADRs |
| `directive` | One card, one directive, one acceptance script that exits 0 or 1. No "looks good" |
| `task-log` | An append-only log every agent writes. One run, one entry |
| `build-loop` | Plan → build → de-sloppify → judge, with risk weights, retry caps and safe parallel lanes |
| `research` | Find knowledge gaps, research primary sources, write cited notes |
| `analysis-loop` | For data questions: the question and the decision it feeds, definitions before results, sanity checks, an answer with confidence and caveats, and a script that recomputes the headline number |
| `data-checks` | Pass/fail checks for analyses, pipelines, dbt models and notebooks, with `data_check.py` (diff, profile, assert on CSV results) and `nb_check.py` |
| `design-direction` | For anything with screens: a mode per screen, three dials, two or three directions to pick from, written to `PRODUCT.md` and `DESIGN.md` in the open DESIGN.md format |
| `revamp` | For an existing site: record it, review look and flow, choose keep, new or upgrade, build page by page, prove the choice was honoured |
| `workflow` | Saved, resumable multi-agent workflows: dependencies, conditions, retries, loop-backs, owner gates, verify-gated steps, per-agent stats |
| `agent-eval` | Eval cases with fixed checks, pass@k and pass^k, before and after verdicts for every agent change |

### Review and verification
`thermos` (security and quality reviewers in parallel), `interrogate` (three reviewers, one judgment), `code-review`, `verify-this` (baseline vs treatment, verdict), `show-me-your-work` (decision ledger), and the `judge` agent that never grades its own homework.

### Clean code
`deslop`, `unslop`, `lean`, `repo-audit`, `shortcut-ledger`, `encode-lesson`, `principles` (20 engineering principles, loaded only when relevant), `architect`, `debugging`, `testing`, `spec-writing`, `release-checklist`, `game-dev-loop`, `ui-craft` (exact values, variants, worst-case data, taste rules), `ui-floor` (with `ui_check.py`, a read-only floor checker that fails a card, and a scored UI audit).

### Data work
`analysis-loop` and the `analysis` workflow, `data-checks` with `data_check.py` and `nb_check.py`, the `data-analyst` and `data-engineer` templates, a data situation in Overseer Mode, and guard prompts for production dbt runs, full refreshes, warehouse and cloud storage deletes, Airflow triggers and in-place table rewrites. Warehouse credentials are never read; agents work on dev targets.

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
| [emil](https://github.com/emilkowalski/skills) | Motion, gestures and the feel of an interface. [Vetting record](docs/vetting/design-engineering-skills.md) |
| [interfaces](https://github.com/jakubkrehel/skills) | One ranked interface review across seven disciplines. [Vetting record](docs/vetting/design-engineering-skills.md) |
| [Impeccable](https://github.com/pbakaus/impeccable) | Design critique, audit and polish commands with a compiled anti-pattern detector (build and review). [Vetting record](docs/vetting/impeccable.md) |
| [Anthropic data plugin](https://github.com/anthropics/knowledge-work-plugins) | Hands-on analysis skills and warehouse connectors (Snowflake, BigQuery, Databricks, Hex, Amplitude). [Vetting record](docs/vetting/data-tools.md) |
| [dbt-mcp](https://github.com/dbt-labs/dbt-mcp) | dbt's official MCP server: lineage, metrics and dbt commands. [Vetting record](docs/vetting/data-tools.md) |
| [SQLFluff](https://github.com/sqlfluff/sqlfluff) and [nbstripout](https://github.com/kynan/nbstripout) | SQL linting, and notebook outputs kept out of git. [Vetting record](docs/vetting/data-tools.md) |
| [ui-ux-pro-max](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill) | Searchable styles, palettes, font pairings and stack rules for picking a direction (planning). [Vetting record](docs/vetting/ui-ux-pro-max.md) |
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

## Shoutouts

The Overseer exists because of these repos. They are some of my favorites, they inspired this whole thing, and every one of them deserves a star. Go give them one.

| Repo | Why it rules | What lives on in the Overseer |
|---|---|---|
| [poteto/plugins](https://github.com/poteto/plugins) by Lauren Tan, with Cursor's thermos and team kit | The sharpest set of engineering principles and review workflows I have found for AI coding. Top tier for principles and logic, and the foundation everything else here stands on | The 20 principles, architect, interrogate, the thermo-nuclear review pair, deslop, verify-this, unslop, show-me-your-work, the loop mechanism behind seer-loop, and the guardrail rule format. Every new capability names the principle it puts into practice |
| [affaan-m/ECC](https://github.com/affaan-m/ECC) by Affaan Mustafa | The most complete agent harness out there, engineered like a product: hooks with profiles, schemas, evals, instincts, hundreds of tests | The ideas behind the guard hook (config protection, no `--no-verify`), confidence-scored cross-project lessons, pass@k and pass^k evals, and the bundle's leak checks |
| [obra/superpowers](https://github.com/obra/superpowers) by Jesse Vincent | Treats skills like code: test the agent before and after you write the skill | The baseline, change, candidate upgrade protocol, and a fresh agent per task with review after each |
| [DietrichGebert/ponytail](https://github.com/DietrichGebert/ponytail) | Teaches agents to write the smallest change that fully solves the problem | The lean ladder, the repo audit format, and the `shortcut:` debt ledger |
| [Nutlope/hallmark](https://github.com/Nutlope/hallmark) | Makes AI-built pages look designed instead of generated | The non-negotiable UI floor and the floor, reflex and finish quality gates |
| [Leonxlnx/taste-skill](https://github.com/Leonxlnx/taste-skill) | Gives frontends actual taste | The "never do this" list for generated websites |
| [pbakaus/impeccable](https://github.com/pbakaus/impeccable) by Paul Bakaus | Design fluency for agents, with a real detector behind it | Screen modes, refine or redesign, the extra reflexes in `ui-floor`, and the scored, report-only UI audit |
| [nextlevelbuilder/ui-ux-pro-max-skill](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill) | A huge, searchable library of design decisions | Design dials, product-type reasoning, master plus per-page overrides, and the priority order for UI rules |
| [emilkowalski/skills](https://github.com/emilkowalski/skills) by Emil Kowalski | Explains why some interfaces feel right and others do not, down to the millisecond, from the person who made Sonner and Vaul | The motion rules in `ui-craft`, worst-case data, and turning your corrections into taste rules |
| [jakubkrehel/skills](https://github.com/jakubkrehel/skills) by Jakub Krehel | Interface review as a real discipline: ranked, exact and honest about what it did not check | Surfaces, layout and copy rules, variants on one axis, and the search for what a redesign removed |
| [meta/astryx](https://github.com/meta/astryx) | A design system built for agents to use | The instruction pattern: one canonical `AGENTS.md`, a thin `CLAUDE.md`, rules that live next to the code |
| [AgriciDaniel/claude-seo](https://github.com/AgriciDaniel/claude-seo) | The deepest SEO toolkit for Claude Code | The audit areas behind the `seo-specialist` agent |
| [lucasmarkes/hairline](https://github.com/lucasmarkes/hairline) | Beautiful pointer-reactive line illustrations | Recommended by the Overseer whenever a project wants that look |

**The deal:** the Overseer carries their *ideas and portable rules*. The full plugins have their own scripts, catalogs, linters and browser checks, and you should run the real thing rather than a stale copy. When your project needs one, the Overseer tells you, with the install command from [Plays well with](#plays-well-with).

All copyrights and license details are in [CREDITS.md](CREDITS.md). Everything here is MIT. See [LICENSE](LICENSE).
