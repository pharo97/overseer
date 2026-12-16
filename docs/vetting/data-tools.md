# Data tools · checked 2026-12-16

Vetted with the `scout` skill: each cloned into a scratch folder outside any project, read, never run. Verdicts hold for the commit named; a newer version is a new candidate.

| Tool | Commit read | Verdict | Phase |
|---|---|---|---|
| Anthropic `data` plugin (anthropics/knowledge-work-plugins) | f25a35d, plugin 1.1.0 | Recommend with caution | analysis and reporting |
| dbt-mcp (dbt-labs/dbt-mcp) | fba6802, v2.10.4 | Recommend with caution | build and review of dbt projects |
| SQLFluff (sqlfluff/sqlfluff) | 67ce7a6, 4.6.0 | Recommend | build and review: SQL lint in acceptance and CI |
| nbstripout (kynan/nbstripout) | 41a87bd, 0.9.2 | Recommend | setup: keep outputs out of git |

## Anthropic `data` plugin · Recommend with caution

- **What:** ten skills (analyze, write-query, sql-queries, explore-data, statistical-analysis, validate-data, data-visualization, create-viz, build-dashboard, data-context-extractor) and an `.mcp.json` with eight HTTP connectors.
- **Install:** `claude plugin marketplace add anthropics/knowledge-work-plugins` then `claude plugin install data@knowledge-work-plugins`
- **Maintenance:** 1,043 commits and 17 authors across the repository in the last six months; last commit 2026-12-14. The README says the repository hosts only Anthropic's own plugins.
- **License:** Apache-2.0 (repository and plugin folder).
- **Instructions:** no hidden Unicode in any file; no instructions aimed at the model.
- **Scripts:** one, `data-context-extractor/scripts/package_data_skill.py`, which packages files locally; no network calls.
- **Hooks:** none.
- **Network at use time:** the connectors, each signing in to its vendor: bigquery.googleapis.com, app.hex.tech, mcp.amplitude.com (and the EU host), mcp.atlassian.com, api.definite.app. Snowflake and Databricks entries ship with an empty URL for the owner to fill in.
- **Footprint:** ten skills and eight connectors. Install it on projects that do analysis, not by default.
- **Fit with the Overseer:** its skills are the hands-on analysis toolkit; the Overseer's `analysis-loop` and `data-checks` are the method and the gate around them. They do not overlap in files: the Overseer writes `team/analyses/`, the plugin writes wherever the analyst asks.

## dbt-mcp · Recommend with caution

- **What:** dbt Labs' official MCP server: project and lineage discovery, Semantic Layer metrics, SQL on dbt Platform, admin API, LSP, and dbt CLI tools (`build`, `run`, `test`, `compile`, `show` and others).
- **Install:** run `uvx dbt-mcp` as an MCP server with `DBT_PROJECT_DIR` (the dbt project) and `DBT_PATH` (the dbt executable) set; platform features also need `DBT_HOST` and a `DBT_TOKEN` the owner creates. Follow dbt's own setup page (docs.getdbt.com, dbt MCP) for the client config.
- **Maintenance:** 119 commits and 25 authors in six months; release v2.10.4; OpenSSF Best Practices badge.
- **License:** Apache-2.0.
- **Watch:** the CLI toolset can run `dbt run` and `dbt build`, which write to whatever target the profile points at. For read-only use set `DISABLE_DBT_CLI=true`; otherwise make sure the default target is dev. Tool calls through MCP are not Bash commands, so the Overseer's guard hook does not see them; the target is the safeguard. Anonymous usage stats are sent unless `DO_NOT_TRACK=1` or `DBT_SEND_ANONYMOUS_USAGE_STATS=false`. Tokens come from environment variables, never from chat.

## SQLFluff · Recommend

- **What:** SQL linter and auto-formatter with dialects for every major warehouse and a dbt templater.
- **Install:** `pip install sqlfluff` (and `sqlfluff-templater-dbt` for dbt), then a committed `.sqlfluff` config. The project map lists `sqlfluff lint` as the lint command once a config exists.
- **Maintenance:** 890 commits and 248 authors in six months; release 4.6.0. **License:** MIT.
- **Watch:** the dbt templater compiles the project and so needs a working profile; use the Jinja templater in CI if credentials are not available there. Adopting it on an existing project: lint changed files only at first (`sqlfluff lint $(git diff --name-only ...)`), so the first card is not a thousand-line reformat.

## nbstripout · Recommend

- **What:** strips outputs and execution counts from notebooks as they are committed, so data, secrets in outputs and huge diffs never reach git.
- **Install:** `pip install nbstripout` then `nbstripout --install` inside the repo.
- **Maintenance:** 83 commits in six months, small core team; release 0.9.2; long-established project. **License:** MIT. Pure Python, no network.
- **Watch:** `--install` edits the repo's `.git/config` and `.gitattributes`; tell the owner. Stripped notebooks no longer carry results, so a result that matters is saved by the analysis itself (the answer file and the acceptance script), which is the Overseer's rule anyway. `nb_check.py` will then report no output-related findings.

## Ideas adopted

None of these projects' text or code is copied. The Overseer's own data work (`analysis-loop`, `data-checks`, `data_check.py`, `nb_check.py`, the `data-analyst` template) uses widely shared practice: dbt's test types and layer names (staging, intermediate, marts), source freshness, and the common analyst checks for grain, fan-out and reconciliation.
