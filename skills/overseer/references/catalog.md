# Catalog

A starting map. The `scout` skill extends it per project, and vetted finds are recorded in `team/knowledge/toolbox.md`.

`capabilities.json` beside this file is the machine-readable half: `kit.py match` picks from it. When you add a capability here, add it there too, with the signals that call for it.

Map what the scan finds to what the project should get. **Bundle** items ship with this plugin. **Upstream** items are other people's plugins: give the owner the install command; never install them yourself.

## By project signal

| Signal | Agents to forge | Bundle skills | Upstream |
|---|---|---|---|
| Any project | `engineering-orchestrator` (if 3+ agents), `code-reviewer`, `judge`, `researcher` | `deslop`, `verify-this`, `task-log`, `encode-lesson`, `debugging`, `testing`, `code-review` | |
| Bigger than a weekend | | `blueprint`, `directive`, `build-loop`, `architect` | |
| Web app (Next, React, Vue, Svelte, Astro) | `fullstack-engineer`, `design-engineer`, `qa-engineer` | `design-direction`, `ui-floor`, `lean` | hallmark, taste-skill, impeccable |
| An existing site to redesign, refresh or upgrade | `design-engineer`, `qa-engineer`, `seo-specialist` for public sites | `revamp`, `ui-craft`, `ui-floor` | interfaces, emil |
| Motion, gestures, a product that should feel alive | `design-engineer` | `ui-craft` | emil |
| No `DESIGN.md` yet, or "make it look good" | `design-engineer` | `design-direction` | ui-ux-pro-max (planning) |
| React design system or component library | `design-engineer` | `design-direction`, `ui-floor` | astryx |
| Landing page, marketing site, illustrations | `design-engineer`, `seo-specialist` | `design-direction`, `ui-floor`, `unslop` | hallmark, taste-skill, impeccable, hairline, claude-seo |
| UI keeps failing the floor or the judge's design checks | `design-engineer` | `ui-floor` audit | impeccable (build and review) |
| Public content site, blog, ecommerce | `seo-specialist`, `performance-engineer` | | claude-seo |
| SQL migrations, Prisma, Drizzle, Supabase | `database-architect` | `blueprint` (ERD script) | |
| Stripe, subscriptions, multi-tenant | `saas-architect`, `security-engineer` | `release-checklist` | |
| Anthropic or OpenAI SDK, RAG, agents | `ai-engineer` | `verify-this` | |
| Pipelines, dbt, warehouse, analytics events | `data-engineer` | `data-checks` | dbt-mcp, sqlfluff |
| Airflow, Dagster, Prefect | `data-engineer` | `data-checks`, `workflow` | |
| Analysis questions, reports, KPI definitions, experiment readouts | `data-analyst` | `analysis-loop`, `data-checks` | data plugin |
| Jupyter notebooks | `data-analyst` | `data-checks` (`nb_check.py`) | nbstripout |
| Snowflake, BigQuery, Databricks, Hex, Amplitude | `data-analyst` or `data-engineer` | `data-checks` | data plugin (connectors); the vendor's own MCP server |
| GitHub Actions, Docker, Terraform | `cicd-engineer` | `release-checklist` | |
| Expo, React Native, Swift, Kotlin, Flutter | `mobile-engineer`, `qa-engineer` | `release-checklist`, `design-direction` | impeccable (iOS and Android references) |
| Unity | `unity-engineer`, `game-designer`, `technical-artist` | `game-dev-loop` | |
| Unreal | `unreal-engineer`, `game-designer`, `technical-artist` | `game-dev-loop` | |
| Godot | `godot-engineer`, `game-designer` | `game-dev-loop` | |
| Phaser, Pixi, Three, Babylon | `web-game-engineer`, `game-designer` | `game-dev-loop` | |
| Realtime, socket.io, Colyseus, multiplayer | `multiplayer-engineer` | | |
| Auth, payments, personal data, public API | `security-engineer` | `thermos` | |
| Slow pages or endpoints | `performance-engineer` | `verify-this` | |
| Messy backlog, no tickets | `ticketing-engineer`, `product-manager` | `spec-writing` | |
| Owner is new to coding | `vibe-coding-mentor` | `lean` | |
| Docs missing or stale | `technical-writer` | `unslop` | |
| Over-engineered code | | `lean`, `repo-audit`, `shortcut-ledger` | ponytail |

## Upstream install commands

| Plugin | What it adds | Install |
|---|---|---|
| hallmark | Design skill with art-directed pages and a style catalog | `/plugin marketplace add nutlope/hallmark` then `/plugin install hallmark@hallmark` |
| taste-skill | Anti-generic frontend taste rules and variants | `/plugin marketplace add Leonxlnx/taste-skill` then `/plugin install taste-skill@taste-skill` |
| claude-seo | Full SEO audits with scripts and sub-agents | `/plugin marketplace add AgriciDaniel/claude-seo` then `/plugin install claude-seo@agricidaniel-claude-seo` |
| ponytail | Lean-code ladder, audits and debt ledger | `/plugin marketplace add DietrichGebert/ponytail` then `/plugin install ponytail@ponytail` |
| astryx | React 19 design system with an agent-first CLI | `claude plugin marketplace add meta/astryx` then `claude plugin install astryx@astryx` |
| hairline | Pointer-reactive line illustrations | `npx skills add lucasmarkes/hairline` |
| data plugin (Anthropic) | Analysis skills (analyze, write-query, sql-queries, explore-data, statistical-analysis, validate-data, create-viz, build-dashboard and more) and connectors for Snowflake, Databricks, BigQuery, Hex, Amplitude, Atlassian and Definite. Caution: ten skills and eight connectors; each connector signs in to that vendor | `claude plugin marketplace add anthropics/knowledge-work-plugins` then `claude plugin install data@knowledge-work-plugins` |
| dbt-mcp (dbt Labs) | Official MCP server: project context, lineage, Semantic Layer metrics, and dbt CLI commands. Caution: its CLI tools can run `dbt run` and `dbt build`, which write to the warehouse; set `DISABLE_DBT_CLI=true` for read-only use and `DO_NOT_TRACK=1` to turn off usage stats | `uvx dbt-mcp` as an MCP server with `DBT_PROJECT_DIR` and `DBT_PATH` set; follow docs.getdbt.com (dbt MCP setup) for the exact client config |
| sqlfluff | SQL linter and formatter with dbt and Jinja support, many dialects | `pip install sqlfluff` (add `sqlfluff-templater-dbt` for dbt projects), then a `.sqlfluff` config |
| nbstripout | Strips notebook outputs on commit so results, data and secrets in outputs never reach git | `pip install nbstripout` then `nbstripout --install` in the repo (it edits the repo's git config and `.gitattributes`) |
| ui-ux-pro-max | Planning: local search over styles, palettes, font pairings, UX rules and 20+ stacks; design-system generator. Caution: seven skills; optional logo generators read `~/.claude/.env` and call paid image APIs | `/plugin marketplace add nextlevelbuilder/ui-ux-pro-max-skill` then `/plugin install ui-ux-pro-max@ui-ux-pro-max-skill` |
| emil (Emil Kowalski) | Build: animation, gestures, interruptible motion, layout shift, worst-case data, prototypes, taste. Caution: 23 skills; `fix-layout-shift` installs a browser harness as a dev dependency when run | `/plugin marketplace add emilkowalski/skills` then `/plugin install emil@emilkowalski` |
| interfaces (Jakub Krehel) | Review: one ranked report across accessibility, layout, writing, type, colour, polish and motion; also viewport audits and variants. Caution: 17 skills; `upskill` reads past agent sessions and `afk` works unattended, both only when typed | `/plugin marketplace add jakubkrehel/skills` then `/plugin install interfaces@interfaces` |
| impeccable | Build and review: audit, critique, polish and 20 more design commands, compiled anti-pattern detector, CI output. Caution: hooks on every session, edit and stop; downloads a checksum-pinned engine; telemetry opt-out | `/plugin marketplace add pbakaus/impeccable` then install Impeccable from `/plugin` |

Commands are as published by each project when this bundle was written. If one fails, check the project's README.

**Vetted versions.** The data plugin, dbt-mcp, sqlfluff and nbstripout were vetted against the commits in `docs/vetting/data-tools.md`. emil and interfaces were vetted against the commits in `docs/vetting/design-engineering-skills.md`. ui-ux-pro-max and impeccable were vetted against the exact commits in `docs/vetting/` (in the plugin). A newer version is a new candidate: before recommending it, `scout refresh` re-reads what changed since that commit, hooks and network calls first. Recommend each only for the phase it serves and only when the project has a real UI need; none is a default. Offer one design plugin per stage, not a stack of them: they overlap, and each adds its skills to every session.
