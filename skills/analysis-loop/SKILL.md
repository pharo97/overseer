---
name: analysis-loop
description: "Answer a business or research question with data the way a careful senior analyst would: pin the question and the decision it feeds, define the metric, grain, population and window, query, run sanity checks, state the answer with its confidence and caveats, and hand a judge a script that recomputes the headline number. The analyst never grades their own numbers. Use for any analysis card in Overseer Mode, when someone asks why a metric moved, whether a change worked, how big a segment is, or for a report or dashboard number people will act on."
argument-hint: "<question>"
---

# Analysis loop

An analysis card is a question, not a feature. It is done when the answer is right, reproducible, and honest about what it does not know. That is decided by a script and a judge, not by how convincing the write-up reads.

## 1. Pin the question

Write `team/analyses/<ID>-<slug>.md` from the template below, before touching data:
- **Question** in one sentence, and the **decision** it feeds ("keep or roll back the new checkout"). No decision, no analysis: ask the owner what will change depending on the answer.
- **Definitions**: the metric's exact formula, the grain (one row per what), the population (who is in, who is out, and why), the time window and time zone, and the comparison (before and after, A and B, against target).
- **What would change your mind**: the result that would mean "no", written before you look.

If the definitions are not obvious, offer the owner two or three and recommend one. Changing a definition after seeing results is a new analysis, logged as such.

## 2. Find the data

Use `team/PROJECT-MAP.md` (dbt models, sources, notebooks) and the project's semantic layer or metric definitions if it has them: a metric already defined in dbt or the BI tool beats a new formula. Prefer modelled tables (marts) over raw sources. Note each table's freshness and owner. Unknown columns: profile them (`data_check.py profile` on a sample export, or `count`, `count(distinct)`, null rates), never guess.

## 3. Query

- Write SQL or code in a file under `analyses/` or `notebooks/`, not only in chat, so it can be rerun.
- Estimate cost first on metered warehouses (`--dry_run`, `EXPLAIN`); filter partitions; `LIMIT` while exploring.
- Build it in steps and check row counts at every join and filter (the `data-checks` skill).
- Aggregate before showing anything. No raw rows about people in chat, reports or commits.

## 4. Sanity checks

Run the analysis checks from `data-checks`: grain, fan-out, filters, nulls, reconciliation to a trusted total, time window, denominator, mix, survivorship. Record each as pass, fail with the fix, or **not checked** with the reason.

## 5. Answer

```markdown
## Answer
<one or two sentences: the answer to the question, with the number and its unit>
**Confidence:** high | medium | low, because <the strongest evidence and the biggest doubt>
**So:** <what this means for the decision, in the owner's words>

## How we know
- Definitions: <metric, grain, population, window>
- Data: <tables and their freshness>
- Checks: <pass / fail fixed / not checked, one line each>

## Caveats
- <what could make this wrong, and how much it would matter>

## Reproduce
`<command that reruns it>` · acceptance: `tests/accept/<ID>.sh`
```

Rules for the answer: lead with it; one number, not ten; say "we cannot tell from this data" when that is the truth. Correlation is described as correlation. A difference without its uncertainty (a confidence interval, a test, or at least the sample sizes) is not a finding. Charts follow the project's charting conventions and label units and time zones.

## 6. Acceptance and judge

The acceptance script (the `directive` skill) recomputes the headline number from the saved query and asserts it:

```bash
python3 -I team/tools/data_check.py assert /tmp/answer.csv --expect 'conversion_rate=0.0342' --tolerance 0.001
```

It also runs `nb_check.py` on any notebook in the card. The `judge` then checks what a script cannot: the definitions match the question, the sanity checks were really run, the caveats are honest, and the answer follows from the numbers. It fails a confident answer to a different question.

## 7. Log and keep

Task log entry with the answer in one line. Definitions that will be reused (a metric, a segment) go into the project's metric layer or `team/knowledge/metrics.md`, so the next analysis starts from them instead of inventing a new formula.

## Template: `team/analyses/<ID>-<slug>.md`

```markdown
# <ID> <question>
- Decision it feeds: 
- Owner: 
## Definitions
- Metric: 
- Grain: 
- Population: 
- Window and time zone: 
- Comparison: 
- Would change my mind: 
## Data
## Checks
## Answer
```
