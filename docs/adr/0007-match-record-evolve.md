# 0007. Match from a directory, record every run, prove a redesign

Status: accepted (v1.6.0)

## Context
The Overseer had a catalog of good skills, agents and plugins, but which of them reached a project depended on what the model remembered to look up. Running it a second time gave a resume or a repeat, not an improvement. And redesigning an existing site had no path of its own, although it is the most common design request and the easiest one to get wrong.

## Decision
- **A machine-readable directory.** `capabilities.json` says what exists, which signals call for it, what it needs first and what overlaps it. `kit.py` matches it against the scan and explains every pick. The model still judges; it no longer has to remember.
- **An append-only run ledger.** `runs.py` stores what was measured, decided and done. The next run compares, checks whether accepted changes moved the number they were meant to move, and picks one focus. A declined suggestion needs a reason and returns only when a new signal appears.
- **A revamp asks one question** (keep the direction, something new, or upgrade) and the answer is checked: `design_read.py compare` tests the result against the choice, and `ui_check.py removed` looks for accessibility that was deleted on the way.
- **Flows and loops are offered by shape of work,** with a stop condition a command can decide. "Until it looks good" is not a loop.

This puts existing principles to work: subtract before you add (one pick per group, and things leave the kit), and prove it works (numbers and comparisons, not claims).

## Consequences
- Adding a capability means a directory entry with its signals. `kit.py check` and a test keep every entry resolvable.
- A watched number is a link, not proof of cause. The skill text says to read what happened before crediting a change.
- `design_read.py` reads source patterns. Styles computed at run time need `read_page.js` in a browser, and neither can judge whether the result is beautiful. That stays with the owner.
- Rejected: bundling the two new design projects (stale forks, forty more skills in every session), installing plugins automatically, and letting the Overseer rewrite its own installed files. It evolves the project's kit and the owner's playbook; the plugin itself evolves through releases.
