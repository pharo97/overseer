---
name: ui-craft
description: "Design-engineering craft for interfaces that already clear the floor: when to animate and with which exact values, surfaces and shadows, type, layout that survives real data, interface copy, worst-case stress tests, real alternatives to choose between, and turning the owner's corrections into lasting rules. Use when building or polishing UI, when something feels off, sluggish, generic or unfinished, when a revamp card is being built, before showing a screen to the owner, or when the owner keeps correcting the same design detail."
argument-hint: "[build | review | variants <piece> | stress <component> | learn]"
---

<!-- Ideas from emilkowalski/skills (MIT, Emil Kowalski): frequency decides motion, easing and duration budgets, origin-aware popups, interruptible motion, worst-case data, learning taste from corrections. From jakubkrehel/skills (MIT, Jakub Krehel): concentric radius, shadows for depth and borders for structure, cheaper fix first, one owner per finding, variants on one axis, copy rules. Rewritten in the Overseer's words; where the two disagree this page picks one value. No text or code copied. -->

# UI craft

`design-direction` decides what the product should look like. `ui-floor` stops it being broken or generic. This skill is the part in between that people feel and rarely name: a menu that opens from the button they pressed, a number that does not jitter, a long name that does not push the button off the card.

Order of authority: the project's `DESIGN.md` and existing conventions, then `ui-floor`'s Floor, then this page. A consistent choice the project made on purpose is not a finding. The same detail done two different ways in one project always is.

## The four questions, in order

1. **Can it be removed?** An animation people see a hundred times a day, a divider that space would replace, a third font weight. Deleting is the best fix and the cheapest.
2. **Does the platform already do it?** A real button, a real dialog, the browser's own focus ring.
3. **Does the project already have it?** An existing token, component or curve before any new value.
4. **Only then add**, with an exact value from the references below.

This is the **subtract before you add** principle applied to screens.

## Build

Read the reference for what you are touching, not both by habit:

- [references/motion.md](references/motion.md): whether to animate, curves, durations, popups, press feedback, interruption, reduced motion.
- [references/details.md](references/details.md): surfaces, type, colour, layout, copy, phones, layout shift, and which library to reach for before hand-building.

## Review (report only unless asked to fix)

Look at the rendered screen, not only the source. Then one table, worst first, at most fifteen rows:

| Severity | Where | Now | Better | Why it matters to the person using it |
|---|---|---|---|---|

- **High:** blocks a task, hides content, misleads, or fails the Floor. **Medium:** slows people down or is inconsistent. **Low:** polish.
- One cause is one row, however many screens it shows on. A token fix outranks the same fix in one component.
- "Feels off" is not a finding. "The menu takes 400 ms and starts slowly" is.
- What you could not see rendered is **not verified**, never a finding. An empty table is a good result; do not pad it.

## Variants: let the owner choose by looking

People choose badly from descriptions and well from real screens. When a piece could honestly go more than one way:

1. One piece only: the pricing card, not "the site".
2. Pick **one axis** and take three positions on it: structure, density, emphasis, type, or voice. Three accent colours are not three variants.
3. Build them in the real page with real content, behind `?variant=<name>`, with a small plain switcher that is obviously not part of the design. Names say the idea ("Quiet", "Editorial"), never "Option A".
4. Every variant clears the Floor. That is never the thing being traded.
5. Show what each is right for and what it costs. Recommend one if asked, from how often the screen is used.
6. When they pick, build it properly and delete the switcher and the losers in the same card. Search for the variant names to prove nothing is left.

## Stress: the data nobody demos with

Demo data is chosen to look good. Before a screen is done, feed it one believable worst case through the same props, fixture or stub the good data uses:

- a long double-barrelled name, a one-letter name, an email with no place to break, a name in another script
- zero items, exactly one item ("1 members" is a bug), a thousand items
- a missing photo, a missing optional field, a very old date
- a label a third longer than the English one
- 320 px wide, and the text size doubled

Believable or at the real limit, never five hundred letter A's. The usual causes and fixes are in the table in [references/details.md](references/details.md).

## Learn: a correction made twice is a missing rule

At the end of a session with design corrections, or when `grow` runs a retro, collect them: things the owner said, values they changed in a file you wrote, versions they rejected. For each one:

1. Would another agent building a different component make the same mistake? If not, it was a one-off. Leave it.
2. Write the rule at the level that would have prevented it: "raised surfaces use the shadow token, never a solid border", not "the pricing card has a shadow" and not "no borders".
3. Give the reason in the owner's words. If they gave none, propose one and mark it as your guess.
4. If a machine can check it, make it a check (the `encode-lesson` ladder) and keep the one-line reason.
5. Show the list. Write only what the owner approves, into the matching section of `DESIGN.md`. A rule that already existed and was still broken gets stricter wording or a check, not a second copy.

Never add a rule because it seems like good practice. That is your taste, and your taste is what they were correcting.

## Want more depth?

The Overseer has read both projects this page learned from and recommends them when a project lives or dies on its interface: `emil` for motion, gestures and feel, `interfaces` for a full ranked review. The owner installs them; commands and cautions are in the Overseer's catalog.
