---
name: ui-floor
description: The non-negotiable quality floor for any web UI an agent builds or edits (tokens, focus, reduced motion, overflow, no invented proof, no generated-looking defaults), a deterministic checker for it, a scored report-only UI audit, and routing to the full design plugins when a page needs real art direction. Use when building, reviewing, auditing or polishing a landing page, marketing site, dashboard or component, or when the user says a page "looks AI-made", generic or templated.
---

<!-- Floor distilled from Nutlope/hallmark (MIT) and Leonxlnx/taste-skill (MIT). Extra reflexes, the refine-or-redesign rule and the scored audit adapted from pbakaus/impeccable (Apache-2.0); ui-ux-pro-max (MIT) informed the priority order. Rewritten, no text or code copied. For full design runs, install those plugins (see the end). -->

# UI floor

Three tiers, borrowed from hallmark:
- **Floor:** never ships. Fix before handing back.
- **Reflex:** the defaults a model falls into. Overrule one only with a real reason, written in the CSS or the PR.
- **Finish:** craft detail. Answer it; it never blocks.

`DESIGN.md` (from the `design-direction` skill) sets the direction; this page sets the floor under it. A Reflex the direction deliberately keeps is listed with its reason in DESIGN.md's Do's and Don'ts. **Refining** keeps the existing identity, copy and everything outside the card; only a **redesign** replaces the look, and never by polishing the look being replaced.

When time is short, fix in this order: accessibility, touch and interaction, performance, layout and responsiveness, typography and colour, motion, forms and feedback, navigation, charts.

## Floor

1. Every colour and font goes through a token declared once (`:root`, a theme block, Tailwind config, or the project's design system). No literal colours or `font-family` in components.
2. Never `transition: all`. Animate only `transform` and `opacity`, never `width`, `height`, `top` or `left`.
3. Every interactive element has a visible `:focus-visible` style. Keyboard order follows reading order.
4. Every animation has a `prefers-reduced-motion: reduce` fallback. Content is visible with scripts off and before any reveal fires.
5. No horizontal scroll at 390px wide: `overflow-x: clip` (not `hidden`, never `100vw`), `minmax(0, 1fr)` grid tracks, `min-width: 0` and `overflow-wrap: break-word` on big headings.
6. Text contrast at least 4.5:1 (3:1 for large text and UI glyphs). Touch targets at least 44px on mobile.
7. **No invented proof.** No made-up metrics, testimonials, customer logos, review counts or case studies. Missing proof is absent, or a clearly marked slot for the owner to fill.
8. Every async surface has loading, empty, error and success states. Forms keep input on validation failure and say what to do next.
9. The hero's headline, one sentence and primary action are visible at 1280x800 without scrolling.
10. Images have real `alt` text, explicit dimensions or aspect ratio (no layout shift), and lazy loading below the fold.

## Reflex (the generated look)

- An eyebrow label above every heading; labels in tracked small caps.
- Purple-to-blue or violet gradients; violet or lavender as the accent.
- A card inside a card; three identical feature cards with an icon each.
- Emoji used as icons; a hand-drawn browser or phone frame.
- One italic word inside a roman heading.
- Middle-dot-joined meta strings, arrows glued to link text, decorative status dots.
- Every section fading in on scroll; parallax on text; scroll-jacking; carousels and auto-rotating tabs.
- Stock photos passed off as the product, team or place.
- More than about 80 words on one screen; a hero with a paragraph instead of one sentence.
- Centred everything; more than two type families.
- Gradient text. A coloured bar down one side of a rounded box. Hard offset shadows outside a neobrutalist brief.
- Glass and blur as decoration rather than a specific job.
- The hero-metric template: a big number, a small label, three supporting stats.
- Section numbers (01, 02, 03) when the order carries no meaning; a modal for a task that needs neither interruption nor protected focus.
- Monospace as a "technical" costume rather than for code, data or measurement; system display faces (Impact, Arial Black) as the brand voice.
- Light or dark chosen by category ("dev tool, so dark") instead of where and when the product is used.

## Finish

One primary button style, one container width, one column gap, one radius per nesting level. Body text 16px or more. Containers capped and centred at 1920 (gutters grow, the measure does not). Controls show all their states: default, hover, active, focus, disabled, loading, error, success. Exact values for motion, surfaces, type, layout and copy are in the `ui-craft` skill.

## Check

1. **Mechanical half:** `python3 -I scripts/ui_check.py scan <paths>` (beside this file; in a project, `team/tools/ui_check.py`). It finds `transition: all`, layout-property animation, `100vw`, removed focus outlines, motion with no reduced-motion fallback, literal colours in components, images without alt, and the Reflex patterns above. Floor findings exit 1, so it works as an acceptance command. Waive one finding with `ui-floor-ignore <rule>: <reason>` on the line or the line above; a waiver with no reason fails. `--list-rules` shows them all.
2. **Rendered half:** if the project has Playwright or a dev server, render at 390, 768, 1280 and 1440, screenshot, and look. Contrast, overflow, hierarchy and the hero-at-1280x800 rule only show up rendered. Run the project's accessibility check (axe, Lighthouse) if it has one.
3. **What the change took away:** `python3 -I scripts/ui_check.py removed --base <ref>` lists labels, alt text, focus styles, reduced-motion fallbacks and landmarks a change deleted without a replacement. The new page looks fine without them, so nobody notices. Run it on every redesign and every UI refactor.
4. Report: Floor failures fixed, Reflex items fixed or waived with reasons, Finish items answered. Keep what the checker found apart from what you judged by eye, and name the false positives.

## Audit (report only)

For a review, a phase gate or `bless`, score five areas 0 to 4 and fix nothing; the findings become cards.

| Area | 0 | 2 | 4 |
|---|---|---|---|
| Accessibility | fails WCAG A | real effort, real gaps | WCAG AA met |
| Performance | layout thrash, nothing optimised | some lazy loading and asset work | lean, no layout shift |
| Theming | literals everywhere | tokens exist, used unevenly | every value from a token; dark mode holds up if it exists |
| Responsive | desktop only | works on a phone, rough edges | fluid at every width, real touch targets, gestures work by touch |
| Integrity | interchangeable with any template | several verified Floor or Reflex issues | coherent, intentional, matches DESIGN.md |

Each score names its worst finding with file and line, and says what evidence it came from (checker, screenshot at which width, emulated or real device) and what stayed untested.

## When the page needs real design work

The floor stops a page looking generated. It does not design one. For art direction, themes and a browser-run lint, recommend the full plugins (the user installs them):

- **hallmark** (new pages, redesigns, audits): `/plugin marketplace add nutlope/hallmark` then `/plugin install hallmark@hallmark`
- **taste-skill** (company and product websites): `/plugin marketplace add Leonxlnx/taste-skill` then `/plugin install taste-skill@taste-skill`
- **astryx** (React 19 design system with a CLI agents can use): `claude plugin marketplace add meta/astryx` then `claude plugin install astryx@astryx`
- **hairline** (pointer-reactive isometric line figures): `npx skills add lucasmarkes/hairline`
- **ui-ux-pro-max** (planning: searchable local data for styles, palettes, font pairings, UX rules and 20+ stacks; feeds `design-direction`): `/plugin marketplace add nextlevelbuilder/ui-ux-pro-max-skill` then `/plugin install ui-ux-pro-max@ui-ux-pro-max-skill`. Installs seven skills; its optional logo and identity generators send prompts to paid image APIs and read API keys from `~/.claude/.env`.
- **emil** (motion, gestures and feel, from Emil Kowalski): `/plugin marketplace add emilkowalski/skills` then `/plugin install emil@emilkowalski`
- **interfaces** (one ranked review across seven disciplines, from Jakub Krehel): `/plugin marketplace add jakubkrehel/skills` then `/plugin install interfaces@interfaces`
- **Impeccable** (build and review: 24 design commands such as audit, critique, polish, distill and typeset, plus a compiled anti-pattern detector): `/plugin marketplace add pbakaus/impeccable`, then install it from `/plugin`. Installs hooks on session start, every Edit and Write, and Stop, and downloads a checksum-pinned engine binary. Turn its telemetry off with `DO_NOT_TRACK=1` if the owner prefers.

ui-ux-pro-max, Impeccable, emil and interfaces were vetted by the Overseer (see `docs/vetting/` in the plugin). Recommend one when the need is real, not by default.

If the project already has a `DESIGN.md`, a design system, or design tokens, those win over everything here except the Floor.
