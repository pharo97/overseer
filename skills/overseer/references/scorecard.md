# Scorecard

Grade each area A to F. Every grade cites evidence. An area you could not check is "not checked", never a guess.

| Area | A looks like | F looks like |
|---|---|---|
| Instructions | Lean map, commands run, one canonical file, path rules near code | None, or 800 lines of stale advice |
| Agents | Few, owned paths, seven sections, judged by someone else | Dozens of copied generic agents, overlapping, no context |
| Skills and plugins | Each used, triggers clear, no duplicates, scripts read | Hoarded, duplicated, untriggerable, unread scripts |
| Safety | Narrow permissions, hooks fail safe, secrets ignored, no injection | `Bash(*)`, bypass mode, `.env` committed |
| Loops | Capped, machine-checked exit, independent judge, owner gate | Uncapped Stop hook that grades itself |
| Memory | Plan, decisions, task log, diagrams, knowledge with sources | Nothing written down; the chat is the spec |
| Code | Typed, tested, linted, small files, no slop | Type escapes everywhere, no tests, 3,000-line files |
| Knowledge | Dependencies researched and cited | Guessing at an API's limits in production |

Weights: Safety and Code count double. Overall grade = weighted average, rounded down if any area is F.

## Blessing tiers

| Overall | Tier | Says |
|---|---|---|
| A | **Blessed** | "The Overseer has nothing to add. Ship it." |
| B | **Anointed** | "Strong. A few boosts and you are blessed." |
| C | **Promising** | "Good bones, scattered setup. The boost plan fixes most of it." |
| D | **Wandering** | "You collected a lot and wired little of it. Let's fix that." |
| F | **Lost in the Scroll** | "No judgment, just a plan. Start with the top three." |

Use the tier name in the report headline. Keep the joke to one line; the evidence is the point.
