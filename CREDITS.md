# Credits

The Overseer is a fusion. Most of its best ideas come from the projects below. Every one of them is MIT licensed, and the adapted portions keep their original copyright.

If you like a piece of the Overseer, go star the repo it came from.

| Project | Copyright | What the Overseer took | Where it lives here |
|---|---|---|---|
| [poteto/plugins](https://github.com/poteto/plugins) (pstack, thermos, cursor-team-kit, ralph-loop, continual-learning) | Lauren Tan; Cursor | The 20 engineering principles, the architect and interrogate workflows, the thermo-nuclear review pair, deslop, verify-this, unslop, show-me-your-work and its log script, the ralph-loop stop-hook mechanism, the continual-learning idea, and the single-rule guardrail format | `skills/principles`, `skills/architect`, `skills/interrogate`, `skills/thermos`, `agents/thermo-*`, `skills/deslop`, `skills/verify-this`, `skills/unslop`, `skills/show-me-your-work`, `skills/bounded-loop`, `hooks/`, `skills/encode-lesson`, `starter/.claude/rules` |
| [DietrichGebert/ponytail](https://github.com/DietrichGebert/ponytail) | Dietrich Gebert | The smallest-complete-change ladder, the repo audit and change review formats (four-part findings in plain English), and the `shortcut:` debt ledger | `skills/lean`, `skills/repo-audit`, `skills/shortcut-ledger` |
| [Nutlope/hallmark](https://github.com/Nutlope/hallmark) | Hallmark contributors | The non-waivable UI floor and the floor, reflex and finish tiers for design gates | `skills/ui-floor` |
| [Leonxlnx/taste-skill](https://github.com/Leonxlnx/taste-skill) | Leonxlnx | The "never" list for generated websites (scroll fades, invented proof, violet accents, stock photos passed off as product) | `skills/ui-floor` |
| [meta/astryx](https://github.com/meta/astryx) | Meta Platforms, Inc. | The instruction-surface pattern: one canonical `AGENTS.md`, a thin `CLAUDE.md` that points to it, nested files for path-specific rules, and CLI output kept short because agents read every byte | `skills/overseer/references/audit-checklist.md`, `starter/` |
| [AgriciDaniel/claude-seo](https://github.com/AgriciDaniel/claude-seo) | agricidaniel | The SEO audit areas (technical, Core Web Vitals, schema, E-E-A-T, AI search) used by the `seo-specialist` agent template | `skills/overseer/templates/agents/seo-specialist.md` |
| [lucasmarkes/hairline](https://github.com/lucasmarkes/hairline) | Lucas Marques | Recommended for projects that want animated line illustrations. Nothing copied | `skills/overseer/references/catalog.md` |

The specialist agent templates in `skills/overseer/templates/agents/` started from a community agent pack and were rewritten to the Overseer's standards: valid Claude Code frontmatter, a project-context block the Overseer fills in, and verification gates.

## Recommended, not bundled

hallmark, taste-skill, claude-seo, hairline and astryx are full plugins with their own scripts, linters, themes and browser checks. Copying them in would give you stale forks. The Overseer recommends the real thing when your project needs it. The install commands are in `skills/overseer/references/catalog.md`.
