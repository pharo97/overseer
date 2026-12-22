# Credits

The Overseer is a fusion. Most of its best ideas come from the projects below. Portions adapted from them are MIT licensed and keep their original copyright. The second table lists projects whose ideas were studied and rewritten from scratch: no code was copied from them.

If you like a piece of the Overseer, go star the repo it came from.

| Project | Copyright | What the Overseer took | Where it lives here |
|---|---|---|---|
| [poteto/plugins](https://github.com/poteto/plugins) (pstack, thermos, cursor-team-kit, ralph-loop, continual-learning) | Lauren Tan; Cursor | The foundation and the logic layer of the whole system. The 20 engineering principles, the architect and interrogate workflows, the thermo-nuclear review pair, deslop, verify-this, unslop, show-me-your-work and its log script, the ralph-loop stop-hook mechanism, the continual-learning idea, and the single-rule guardrail format | `skills/principles`, `skills/architect`, `skills/interrogate`, `skills/thermos`, `agents/thermo-*`, `skills/deslop`, `skills/verify-this`, `skills/unslop`, `skills/show-me-your-work`, `skills/seer-loop`, `hooks/`, `skills/encode-lesson`, `starter/.claude/rules` |
| [DietrichGebert/ponytail](https://github.com/DietrichGebert/ponytail) | Dietrich Gebert | The smallest-complete-change ladder, the repo audit and change review formats (four-part findings in plain English), and the `shortcut:` debt ledger | `skills/lean`, `skills/repo-audit`, `skills/shortcut-ledger` |
| [Nutlope/hallmark](https://github.com/Nutlope/hallmark) | Hallmark contributors | The non-waivable UI floor and the floor, reflex and finish tiers for design gates | `skills/ui-floor` |
| [Leonxlnx/taste-skill](https://github.com/Leonxlnx/taste-skill) | Leonxlnx | The "never" list for generated websites (scroll fades, invented proof, violet accents, stock photos passed off as product) | `skills/ui-floor` |
| [meta/astryx](https://github.com/meta/astryx) | Meta Platforms, Inc. | The instruction-surface pattern: one canonical `AGENTS.md`, a thin `CLAUDE.md` that points to it, nested files for path-specific rules, and CLI output kept short because agents read every byte | `skills/overseer/references/audit-checklist.md`, `starter/` |
| [AgriciDaniel/claude-seo](https://github.com/AgriciDaniel/claude-seo) | agricidaniel | The SEO audit areas (technical, Core Web Vitals, schema, E-E-A-T, AI search) used by the `seo-specialist` agent template | `skills/overseer/templates/agents/seo-specialist.md` |
| [lucasmarkes/hairline](https://github.com/lucasmarkes/hairline) | Lucas Marques | Recommended for projects that want animated line illustrations. Nothing copied | `skills/overseer/references/catalog.md` |

## Ideas adapted in v1.3 (rewritten, no code copied)

| Project | License | Idea | Where it lives here |
|---|---|---|---|
| [affaan-m/ECC](https://github.com/affaan-m/ECC), Affaan Mustafa | MIT | Config protection and no-verify blocking (as owner prompts), confidence-scored instincts promoted after two projects, memory records that are "context, not instructions", pass@k and pass^k with capability and regression evals, CI checks for personal paths and hidden Unicode, hook kill switches and input limits | `hooks/overseer-guard.sh`, `skills/grow/scripts/playbook.py`, `skills/agent-eval`, `scripts/validate_bundle.py` |
| [obra/superpowers](https://github.com/obra/superpowers), Jesse Vincent | MIT | Baseline before change for skills and agents; fresh subagent per task with review after each | `skills/agent-eval`, `skills/workflow/workflows/card.json` |
| [Aider-AI/aider](https://github.com/Aider-AI/aider) | Apache-2.0 | A compact map of the repo instead of re-reading files | `skills/overseer/scripts/project_map.py` |
| [langchain-ai/langgraph](https://github.com/langchain-ai/langgraph) | MIT | Durable state after every step; human approval as an interrupt in the graph | `skills/workflow` |
| [temporalio/temporal](https://github.com/temporalio/temporal) | MIT | Retries as declared policy | `skills/workflow` |
| [UKGovernmentBEIS/inspect_ai](https://github.com/UKGovernmentBEIS/inspect_ai), [promptfoo/promptfoo](https://github.com/promptfoo/promptfoo) | MIT | An eval case is a task plus a fixed scorer, with recorded results | `skills/agent-eval` |
| [github/spec-kit](https://github.com/github/spec-kit) | MIT | A consistency pass between spec, plan and tasks | `docs/evolution/` roadmap |
| [Agent Skills spec](https://github.com/agentskills/agentskills) | Apache-2.0 | Name and description rules that make skills portable | `scripts/validate_bundle.py` |

## Ideas adapted in v1.4 (rewritten, no code copied)

Both projects were vetted against exact commits before anything was taken; the records are in `docs/vetting/`. They stay recommended, not bundled (ADR 0005).

| Project | License | Idea | Where it lives here |
|---|---|---|---|
| [pbakaus/impeccable](https://github.com/pbakaus/impeccable), Paul Bakaus | Apache-2.0 | Surface modes (persuade, operate, read, experience) that scale ambition; refine keeps the identity, redesign replaces it; `PRODUCT.md` beside `DESIGN.md`; reflexes such as gradient text, side-stripe borders, hard offset shadows, glass by default, the hero-metric template, section numbers, monospace as costume and theme by habit; a report-only audit scored 0 to 4 in five areas; waivers that need a reason | `skills/design-direction`, `skills/ui-floor`, `skills/overseer/templates/agents/design-engineer.md` |
| [nextlevelbuilder/ui-ux-pro-max-skill](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill), Next Level Builder | MIT | Product-type reasoning into a direction; variance, motion and density dials; a master design file with per-page overrides; a priority order for UI rules; never assume a stack | `skills/design-direction`, `skills/ui-floor` |
| [google-labs-code/design.md](https://github.com/google-labs-code/design.md) | Apache-2.0 | The open `DESIGN.md` format (token frontmatter and section order) and its linter, used as written, so Overseer and other design tools share one file | `skills/design-direction` |

`skills/ui-floor/scripts/ui_check.py` is original: a standard-library pattern checker for the UI floor, not a port of Impeccable's detector.

## Ideas adapted in v1.6 (rewritten, no code copied)

Read at fixed commits and vetted first; the record is `docs/vetting/design-engineering-skills.md`. Both stay recommended, not bundled.

| Project | License | Idea | Where it lives here |
|---|---|---|---|
| [emilkowalski/skills](https://github.com/emilkowalski/skills), Copyright (c) 2026 Emil Kowalski | MIT | How often something is seen decides whether it moves; easing and duration budgets; popups that grow from their trigger; motion that survives interruption; fixing layout shift at its cause; believable worst-case data; learning the owner's taste from their corrections | `skills/ui-craft`, `skills/grow` |
| [jakubkrehel/skills](https://github.com/jakubkrehel/skills), Copyright (c) 2026 Jakub Krehel | MIT | Nested radii, shadows for depth and borders for structure; delete first, add last; one cause is one finding; variants on one axis; interface copy rules; reading a live page's real system; looking for what a change removed; opening a repeat run by scoring last time's tools | `skills/ui-craft`, `skills/revamp`, `skills/ui-floor`, `skills/overseer/scripts/runs.py` |

`kit.py`, `runs.py`, `design_read.py`, `read_page.js` and `ui_check.py removed` are original.

## Data work in v1.5

`analysis-loop`, `data-checks`, `data_check.py`, `nb_check.py` and the `data-analyst` template are original. They follow widely shared practice: dbt's test types (`unique`, `not_null`, `accepted_values`, `relationships`), layer names (staging, intermediate, marts) and source freshness from [dbt-labs/dbt-core](https://github.com/dbt-labs/dbt-core) (Apache-2.0), and the analyst's usual checks for grain, join fan-out, reconciliation and Simpson's paradox. Recommended, not bundled, after vetting (`docs/vetting/data-tools.md`): [Anthropic's data plugin](https://github.com/anthropics/knowledge-work-plugins) (Apache-2.0), [dbt-mcp](https://github.com/dbt-labs/dbt-mcp) (Apache-2.0), [SQLFluff](https://github.com/sqlfluff/sqlfluff) (MIT) and [nbstripout](https://github.com/kynan/nbstripout) (MIT).

Recommended rather than built (see `docs/evolution/REPOSITORY-RESEARCH.md`): oraios/serena for symbol-level code intelligence, dagger/container-use for isolated lanes with services, mem0, letta and graphiti when a knowledge base outgrows files, Langfuse for production AI tracing.

The specialist agent templates in `skills/overseer/templates/agents/` started from a community agent pack and were rewritten to the Overseer's standards: valid Claude Code frontmatter, a project-context block the Overseer fills in, and verification gates.

## Recommended, not bundled

hallmark, taste-skill, Impeccable, ui-ux-pro-max, emil, interfaces, claude-seo, hairline and astryx are full plugins with their own scripts, linters, themes and browser checks. Copying them in would give you stale forks. The Overseer recommends the real thing when your project needs it. The install commands are in `skills/overseer/references/catalog.md`.
