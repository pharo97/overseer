---
name: ui-floor
description: The non-negotiable quality floor for any web UI an agent builds or edits (tokens, focus, reduced motion, overflow, no invented proof, no generated-looking defaults), plus routing to the full design plugins when a page needs real art direction. Use when building, reviewing or polishing a landing page, marketing site, dashboard or component, or when the user says a page "looks AI-made", generic or templated.
---

<!-- Floor distilled from Nutlope/hallmark (MIT) and Leonxlnx/taste-skill (MIT). For full design runs, install those plugins (see the end). -->

# UI floor

Three tiers, borrowed from hallmark:
- **Floor:** never ships. Fix before handing back.
- **Reflex:** the defaults a model falls into. Overrule one only with a real reason, written in the CSS or the PR.
- **Finish:** craft detail. Answer it; it never blocks.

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

## Finish

One primary button style, one container width, one column gap, one radius per nesting level. Body text 16px or more. Containers capped and centred at 1920 (gutters grow, the measure does not). Controls show all their states: default, hover, active, focus, disabled, loading, error, success.

## Check

If the project has Playwright or a dev server, render at 390, 768, 1280 and 1440, screenshot, and look. Run the project's accessibility check (axe, Lighthouse) if it has one. Report: Floor failures fixed, Reflex items fixed or waived with reasons, Finish items answered.

## When the page needs real design work

The floor stops a page looking generated. It does not design one. For art direction, themes and a browser-run lint, recommend the full plugins (the user installs them):

- **hallmark** (new pages, redesigns, audits): `/plugin marketplace add nutlope/hallmark` then `/plugin install hallmark@hallmark`
- **taste-skill** (company and product websites): `/plugin marketplace add Leonxlnx/taste-skill` then `/plugin install taste-skill@taste-skill`
- **astryx** (React 19 design system with a CLI agents can use): `claude plugin marketplace add meta/astryx` then `claude plugin install astryx@astryx`
- **hairline** (pointer-reactive isometric line figures): `npx skills add lucasmarkes/hairline`

If the project already has a `DESIGN.md`, a design system, or design tokens, those win over everything here except the Floor.
