# The kit and the run ledger

How the Overseer decides what to bring to a project, and how each run builds on the last.

## The kit

`kit.py match .` reads `.overseer/scan.json` and prints what fits. Every entry says why it matched. Status words:

| Status | Meaning | What you do |
|---|---|---|
| (none) | New and worth proposing | Judge it, then put it in the plan or leave it out |
| `installed`, `in place` | Already there | Use it. Do not propose it |
| `not yet` | Fits, but something must exist first | Say what comes first. Do not set it up early |
| `accepted`, `applied` | The owner said yes; done or still to do | Finish it, or carry on |
| `reconsider` | Declined before, and a new signal appeared | Ask once, and say what changed |
| `alternative` | Overlaps a better fit | Mention only if the owner dislikes the pick |
| `declined`, `later`, `removed` | Not now | Stay quiet |

The match is a starting point, not a verdict. Drop what this owner will not use, and add what the files cannot show. Add their answers with `--need` (`kit.py needs` lists the tags); they are remembered for later runs. A kit of six things that get used beats twenty that do not.

**Bundle items are already here**: load the skill when its stage comes. **Project tools** are copied to `team/tools/` at setup. **Agents** are forged. **Upstream plugins belong to other people**: show the install command, the caution and the vetting record, and let the owner install. When one is installed, use it for the stage it serves, and keep the Overseer's own checks as the gate.

**Nothing fits?** A need the directory does not cover goes to `scout`, which finds and vets a candidate. A vetted find is recorded in `team/knowledge/toolbox.md`, and offered to the owner's playbook through `grow` when it would help other projects.

## A flow, a loop, or neither

Suggest one only when the work has that shape. Most single tasks need neither, and saying so is useful advice.

| The work | Bring | Example |
|---|---|---|
| One thing, once | Just do it, then check it | A bug fix, a new field |
| Several roles in order, with a check or an approval between them | An **agentic flow** (`workflow`) | Build, clean, judge. Record, review, choose, build, prove |
| Independent questions that only read | **Parallel agents**, then one summary | Four audits at once; three things to research |
| The same small fix many times, and one command says when it is over | A **loop** (`seer-loop`) | UI floor findings to zero, type errors to zero |
| Many different cards of one shape | The **build loop** (`build-loop`) | A phase of cards |
| The same chore every week | A saved project flow, and a schedule only if the owner wants one | Release notes, dependency check |

A loop must pass all four, out loud: the task repeats in one shape; one command decides success; there is a cap; the agent can run the command. If one fails, say which, and what would make it fit ("there are no tests yet, so nothing could tell the loop to stop"). A loop whose exit is an opinion ("until it looks good") is refused: offer variants and an owner choice instead.

**Design a new flow** when the project has a process of its own. Write it from the work, not from a template:

1. List the steps the owner or the agents really do, in order, and who does each.
2. Give every step something that proves it: a command, or a file that must exist. No proof means it is an owner gate or it is not a step.
3. Whoever judges a step never did it. Send failures back to the step that can fix them, with a retry cap.
4. Put owner gates where a mistake costs money, trust or time, and nowhere else.
5. Save it as `team/workflows/<name>.json`, run `flow.py validate <name>`, and show the owner `flow.py graph <name>`.
6. Run it by hand once before relying on it.

## The ledger

`team/evolution.jsonl` holds one line per run and one per decision. It is append-only and committed. `team/EVOLUTION.md` is the readable page made from it. Never edit past lines: they are how the next run knows what happened.

```bash
RUNS="python3 -I ${CLAUDE_PLUGIN_ROOT}/skills/overseer/scripts/runs.py"
$RUNS open .                                  # compare with the last run; changes nothing
$RUNS decide loop-ui-floor accepted --watch ui_floor
$RUNS decide up-impeccable declined --reason "No hooks on every edit, thanks"
$RUNS decide loop-ui-floor applied            # once it is really in place
$RUNS close . --did "Floor cleared on the marketing pages" --grade Code=B --focus "First tests on checkout"
```

- **`--watch`** ties a change to a number the scan measures, such as `ui_floor`, `test_files`, `type_escapes`, `security_flags` or `files_over_1000_lines`. The number is stored when the owner says yes, and the next run says whether it moved. It is evidence of a link, not proof: other work moved the number too, so read what happened before crediting or blaming the change.
- **Reasons** for a no are the owner's words, in a line. They keep the next run from asking again. Keep private details out: this file is committed.
- **Rescan and rematch before `close`,** or the run is recorded with the numbers it started with.

## The ladder

| Level | True when |
|---|---|
| 1 Safe | Under git, no security flags |
| 2 Steady | An instruction file, tests, and a linter or CI |
| 3 Planned | A build plan, phases, and a task log in use |
| 4 Checked | A written loop, a judge's report, every loop capped, no UI floor findings |
| 5 Evolving | Two recorded runs, and a retro or an agent eval |

It is a compass for picking the next improvement, not a grade to show off. A weekend project is fine at 2. Do not push someone up the ladder for its own sake; say what the next rung would buy them.
