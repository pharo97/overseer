# Motion

The project's own curves, durations and motion library win. These values are for when it has none.

## 1. Should it move at all?

How often a person sees it decides, before taste does.

| Seen | Then |
|---|---|
| Constantly, or triggered from the keyboard (command menu, shortcuts, row hover, tab content) | Instant. At most a quick colour or opacity change |
| Many times a day (menus, toggles) | Barely: fast, small, and closing may animate while opening does not |
| Now and then (dialogs, drawers, toasts) | Normal, with the values below |
| Once or rarely (first load of a landing page, a success moment) | This is where character belongs |

Then say what it is for in one phrase: where something came from, that a press registered, that a state changed, or softening a jump. "It looks nice" on something seen all day is a reason to remove it. Sections fading in on every scroll is decoration, and `ui-floor` already flags it.

Motion is never the only signal. Leave a colour, icon or label behind for people who see no motion.

## 2. Curve

| What happens | Curve |
|---|---|
| Something appears or leaves | Ease-out, strong: `cubic-bezier(0.23, 1, 0.32, 1)` |
| Something already on screen moves or changes shape | Ease-in-out: `cubic-bezier(0.77, 0, 0.175, 1)` |
| Colour or hover | `ease` |
| Endless motion (spinner, progress) | `linear` |
| Something a finger drags or throws, or a sheet | A spring that keeps the speed of the release |

Never `ease-in` for interface motion: it is slowest at the moment people are watching. Springs do not bounce by default. A small bounce (0.1 to 0.2) is for thrown objects and playful products, and `DESIGN.md` says so.

Put the curves and durations in tokens once. Five almost-equal curves in five files is one finding.

## 3. Duration

| Element | Enter | Leave |
|---|---|---|
| Press feedback | 100 to 160 ms | same |
| Tooltip, small popover | 125 to 200 ms | shorter |
| Menu, select | 150 to 250 ms | about 150 ms |
| Dialog, drawer, sheet | 200 to 450 ms | shorter than enter |

Ordinary interface motion stays under 300 ms. Bigger things may take longer. Leaving is always quicker and smaller than arriving.

## 4. Shape

- Start from almost there: scale 0.96 for small things, 0.98 for a dialog, plus opacity. Never from zero.
- A menu, popover or tooltip grows from the thing that opened it, so set `transform-origin` to that side. A centred dialog keeps the centre.
- Move only far enough to show direction: 4 to 12 px for most things. A drawer may travel its own size.
- Press feedback on buttons: `scale(0.97)`. Not on disabled ones.
- Several things arriving together: one entrance per area, 30 to 80 ms apart, and nothing waits for it before it can be clicked.
- After the first tooltip in a toolbar has opened, its neighbours open instantly.

## 5. It has to survive an impatient person

Open it, and close it halfway. Click it five times. If it jumps, restarts or ignores the click, fix that before any easing.

- State changes use CSS transitions or springs, which turn around mid-way. Keyframes restart from the beginning, so keep them for things that run once.
- Never block clicks until an animation ends.
- `@starting-style` gives an entrance without JavaScript. Skip the entrance for things that are simply there on first load.

## 6. It has to stay smooth

- Animate `transform` and `opacity`. Height for an accordion and `clip-path` for a reveal are the accepted exceptions; waive the floor check with that reason.
- Name the properties. `transition: all` is a Floor failure.
- Blur during a transition can hide an awkward cross-fade at 2 px. Keep animated blur well under 20 px.
- Do not drive many children from one changing CSS variable on their parent, and do not set React state on every frame.
- `will-change` only on something you have seen stutter.

## 7. Reduced motion is gentler, not dead

Under `prefers-reduced-motion: reduce`, drop movement and scaling and keep short fades and colour changes. Hover motion belongs behind `@media (hover: hover) and (pointer: fine)`, because on a phone hover sticks after a tap. Anything that needs a drag also needs a plain button that does the same.

## Check it

Slow it to a tenth in the browser's animation panel and watch it once. Then use it at full speed ten times in a row: if it is annoying by the tenth, it is too long or should not be there. Gestures only count when tried on a real phone.
