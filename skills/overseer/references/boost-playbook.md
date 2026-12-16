# Boost playbook

Each boost: trigger (what the audit found), action, verification. Apply only approved boosts, smallest first. Any boost that edits an agent follows the `agent-eval` upgrade protocol when that agent has eval cases: baseline, change, candidate, keep only on IMPROVED (or UNCHANGED and simpler).

| Trigger | Boost | Verify |
|---|---|---|
| No `CLAUDE.md` | Write a lean one from the scan (stack, run, test, layout, hard rules). Starter in the plugin's `starter/` | Commands in it run |
| `CLAUDE.md` over 200 lines | Move path-specific parts to nested files or `.claude/rules/` with `paths:`; move long knowledge to skills | Line count; nothing lost (diff) |
| Diverging `CLAUDE.md` and `AGENTS.md` | Make `AGENTS.md` canonical, `CLAUDE.md` a pointer with `@AGENTS.md` | Both load; no duplicate rules |
| Cursor rules only | Port live rules into `.claude/rules/` | Each rule maps to a file |
| Generic or bloated agents | Upgrade in place to the seven-section standard with project context; trim to under 200 lines | Scanner shows no missing sections; `agent-eval compare` is not REGRESSED |
| An agent the judge keeps failing | Write eval cases from its failures (`agent-eval`), then change one thing at a time | `agent-eval compare` says IMPROVED |
| Two agents with overlapping jobs | Merge into one, keep the stronger one's cases as regression cases | Merged agent passes both sets |
| Missing owner for a surface | Forge from templates | Scanner; dry-run dispatch on a tiny task |
| Builder judges itself | Add the `judge` agent; route verification to it | One card judged by a separate agent |
| Untriggerable skills | Rewrite descriptions with "Use when" triggers | Scanner clean |
| Duplicate skills | Keep one; disable others (do not delete) | Scanner shows no duplicates |
| Uncapped or self-grading loop | See [loop-doctor.md](loop-doctor.md) | Loop stops at cap in a dry run |
| Slop in code | `deslop` on the worst files, one PR per area | Checks pass; diff is behavior-neutral |
| Type escapes and lint disables | Fix the worst ten; add a lint rule so they stop (`encode-lesson`) | Lint passes with the rule on |
| Repeated mistakes | `encode-lesson` to the strongest rung | The guard fires on a known-bad example |
| No tests on core flows | `testing` skill: one test per critical journey | Tests run in CI |
| No plan before a big build | `blueprint` | Pack exists; owner signs off decisions |
| No task log | `task-log` skill plus a line in `CLAUDE.md` | Next agent run appends an entry |
| Unknown domain or API | `research` then link the knowledge file from the agents that need it | File cites primary sources |
| UI looks generated | `ui-floor` and `ui_check.py`; recommend hallmark, taste-skill or impeccable install | `ui_check.py` with zero Floor findings, and screenshots |
| UI project with no `DESIGN.md` | `design-direction` | `DESIGN.md` lint passes; owner approved the direction |
| Data models with no tests on their grain | `data-checks`; `unique` and `not_null` on every mart's key | `dbt test` on dev passes with the new tests |
| Notebooks that do not rerun, or leak secrets | `nb_check.py`; recommend nbstripout | `nb_check.py` reports zero Floor findings |
| Numbers nobody can reproduce | `analysis-loop`; saved queries and an acceptance script per headline number | `data_check.py assert` reproduces it |
| Public site, no SEO basics | `seo-specialist` agent; recommend claude-seo install | Metadata, sitemap, schema validate |
| Over-built code | `lean` skill and `repo-audit` | Lines removed, checks pass |
| Risky permissions or secrets | Owner only: explain the risk and the exact edit | Owner applies |

## Skills and plugins: copy or recommend?

- Bundle skill the project will always want (for example `deslop`, `task-log`): it is already available through the Overseer plugin. Copy into `.claude/skills/` only if the owner wants the project to work without the plugin.
- Upstream plugin or tool (hallmark, taste-skill, impeccable, ui-ux-pro-max, the data plugin, dbt-mcp, sqlfluff, nbstripout, claude-seo, ponytail, astryx, hairline): give the install command from [catalog.md](catalog.md). Never install for the owner.
