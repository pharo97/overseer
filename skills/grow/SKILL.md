---
name: grow
description: "Make the Overseer and the project team better over time. Runs a retro from the task log, judge reports and blocked cards; turns each lesson into the strongest fix (a rule, test, hook, agent upgrade, new agent or new tool); and, with the owner's OK, saves lessons and agent templates that generalize to a personal Overseer playbook in ~/.claude/overseer/ so every future project starts smarter. Use at every phase gate, after a blocked card, at the end of a project, or when someone says grow, learn, retro, or what did we learn."
argument-hint: "[retro | promote | feedback]"
---

# Grow

The Overseer gets better the same way a senior team does: it notices what went wrong, fixes the cause where it lives, and carries the lesson to the next project.

## Three levels

| Level | Where it lands | Who approves |
|---|---|---|
| This project | rules, tests, hooks, agent files, `team/` docs | the owner, through the boost or card flow |
| Every future project | `~/.claude/overseer/playbook.md` and `~/.claude/overseer/templates/agents/` | the owner, each time, before anything is written outside the project |
| The Overseer itself | `.overseer/overseer-feedback.md`, a draft the owner may share upstream | the owner sends it, never you |

## 1. Retro (`retro`, and automatically at each phase gate)

Read since the last retro:
- `team/TASK_LOG.md`: blocked and partial entries, retries, surprises.
- `team/reports/*-judge.md`: what failed and why.
- Owner corrections: times they said "no, do it this way", changed a decision, or rejected output.
- `team/knowledge/toolbox.md` and research files added this phase.
- What went well and should keep happening.

Write `team/reports/retro-<phase>.md`:

```markdown
# Retro <phase> · YYYY-MM-DD

## Kept working
- <practice> (evidence)

## Went wrong
| What happened | Root cause | Times | Fix | Rung |

## Lessons
- L1 <one-line lesson> · scope: project | general · tags: <stack, domain>
```

Count it as a pattern only when it happened at least twice, or once with serious cost.

## 2. Fix where it lives

Route every lesson to the strongest place it can live (the `encode-lesson` ladder: type, constraint, lint, test, hook, helper, rule file, instruction line):
- An agent keeps making the same mistake: turn the mistake into a regression eval case, then edit that agent's decision framework or must-not list and keep the edit only if `agent-eval compare` says IMPROVED. Show the diff and the verdict.
- No one owns a problem that keeps appearing: forge a new agent (`/overseer forge`).
- A missing fact caused it: `research`, then point the agents at the knowledge file.
- A tool would have prevented it: `scout`.
- The plan was wrong: update `team/PHASES.md` or the brief, and tell the owner.

## 3. Promote (`promote`): carry it to every future project

A lesson is general when it would help a different project with the same stack or domain. Before proposing it:
- Strip project names, people, customer data, URLs, keys and anything private. Write it as a rule anyone could use.
- Tag it with the stack or domain so the Overseer only loads it where it applies.

Show the owner the exact entries and ask before writing to `~/.claude/overseer/`. Playbook format:

```markdown
# Overseer playbook

## <tag, e.g. supabase>
- <rule in one line>. Why: <one line>. Seen: <n> projects · last YYYY-MM
```

Upkeep:
- Seen again: bump the count and date instead of adding a duplicate.
- Contradicted by a later project: rewrite or remove it, and say so.
- Keep it under about 150 lines. Merge similar rules; drop rules unused for a year.

Agent templates that proved themselves (a forged agent the project relied on, or a role the bundle does not have) can be generalized and saved to `~/.claude/overseer/templates/agents/<name>.md` with the project specifics replaced by `{{...}}` placeholders. Forge prefers these over the bundle's templates.

## 4. Feedback (`feedback`): improve the Overseer itself

When the Overseer's own defaults let the project down (a missing template, a playbook gap, a check that should exist), write a short proposal to `.overseer/overseer-feedback.md`: what happened, what the Overseer should do instead, and a suggested change. Tell the owner they can share it with the Overseer repo. Never open issues or send anything yourself.

## Rules

- Lessons need evidence: a log entry, a judge report, an owner correction.
- Nothing leaves the project folder without the owner's OK, and nothing private ever goes into the playbook.
- Learning never weakens safety: a lesson can add a check, never remove a hard stop.
