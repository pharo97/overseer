# 0005. Design toolkits are recommended per phase, and share one DESIGN.md

Status: accepted (v1.4.0)

## Context
Two large design toolkits fit the Overseer: ui-ux-pro-max (seven skills of searchable design data) and Impeccable (24 design commands, five agents, three hooks and a compiled detector). The Overseer already had `design-engineer`, `ui-floor`, `deslop` and `unslop`. Bundling either toolkit would duplicate those, go stale as a fork, and cost context in every project, UI or not.

## Decision
- Neither is bundled. Both are vetted against exact commits (`docs/vetting/`) and recommended by `scout` only when a project has a real UI need, each for the phase it serves: ui-ux-pro-max for planning, Impeccable for build and review. The owner installs.
- The Overseer adopts their ideas in its own words: `design-direction` (modes, dials, refine or redesign, a root `PRODUCT.md` and `DESIGN.md`) and the extra reflexes and scored audit in `ui-floor`.
- `DESIGN.md` follows the open DESIGN.md format (google-labs-code/design.md), the same file Impeccable reads, so the Overseer, Impeccable and other tools share one source of truth. ui-ux-pro-max output lands in `DESIGN.md`, not in a second `MASTER.md`.
- The mechanical floor check is `ui_check.py`: standard-library Python, read-only, no binary and no network, so it can be an acceptance command and run in CI. It does not try to match Impeccable's detector; projects that want that depth install Impeccable.

## Consequences
- A project without a UI pays nothing. A UI project gets a direction at planning and a floor that fails cards, with no install.
- `ui_check.py` is pattern matching: it misses what only shows rendered (contrast, overflow, hierarchy) and can raise false positives, so findings are evidence and waivers need a reason.
- A new upstream version is a new candidate; `scout refresh` re-reads it before the recommendation stands.
- Rejected: vendoring either toolkit (stale forks, licence notices to carry, context cost), auto-installing on UI projects (the owner installs), and porting Impeccable's detector (it is a compiled engine with a browser half; a shallow port would give false confidence).
