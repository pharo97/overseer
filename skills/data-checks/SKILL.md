---
name: data-checks
description: "Machine-decidable checks for data work: sanity checks for an analysis (grain, join fan-out, nulls, reconciliation to a known total), acceptance checks for pipelines and dbt models (uniqueness, freshness, idempotency, schema contracts, before and after diffs), notebook hygiene, and two read-only tools, data_check.py for CSV results and nb_check.py for notebooks. Use when writing the acceptance check for a data card, before trusting or sharing a number, when refactoring a model or pipeline that must not change its output, or when a notebook is about to be committed."
argument-hint: "[analysis | pipeline | notebook | diff]"
---

# Data checks

In data work, "it ran" means nothing. A query that runs can double-count, drop rows silently or answer a different question. Every data card ends in a check that exits 0 or 1, the same as code cards, and the builder never grades its own numbers.

## Two tools (read-only, standard library)

At team setup, data projects copy both into `team/tools/` so acceptance scripts and CI can run them without the plugin.

- **`data_check.py`** works on query results exported as CSV, so it fits any warehouse. Export with the warehouse's own client (`bq query --format=csv`, `snowsql -o output_format=csv -o header=true`, `duckdb -csv`, `psql` with `\copy (...) to 'out.csv' csv header`) or `df.to_csv()` in Python.
  - `diff old.csv new.csv --key id --ignore loaded_at`: exit 1 if columns, row count, keys or values changed (numbers within `--tolerance`). The refactor check.
  - `profile file.csv`: rows, empty values, distinct counts, numeric min, max and sum. Never prints text values.
  - `assert file.csv --rows 1: --unique order_id --not-null amount --expect 'sum(amount)=10432.18'`: turns a headline number or a contract into pass or fail.
- **`nb_check.py notebooks/`**: Floor findings exit 1. They are secrets in code or outputs, cells run out of order or never run, saved errors, one person's absolute paths, and passwords in connection strings. It also warns about large outputs, `!pip install`, and notebooks with no markdown at all. It names the cell and never prints the secret.

## Analysis sanity checks

Run these before a number leaves the building. Each is a query whose result decides pass or fail.

| Check | Question it answers | Typical form |
|---|---|---|
| Grain | Is there exactly one row per thing I think I am counting? | `count(*) = count(distinct key)` on the result and on each input |
| Join fan-out | Did a join multiply rows? | row count and `sum(measure)` before and after each join are equal, or differ for a reason you can name |
| Filters | Did a filter drop what I meant and nothing else? | count of rows removed by each filter, compared with expectation |
| Nulls | Are empty values hiding in a measure or a join key? | null rate per key and measure; nulls in join keys are lost rows |
| Reconciliation | Does it match a number someone already trusts? | the total ties to the finance report, the source system, or last month's published figure, within a stated tolerance |
| Time | Are dates in the right time zone and the window complete? | min and max date, rows per day with no gap, the latest partition fully loaded |
| Denominator | Is the rate over the right population? | numerator is a subset of denominator; both use the same filters and window |
| Mix | Could the change come from a shift in mix, not behaviour? | the headline split by the main segment; check that the direction holds in each (Simpson's paradox) |
| Survivorship | Does the population exclude those who left? | cohort defined at the start of the window, not the end |

A check that cannot be run (no trusted total, no access) is written down as **not checked**, never skipped silently.

## Pipeline and model acceptance

| Check | Pass means | How |
|---|---|---|
| Schema contract | Columns and types are what downstream expects | dbt model contracts, or `data_check.py assert` on a sample with `--not-null` |
| Uniqueness and not-null on the grain | No duplicate or missing keys | dbt `unique` and `not_null` tests on every model's primary key |
| Referential integrity | Every foreign key has a parent | dbt `relationships` tests |
| Accepted values | Enums hold only known values | dbt `accepted_values` |
| Volume | Rows landed within the expected range | `--rows MIN:MAX` from recent history, or a dbt test on row count |
| Freshness | Sources and outputs are recent enough | `dbt source freshness` with `loaded_at_field` and thresholds |
| Reconciliation | Totals carried through each layer | `sum(amount)` in staging = in marts, for the same window |
| Idempotency | Running twice changes nothing | run, export, run again, `data_check.py diff` with exit 0 |
| Refactor safety | A rewrite produced the same data | export before and after on the same inputs, `data_check.py diff --key <grain>` |
| Backfill safety | A rerun of a past window reproduces it | rerun one past partition into a dev target, diff against the stored one |

Run all of these against a **dev or CI target**, never production. Production runs, `--full-refresh`, deletes and overwrites go to the owner; the guard hook asks for them.

## Writing the card's acceptance script

```bash
#!/usr/bin/env bash
set -euo pipefail
cd analytics
dbt build --select fct_orders+ --target dev                 # the model, its children and their tests
bq query --nouse_legacy_sql --format=csv --max_rows=1000000 \
  'select * from dev_analytics.fct_orders' > /tmp/after.csv    # your warehouse's export
python3 -I ../team/tools/data_check.py diff ../team/fixtures/fct_orders_before.csv /tmp/after.csv --key order_id --ignore loaded_at
python3 -I ../team/tools/data_check.py assert /tmp/after.csv --unique order_id --not-null order_id,amount
```

Commit the "before" export as the card's fixture with the spec commit, so the judge compares against something the builder could not change. Keep fixtures small and free of personal data: aggregates, IDs or synthetic rows.

## Rules

- **Cost.** On metered warehouses, estimate before you scan: `bq query --dry_run`, `EXPLAIN`, `LIMIT` on exploration, partition filters always. A query expected to cost real money is a money decision and goes to the owner.
- **Personal data.** Aggregate before you show anything. Never paste raw rows with names, emails, addresses or IDs tied to people into chat, reports, fixtures or commit messages. Profiles and counts, not samples.
- **Credentials.** Never read `profiles.yml`, `.env` or key files. Use the project's configured connection; if there is none, the owner sets it up.
- **Tolerance is a decision.** Write the tolerance and why ("currency rounding, 0.005") in the directive. A tolerance widened to make a check pass needs the owner.
