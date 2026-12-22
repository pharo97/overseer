# emil and interfaces · checked 2026-12-22

Vetted with the `scout` skill: cloned into a scratch folder outside any project, read, never run. Not every file was read line by line: the skills the Overseer learned from were read in full; the rest were checked by inventory, frontmatter and pattern search.

## emil · Recommend

- **What:** 23 skills by Emil Kowalski (author of Sonner and Vaul) for building interfaces that feel right: animation, gestures, interruption, layout shift, worst-case data, prototypes, native-feeling mobile web, picking libraries, and learning the owner's taste.
- **For:** building and polishing UI. **Phase:** build.
- **Link:** https://github.com/emilkowalski/skills
- **Install:** `/plugin marketplace add emilkowalski/skills` then `/plugin install emil@emilkowalski`
- **Version read:** plugin 1.0.0, HEAD 82d613b (2026-12-17)

## interfaces · Recommend

- **What:** 17 skills by Jakub Krehel: seven knowledge skills (accessibility, layout, writing, typography, colour, polish, motion) that `better-interface` runs as one ranked review, plus change review, viewport audits, variants, state pages and more.
- **For:** reviewing UI before a gate. **Phase:** gate, and review of a revamp.
- **Link:** https://github.com/jakubkrehel/skills
- **Install:** `/plugin marketplace add jakubkrehel/skills` then `/plugin install interfaces@interfaces`
- **Version read:** plugin 1.26.2, HEAD 2c72762 (2026-12-19)

## Evidence

| Check | emil | interfaces |
|---|---|---|
| License | MIT, `LICENSE` present | MIT, `LICENSE` present |
| Maintenance | Last commit five days before this check | Last commit three days before this check |
| Hidden Unicode | None in any text file | None in any text file |
| Hooks, MCP servers, tool grants | None | None |
| Scripts | None: markdown only | A repo linter and its test (not part of any skill), and `measure.js` and `sweep.mjs` for the viewport audit |
| Network | No telemetry or fetches found. Links point to docs and the author's site | No telemetry found. The scripts name only `localhost` |
| Instructions aimed at the model | Several skills tell the agent to treat repository and page text as data | Same, and change review is written never to touch the working tree |
| Footprint | 23 skill descriptions in every session; some start only when typed | 17 skill descriptions; the ones that write throwaway code or run unattended start only when typed |
| Scanner | Six skills quote "ignore previous instructions" inside a warning to distrust such text. Read in context: harmless. The scanner now labels this pattern | No flags |

## Watch

- `fix-layout-shift` (emil) installs a browser-testing package as a dev dependency and writes a harness into the project when it runs.
- `upskill` (interfaces) reads past agent sessions, which can hold secrets. It keeps its files in a git-excluded folder and says never to send them out. It starts only when typed.
- `afk` (interfaces) works unattended on a local branch. It starts only when typed. In Overseer Mode, use the build loop instead: it has a judge and owner gates.
- `viewport-audit` (interfaces) edits the working tree and saves screenshots to the desktop.
- The two overlap with each other and with Impeccable, and disagree on details (press scale 0.97 or 0.96, a little bounce or none). Offer one per stage. The project's `DESIGN.md` settles any conflict.

## Ideas adopted (rewritten, no code or text copied)

From emil: how often something is seen decides whether it moves; duration and easing budgets; popups that grow from their trigger; motion that survives being interrupted; believable worst-case data; turning a designer's corrections into rules with their reasons. From interfaces: nested corner radii, shadows for depth and borders for structure; delete first, add last; one cause is one finding; variants that differ on one axis; copy rules; reading a rendered page's real system; looking for what a change removed; the scorecard that opens a repeat run by asking whether last time's tools helped.

They live in `ui-craft`, `revamp`, `ui_check.py removed`, and `runs.py`. Where the two disagreed, `ui-craft` picks one value and says it is a default. The scripts are the Overseer's own, standard library only.
