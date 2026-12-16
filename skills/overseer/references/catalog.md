# Catalog

A starting map. The `scout` skill extends it per project, and vetted finds are recorded in `team/knowledge/toolbox.md`.

Map what the scan finds to what the project should get. **Bundle** items ship with this plugin. **Upstream** items are other people's plugins: give the owner the install command; never install them yourself.

## By project signal

| Signal | Agents to forge | Bundle skills | Upstream |
|---|---|---|---|
| Any project | `engineering-orchestrator` (if 3+ agents), `code-reviewer`, `judge`, `researcher` | `deslop`, `verify-this`, `task-log`, `encode-lesson`, `debugging`, `testing`, `code-review` | |
| Bigger than a weekend | | `blueprint`, `directive`, `build-loop`, `architect` | |
| Web app (Next, React, Vue, Svelte, Astro) | `fullstack-engineer`, `design-engineer`, `qa-engineer` | `ui-floor`, `lean` | hallmark, taste-skill |
| React design system or component library | `design-engineer` | `ui-floor` | astryx |
| Landing page, marketing site, illustrations | `design-engineer`, `seo-specialist` | `ui-floor`, `unslop` | hallmark, taste-skill, hairline, claude-seo |
| Public content site, blog, ecommerce | `seo-specialist`, `performance-engineer` | | claude-seo |
| SQL migrations, Prisma, Drizzle, Supabase | `database-architect` | `blueprint` (ERD script) | |
| Stripe, subscriptions, multi-tenant | `saas-architect`, `security-engineer` | `release-checklist` | |
| Anthropic or OpenAI SDK, RAG, agents | `ai-engineer` | `verify-this` | |
| Pipelines, dbt, warehouse, analytics events | `data-engineer` | | |
| GitHub Actions, Docker, Terraform | `cicd-engineer` | `release-checklist` | |
| Expo, React Native, Swift, Kotlin, Flutter | `mobile-engineer`, `qa-engineer` | `release-checklist` | |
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

Commands are as published by each project when this bundle was written. If one fails, check the project's README.
