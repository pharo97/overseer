# Details

Starting values for a project that has none of its own. Tokens and conventions in the project win.

## Surfaces

- **Nested corners:** outer radius = inner radius + the padding between them. The same radius on both looks pinched. Past about 24 px of padding, treat them as separate.
- **Depth is a shadow, structure is a border.** Raised things (cards, menus, dialogs) separate with layered, transparent shadows. Dividers, table cells, selected states and form fields keep real borders. Under a shadow-only edge add `border: 1px solid transparent`, so high-contrast mode still draws one.
- **Dark mode:** shadows vanish, so raised surfaces get a faint light ring or a lighter fill.
- **Photos** get a one-pixel inner outline at 10% black (10% white in dark mode), never a tinted one.
- **Optical centring:** a play triangle moves toward its point; a button loses about 2 px of padding on its icon side.
- **Icons:** one set per product, `currentColor`, stroke matched to the text beside it, filled only for the active state.

## Type

- Three sizes that differ clearly beat seven that nearly match. Two families, few weights. Nothing lighter than 400 under 18 px.
- Line height without a unit: about 1.1 for display, 1.2 to 1.3 for headings, 1.5 to 1.6 for body, and at least 1.4 for anything that wraps to three lines.
- Large headings tighten a little (`-0.01em` to `-0.02em`). Small capitals open up. Body stays at 0.
- Long text stops at 60 to 75 characters per line.
- `text-wrap: balance` on headings, `pretty` on paragraphs.
- `font-variant-numeric: tabular-nums` on prices, timers, counters and number columns.
- Inputs are at least 16 px on phones, or iOS zooms the page.

## Colour

- Components use role names (`text-secondary`, `accent-solid`), never a hue name. Role names point at the palette, and that is what makes a revamp cheap.
- One neutral ramp, one accent ramp, and only the status colours the product shows.
- One colour, one meaning. A danger red that is also the brand accent confuses both.
- One filled button per view. The rest stay quiet.
- Measure contrast against what is really behind the text, including tints and photos. Report a failing pair to the owner before changing a brand colour.

## Layout

- Group with space first, a background second, a line last. The gap between groups is at least twice the gap inside one.
- Few alignment edges, and everything sits on one of them.
- What people came for is near the top and the leading edge. Reading order matches source order.
- Breakpoints go where the content stops fitting, not at device names. Reusable components respond to their container.
- Off-screen or collapsed content needs a visible hint. Cut-off text needs a way to read the rest that a keyboard can reach.
- `100dvh`, not `100vh`, for full-height panes on phones. Sticky headers need `scroll-padding-top`. Overlays that scroll need `overscroll-behavior: contain`.

## Nothing jumps

Watch the page load once on a throttled connection with an empty cache, at phone and desktop width. Content that moves without the person asking is a bug even when each part is right.

Fix the cause: dimensions on media, a skeleton the size of the real content, a fallback font with matched metrics, reserved room for messages and counts. Hiding or fading in the page only makes the jump slower.

## Copy

- Buttons start with a verb and name the thing: "Delete project", "Send invite". Not "OK", "Yes" or "Submit".
- An error says what to do next, beside the field: "Choose a password with at least 8 characters". No "oops", no blame.
- An empty screen says what belongs there and gives one way to start. An empty search names the search and offers to clear it.
- Offer undo when an action can be undone. Confirm only when it cannot, and put the action and the count in the question.
- A switch describes what happens when it is on.
- One name per thing everywhere. Links make sense read alone, so never "click here".
- Whole sentences with placeholders and real plural rules, never glued-together fragments.

## What you see, why, and the fix

| You see | Usual cause | Fix |
|---|---|---|
| An avatar squashed into an oval | It is allowed to shrink | `flex-shrink: 0` |
| Long text pushes the button out of the card | The text column will not go below its content | `min-width: 0`, or `minmax(0, 1fr)` in a grid |
| An email or link runs past the edge | Nowhere to break | `overflow-wrap: anywhere` |
| A badge on two lines | It wraps before its neighbour gives way | `white-space: nowrap; flex-shrink: 0` |
| Numbers wobble as they change | Proportional digits | `tabular-nums` |
| "1 members" | A hard-coded plural | `Intl.PluralRules` |
| A translated label spills out | A fixed width | `min-width` and padding |
| Content cut at the bottom of a phone | `100vh` | `100dvh` and safe-area padding |
| A button stays highlighted after a tap | Hover on a touch screen | `@media (hover: hover)` |
| A long list stutters | Every row is rendered | Show fewer, page, or virtualise |

## Before hand-building

Dialogs, menus, selects, comboboxes, toasts, drawers, one-time-code fields, drag and drop, long lists and charts are solved, and the hard part (focus, keyboard, screen readers, touch) is invisible in a demo. Use what the project already has. If it has nothing, use `scout` to recommend one maintained library and say why. Hand-build only the simple things.
