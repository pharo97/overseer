# Bless: audit and grade

`/overseer bless` judges a setup without taking over. Read-only until the owner approves boosts.

1. **Scan.** Run the scanner (see the skill). Add `--user` to include `~/.claude` agents, skills, hooks and plugins, but ask first: it reads the owner's personal setup. Plugin state the scanner cannot see: ask the owner to paste `claude plugin list`.
2. **Inspect.** Work through [audit-checklist.md](audit-checklist.md). On a big project, dispatch `overseer` auditors in parallel, one per area: instruction surface and agents; skills, plugins and hooks; code quality; project memory and loops.
3. **Gaps.** The `research` skill's gaps mode. Research the top three with `researcher` agents, or list them when web tools are missing.
4. **Grade.** [scorecard.md](scorecard.md). Every grade cites evidence; otherwise "not checked".
5. **Compare.** `runs.py open` when `team/evolution.jsonl` exists: show each grade beside last time's and name what moved.
6. **Report.** `.overseer/report.md` from [report-template.md](report-template.md). In chat: the blessing tier and the three things that matter most.
7. **Boost plan.** Numbered items from [boost-playbook.md](boost-playbook.md), grouped Safe now, Needs a look, Owner only. Ask which to apply.
8. **Boost.** Apply approved items one at a time, verify each, tick it in the report. Finish with a "What changed" list.

Offer Overseer Mode at the end if the project has no plan or structure.
