# Changelog

## 1.6.0

The Overseer now matches itself to your project, remembers every run, and can revamp a site you already have.

- **Capability matching** (`kit.py`, `capabilities.json`): the scan becomes signals, and the signals pick the agents, skills, tools, agentic flows, loops and plugins this project needs, each with its reason. One pick where several overlap; "not yet" when something must exist first; plugins are offered, never installed.
- **Flows and loops, suggested when the work has that shape**, with the command that ends each loop. Guidance for designing a project's own flow. Loops that would end on an opinion are refused.
- **Runs that build on each other** (`runs.py`, `team/evolution.jsonl`, `team/EVOLUTION.md`): what improved, what slipped, whether each accepted change moved the number it was meant to, what was agreed and never done, and one focus. `/overseer evolve` runs the pass on demand. A no is remembered with its reason. Five levels: Safe, Steady, Planned, Checked, Evolving.
- **`/overseer revamp`** (also `rvamp`): records the design an existing site really has, reviews look and flow separately, then asks: keep my direction and colours, make something new, or simply upgrade what is there. A `revamp` workflow with owner gates. `design_read.py compare` fails when the result breaks that choice or loses a page; `read_page.js` reads a live page.
- **`ui-craft` skill**: motion, surfaces, type, layout and copy with exact values; real alternatives behind a switcher; believable worst-case data; the owner's repeated corrections turned into rules.
- **`ui_check.py removed`**: labels, alt text, focus styles, reduced-motion fallbacks and landmarks a change deleted without a replacement.
- **Scanner:** recognises WordPress, Shopify, Jekyll, Hugo and plain HTML sites, motion libraries, auth and component libraries. An injection phrase quoted inside a warning is labelled as such; it still shows, and any real use beside it is still flagged.
- **Absorbed, with credit:** ideas from [emilkowalski/skills](https://github.com/emilkowalski/skills) and [jakubkrehel/skills](https://github.com/jakubkrehel/skills), rewritten, plus a vetting record and install commands for both.
- **Fixed:** the hooks, including the guard, could fail to start when the plugin was installed under a folder with a space in its name.
- ADR 0007. 107 tests (30 new).

## 1.5.0

The Overseer for data people. Run `/overseer` in a pipeline repo, a dbt project or a folder of notebooks and it understands what it is looking at, plans in questions and contracts instead of features, and gates every card on a check that exits 0 or 1.

- **Detection:** the scanner recognises dbt (and its adapter), Airflow, Dagster, Prefect, SQLMesh, dlt, Great Expectations, Soda, Looker, notebooks, Spark, DuckDB, Polars, warehouse SDKs, and the presence (never the contents) of `profiles.yml`.
- **Project map "Data work" section:** dbt models by layer, sources, generic and singular tests, adapter; Airflow DAG ids; Dagster assets and jobs; Prefect flows; notebooks; `dbt build` and `dbt test` as commands; `sqlfluff lint` when configured.
- **`data-checks` skill** with two read-only standard-library tools: `data_check.py` (`diff` two CSV results by key with tolerance, `profile` without printing text values, `assert` row counts, uniqueness, not-null and headline numbers) and `nb_check.py` (secrets in code or outputs without echoing them, out-of-order or unrun cells, saved errors, personal paths, credentials in connection strings; warnings for bulky outputs, installs and missing narrative).
- **`analysis-loop` skill** and an `analysis` workflow: question and decision first, definitions before results, sanity checks, answer with confidence and caveats, an acceptance script that recomputes the headline number, and a judge of the conclusion.
- **`data-analyst` agent template** (26 templates); `data-engineer` now works on dev targets, ends every card in a data check, and proves idempotency with a diff.
- **Overseer Mode:** a data situation with its own questions (environments, audience, personal data), recon that traces lineage without querying the warehouse, a data Phase 0, data checks at phase gates, and the tools copied to `team/tools/`.
- **Guard hook:** asks before production dbt runs, `--full-refresh`, BigQuery deletes and overwrites, cloud storage deletes, Airflow triggers, backfills and resets, `UPDATE` without `WHERE`, `MERGE`, `CREATE OR REPLACE TABLE` and `INSERT OVERWRITE`.
- **Vetted and recommended:** Anthropic's data plugin, dbt-mcp, SQLFluff and nbstripout (`docs/vetting/data-tools.md`), with install commands and cautions in the catalog.
- ADR 0006. 77 tests (11 new).

## 1.4.0

Design intelligence, on demand. Two design toolkits were vetted and their best ideas adopted in the Overseer's own words; neither is bundled. Projects without a UI pay nothing.

- **`design-direction` skill** (planning): for projects with screens, a mode per screen (persuade, operate, read, experience), variance, motion and density dials, two or three directions for the owner to pick, written to a root `PRODUCT.md` and `DESIGN.md` in the open DESIGN.md format that Impeccable and other tools also read. Refine or redesign, never both. Uses ui-ux-pro-max or Impeccable when the owner has installed them; works without either.
- **`ui_check.py`** (build): a read-only, standard-library floor checker for CSS, HTML, JSX, TSX, Vue, Svelte and Astro. Floor findings (`transition: all`, layout animation, `100vw`, removed focus, no reduced-motion fallback, literal colours, images without alt) exit 1, so UI cards and CI can gate on it; Reflex findings are reported. Waivers need a reason.
- **`ui-floor`**: new reflexes (gradient text, side-stripe borders, hard offset shadows, glass by default, hero-metric template, section numbers, monospace as costume, theme by habit, modal by reflex), a fix-priority order, and a report-only audit scoring five areas 0 to 4 at UI phase gates.
- **Overseer Mode**: a look-and-feel question for UI projects, the direction approved with the plan, `team/tools/ui_check.py` copied at setup, the UI audit at gates. `design-engineer` reads `DESIGN.md` and page overrides and works by screen mode.
- **`scout`**: vets hooks against those already installed, network use at run time (telemetry, update checks, paid APIs), checksum pinning of downloaded binaries, and install footprint; pins every verdict to a commit; maps each tool to the phase it serves.
- **Vetting records** in `docs/vetting/` for ui-ux-pro-max (a998fdd) and Impeccable (skill-v4.13.19, ff6a9cd): both Recommend with caution, with what to watch. Catalog, boost playbook and README list them with install commands.
- Fixed: the scanner flagged a loopback URL in a security test as "sends data to a raw IP". Loopback is ignored and findings in test files are labelled.
- ADR 0005: design toolkits are recommended per phase and share one `DESIGN.md`. 66 tests (7 new).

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
