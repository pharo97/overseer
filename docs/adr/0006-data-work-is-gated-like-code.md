# 0006. Data work is gated like code, through exported results

Status: accepted (v1.5.0)

## Context
The Overseer assumed software: a card is a feature, done when its tests pass. Data people do two other kinds of work. Pipeline and model work produces tables others trust; analysis produces answers people act on. "The query ran" proves neither, and agents are as tempted to grade their own numbers as their own code.

## Decision
- Every data card still ends in a command that exits 0 or 1. Pipeline cards use dbt tests and `data-checks`; analysis cards run the `analysis` workflow, whose acceptance script recomputes the headline number and whose judge checks the conclusion.
- The tools work on **exported results**, not live connections: `data_check.py` diffs, profiles and asserts CSV files that the project's own warehouse client produced. One standard-library tool then fits every warehouse, needs no credentials, and fixtures can be committed as the measuring stick.
- The Overseer never reads warehouse credentials (`profiles.yml`, key files, `.env`), never queries the warehouse during recon, and works only on dev or CI targets. Production runs, full refreshes, backfills and destructive statements are owner prompts in the guard hook.
- Hands-on analysis skills and live connectors come from vetted upstream tools (Anthropic's data plugin, dbt-mcp), installed by the owner.

## Consequences
- Pipelines and analyses get the same discipline as code: spec first, independent judge, logged undo points.
- Exporting a result is an extra step, and large results need sampling or aggregation before export. That is acceptable: the checks are about grain, totals and keys, which aggregate well.
- MCP tool calls (dbt-mcp) are outside the guard's Bash matcher; the dev target and `DISABLE_DBT_CLI` are the safeguards there, and the vetting record says so.
- Rejected: bundling warehouse connectors (credentials and vendor surface in every project), statistical tooling inside the plugin (numpy and scipy dependencies; the data plugin covers it), and live-query acceptance (needs credentials in CI and makes the judge's check depend on mutable data).
