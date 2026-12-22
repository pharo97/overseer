---
name: revamp
description: "Revamp an existing site or app: records the design it really has, reviews the look and the flow, then asks the owner to choose between keeping the current direction and palette, going somewhere new, or simply upgrading what is there. Builds page by page and proves the choice was honoured (colours, fonts, pages, accessibility) with before and after records. Use when someone says revamp, rvamp, redesign, refresh, modernise, make my site look better, it looks dated, or upgrade my UI, and there is already something built."
argument-hint: "[site folder or URL] [keep | new | upgrade]"
---

<!-- Refine or redesign, never both: pbakaus/impeccable (Apache-2.0). Reading a rendered system, reviewing across disciplines, removed signals: jakubkrehel/skills (MIT). Taste and motion bar: emilkowalski/skills (MIT). Rewritten; no text or code copied. design_read.py and read_page.js are original. -->

# Revamp

Somebody already has a site. It has visitors, links, search rankings, words that took effort and a look someone chose. A revamp goes wrong in two ways: it paints over the same confusing flow, or it throws away things nobody meant to lose. So record first, ask once, build in small pieces, and prove what was kept.

```bash
READ="python3 -I ${CLAUDE_PLUGIN_ROOT}/skills/revamp/scripts/design_read.py"
```

## 1. Record what is there

Nothing changes in this step.

- **Safety net:** under git with a clean tree. If it is not, offer a commit named "Before the revamp" and wait for a yes.
- **Design:** `$READ read <site folder> --map .overseer/project-map.json --json team/revamp/before.json` (leave out `--map` when there is no project map).
- **Look:** screenshots of every page template at 390 and 1440 wide, in `team/revamp/before/`. For a site where the source says little (page builders, CSS built at run time), run [scripts/read_page.js](scripts/read_page.js) in the browser on each page and keep those records instead.
- **Only a live URL, no source?** Say so now. You can still review it, choose a direction and write `DESIGN.md` and page specs, but building needs the source, access to their site builder (they sign in), or a decision to rebuild. Ask which.
- **Must not break:** page addresses, forms and where they send, analytics tags, titles and descriptions, structured data, sign-in, checkout, and any page that brings in most of the visitors. Ask the owner which page matters most if the files do not say.

Write `team/revamp/BEFORE.md`: the real palette, fonts, sizes and near-duplicates, the pages, and the must-not-break list. Short, in plain words.

## 2. Review the look and the flow, separately

Two read-only passes, in parallel when agents are available. A prettier page with the same dead ends is not a revamp.

**Look:** `ui-floor` audit (`ui_check.py scan`, then the five areas scored 0 to 4) and a `ui-craft` review on the rendered pages. Say what already works. That list matters as much as the faults.

**Flow:** walk the site as its main visitor, on a phone, and write down each step to the thing they came for.

| Ask of every page | A problem looks like |
|---|---|
| In five seconds, is it clear what this is and who it is for? | A slogan that fits any company |
| What is the one next step? | Three equal buttons, or none |
| How many steps to the goal, and which could go? | Fields nobody needs yet, a page that only links onward |
| Where do people get stuck or lost? | Dead ends, menus named after departments, errors with no way out |
| Is anything promised with no proof, or proof buried? | Claims up top, real evidence at the bottom |
| Does it work one-handed and on a slow connection? | Tiny targets, a jump just as they tap |

Do not guess at visitor behaviour. If they have analytics, ask for the top pages and where people leave. Otherwise mark it as your reading.

## 3. Ask the one question that decides everything

Show them the current look in one paragraph, the three things that hold the site back most, and what is worth keeping. Then ask with AskUserQuestion, recommendation first and chosen from the review:

> **What should we do with the design you have?**
> - **Keep my direction and colours.** Same palette, fonts and personality. New layouts and a better flow.
> - **Make something new.** A fresh direction. I show you two or three to pick from. Your content and pages stay.
> - **Simply upgrade what is there.** Same look, same flow. Sharper type, spacing, motion, phone layout, speed and accessibility.

How to recommend:

| What you found | Recommend |
|---|---|
| The brand is recognised, or the palette is coherent, but people get lost | Keep |
| The look is generic or fights the product, or the business has changed | New |
| It works and converts, and it is just rough or dated in the details | Upgrade |

In the same round, ask what must not change, and one site they like the feel of (optional). If they already said which one they want, do not ask again. Never blend the choices: polishing a look you are about to replace wastes their money.

## 4. Direction

| Choice | `DESIGN.md` | Freedom |
|---|---|---|
| **Keep** | Written from `before.json`: the colours and fonts really in use, near-duplicates merged with the owner's OK, given role names | Layout, hierarchy, flow, components, motion, copy structure. Not the palette or the fonts |
| **New** | `design-direction` in redesign mode: two or three directions, one real page of each shown side by side when it is cheap (`ui-craft` variants) | Everything visual. The product truth, the content and the page addresses stay |
| **Upgrade** | Written from `before.json`, as found | The quality of what is there. Not the layout idea, not the flow, not the identity |

An existing `DESIGN.md` is changed only through a diff the owner approves. Copy changes are proposed, never slipped in: it is their voice. No invented numbers, logos or testimonials, whatever the layout seems to want.

## 5. Plan and build

Order the work so the site is shippable after every card:

1. **Foundations:** tokens with role names, type scale, spacing. In Keep and Upgrade this card should change almost nothing you can see. That is how you know it is right.
2. **Shared parts:** header, footer, buttons, fields, cards.
3. **The page that matters most,** end to end, then stop and show the owner before touching the rest. This is the cheapest moment to be wrong.
4. **The other templates,** one per card.
5. **Clean up:** delete the old styles and unused components. A revamp that leaves both systems in place has made the site worse to maintain.

Before the first card, copy `design_read.py` and `ui_check.py` into `team/tools/` and commit, so the checks stay the same throughout. Build each card with the `card` workflow and `ui-craft`. Its acceptance command is the floor check on the files it touched plus the project's own tests. Run the whole thing as `flow.py start revamp --var choice=<keep|new|upgrade> --var site=<folder> --var base=<commit before the revamp>`, so it survives a closed laptop.

The floor check may already have been failing on the old site. A card has to clear the files it touches, not the whole site. The final proof covers all of it.

## 6. Prove it

```bash
$READ read <site folder> --map .overseer/project-map.json --json team/revamp/after.json
$READ compare team/revamp/before.json team/revamp/after.json --choice <keep|upgrade|new> --approved team/revamp/APPROVED.txt
python3 -I team/tools/ui_check.py scan <site folder>
python3 -I team/tools/ui_check.py removed --base <commit before the revamp> --approved team/revamp/APPROVED.txt <site folder>
```

(Refresh the project map before the second read.)

- `compare` fails when Keep or Upgrade gained a colour or font, when New still carries the old ones, or when a page vanished.
- `removed` lists focus styles, labels, alt text and reduced-motion fallbacks that were deleted with nothing in their place. Read each one.
- **Exceptions belong to the owner.** One line each in `team/revamp/APPROVED.txt`, with the reason: `allow #0f766e: owner asked for a success colour`, `moved /pricing.html=/plans.html: merged, redirect tested`, `accept landmark: the footer list became a paragraph`. A line without a reason is refused. Never edit `before.json`.
- Take the same screenshots at the same widths and put them side by side with the before set. Click the main journey through on a phone width: forms still send (to a test address), links resolve, titles and analytics tags are still there.
- Say what was not checked. Real phones, real traffic and conversion are not something you can verify here.

## 7. Hand over

One screen: before and after side by side, what changed in the look, what changed in the flow, what stayed on purpose, the audit scores before and after, what is not verified, and the one thing to watch in their analytics over the next two weeks. Publishing is their decision.

Offer `ui-craft learn` for the corrections they made on the way, so the next change starts from their taste. Then close the run in the Overseer's ledger (`runs.py close --mode revamp`), so a later `/overseer` or `/overseer revamp` starts from this result instead of from zero.
