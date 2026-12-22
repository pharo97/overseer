# Overseer Mode playbook

The detail behind the stages in the skill.

## Situations

### Idea (empty folder, or only notes)
- Stage 2 matters most. Turn the idea into one sentence, a target user, and the single action that proves version one works.
- Pick a boring, well-supported stack unless they already chose one. Web app default: Next.js, TypeScript, Tailwind, a managed Postgres (Supabase or Neon), managed auth, Vercel. Explain each choice in one line.
- Phase 0 scaffolds the project and a "hello world" they can open. Phase 1 is the smallest version of the core action, end to end.

### Download (someone else's repo)
- Before anything runs: a safety read. Check install scripts (`postinstall`, `prepare`), shell scripts, hooks in `.claude/`, unknown binaries, and dependencies with typos of popular names. Report anything odd; run nothing until it is cleared.
- Explore agent: what it does, how to run it, how it is structured, what state it is in (tests passing? last commit?).
- Ask what they want from it: use as is, adapt it, or learn from it. The plan is about their goal, not the original author's.
- Check the license before they ship anything built on it.

### Half-built (their own code, no structure)
- Stabilize first. Phase 0 is: git with a safety commit, the app runs, secrets out of the code and gitignored, a smoke test for the core action, lint and typecheck wired. No new features until it is stable.
- `bless` findings feed the plan: the worst slop, missing tests and risky settings become Phase 0 or Phase 1 cards.
- Do not rewrite what works. Small, verified steps.

### Revamp (a working site or app that should look or work better)
- The `revamp` skill runs this. Record the current design before anyone has an opinion about it.
- One question decides the rest: keep the direction and colours, make something new, or simply upgrade what is there. Never mix them.
- Look and flow are reviewed separately. A prettier page with the same dead ends is not a revamp.
- Page addresses, forms, analytics and sign-in must survive. The proof is a comparison, not a promise.
- A half-built app that also looks rough is Half-built first: stabilise, then revamp.

### Data (pipelines, dbt, notebooks, analyses)
Combines with any situation above. Data work is mostly questions and contracts, not features.
- **Safety first.** Find out which target is dev and which is production before anything runs. Agents only ever use dev or CI targets; production runs, full refreshes, backfills, deletes and overwrites go to the owner (the guard hook asks). Never read `profiles.yml`, `.env` or key files.
- **Map before you touch.** The project map lists dbt models by layer, sources, tests, DAGs and notebooks. Recon traces lineage and finds the models with no tests on their grain and the numbers nobody can reproduce.
- **Phase 0 for an existing data project:** the project builds and tests on dev; every mart has `unique` and `not_null` on its grain; notebooks pass `nb_check.py`; a `team/knowledge/metrics.md` names the key metrics and where each is defined. No new models until that holds.
- **Phases for analysis work** end in an answer the owner can act on (a readout, a dashboard number, a decision memo), not in code. One question per card.
- **Phases for pipeline work** end in a table someone downstream can trust: tested, reconciled, documented, with freshness checks.
- **Forge:** `data-engineer` for pipelines and models, `data-analyst` for questions and reports; `database-architect` only for an application database.
- **Cost and privacy** are owner decisions: metered warehouses get a budget in the brief, and personal data stays aggregated everywhere outside the warehouse.

### Structured (already has a plan pack)
- Read `team/` and resume. Check that the task log matches the code (`git log`). Fix drift before building.
- Nothing open? Run the Evolve pass from the skill: compare with the last run, settle what helped, pick one focus.

## Question bank (pick what the files do not answer)

Use AskUserQuestion. Put your recommendation first and label it "(Recommended)".

| Topic | Question | Options |
|---|---|---|
| Goal | What are you building, in one sentence? | free text via Other; offer two guesses from the files |
| User | Who is it for first? | just me; friends or a small group; paying customers; my team at work |
| Version one | What would make you say "it works"? | two or three concrete outcomes drawn from the goal |
| Autonomy | How hands-on do you want to be? | Autopilot (Recommended); Guided; Teach me |
| Money | Monthly budget for services? | free tiers only (Recommended for a first version); up to about $25; whatever it needs, ask me each time |
| Deadline | When do you want version one? | no rush; within a week; within a month; a specific date |
| Accounts | Which do you already have? (multi-select) | GitHub; Vercel; Supabase; Stripe; Apple or Google developer |
| Platform | Where should people use it? | web browser (Recommended); phone app; desktop; game |
| Data: environments (data only) | Where does the data live, and is there a safe place to try things? | a dev target or schema separate from production (Recommended); only production, so read-only queries; local files or DuckDB only |
| Data: audience (data only) | Who uses the numbers, and for what? | me, to decide something; my team, in a recurring report or dashboard; customers or finance, so it must be exact |
| Data: sensitivity (data only) | Does the data include personal information (names, emails, payments, health)? | yes, keep it aggregated outside the warehouse (Recommended if unsure); no, it is business or public data |
| Look and feel (UI only) | How should it look and feel? | propose two or three directions for me to pick (Recommended); I have a site I want it to feel like; I have a brand or design system already |
| Revamp (existing site only) | What should we do with the design you have? | keep my direction and colours, better layout and flow; make something new; simply upgrade what is there. Recommend the one the review supports |

Never ask more than eight questions in total before showing a plan. Assume and say so for the rest.

## Recon dispatch

Brief each agent with the goal in one sentence, the files to read, and what to return. Examples:
- `overseer` auditor: "Audit area: agents and skills. Scan output: `.overseer/scan.json`. Return findings with evidence, a suggested grade, and knowledge gaps."
- Explore: "Map this codebase for someone who will adapt it to <goal>: entry points, data model, how to run it, test status, what is unfinished."
- `researcher`: "Question: <what the project must know>. Feeds decision: <which>. Write `team/knowledge/<topic>.md` with sources."

## Phase design

- Each phase ends in something the owner can see and try.
- Three to eight cards per phase. A card is one owner, one directive, one acceptance command, about one sitting of work.
- Risky things early (the external API nobody has tested, the payment flow), polish late.
- Mark each card's weight (Full, Normal, Light) per the `build-loop` skill. Auth, money, personal data and anything showing prices are Full.

## Founder briefing

Used for `/overseer status`, at every phase gate, and when stopping for the session.

```
## Where we are
Phase <n> of <total>: <name>. <done>/<total> cards done. <one-line health: on track / blocked / waiting on you>

## Done since last time
- <outcome in plain words> (verified by <how>)

## Next
- <the next one to three things>

## Need from you
- <decision, account, key or approval>, or "Nothing. I can keep going."

## Watch out
- <risk in one line>, or nothing
```

## Session hygiene

- Every session ends with `team/OVERSEER.md` updated and a task log entry, so the next one resumes cleanly.
- Long autopilot runs: stop after eight cards or the phase gate, whichever comes first, and give the briefing.
- If the owner asks for something unrelated mid-build, do it, log it, then return to the card.
