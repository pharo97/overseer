# Agent forge

`/overseer forge <roles>` (or a boost item) creates project agents in `.claude/agents/` from the templates in `../templates/agents/`.

Templates come from two places. Check the owner's own first, at `~/.claude/overseer/templates/agents/` (grown from earlier projects by the `grow` skill), then the bundle's.

## Pick the roster

From the scan's stack and the project's goals, using [catalog.md](catalog.md). Start small: a lead (`engineering-orchestrator`), one builder per major surface, a reviewer, and the plugin's `judge` and `researcher`. Three to seven agents is typical. More agents mean more routing mistakes.

Already have agents? Upgrade them in place instead of adding near-duplicates: add the missing sections, the project-context block and a must-not list, and trim bloat. Show the diff before writing.

## Fill the template

For each role:
1. Copy the template to `.claude/agents/<name>.md` (rename when the project uses a prefix, for example `app-frontend`).
2. Replace every `{{...}}`:
   - `{{READ_FIRST}}`: the two to four real files this role needs (spec sections, schema, design doc).
   - `{{PROJECT_SUMMARY}}`: one sentence.
   - `{{STACK}}`: the actual frameworks and versions from the lockfile.
   - `{{OWNED_PATHS}}` and `{{FORBIDDEN_PATHS}}`: real globs. No two writers own the same path. Record the table in `team/BUILD-PLAN.md` §4 when the project has one.
   - `{{GROUND_RULES}}`: the project's non-negotiables (from CLAUDE.md, ADRs or locked decisions).
   - `{{RELATED_AGENTS}}`: who it hands off to.
   - `{{ROUTING_TABLE}}` (orchestrator only): one row per forged agent.
3. Cut sections of the template's knowledge that do not apply (no Kafka advice in a weekend app). Add project-specific knowledge: the real table names, the real API, the real design tokens.
4. Set `model` by the work: opus for architecture and deep review, sonnet by default, haiku for narrow high-volume tasks.
5. Check: no `{{` left, valid color, name matches the filename, under about 200 lines.

Then run the scanner again to confirm the new agents pass.

## Beyond the templates

When the project needs a role no template covers (a domain expert for tax rules, a maps engineer, a game-economy balancer), write it to the same standard. If the domain is unfamiliar, run the `research` skill first and point the agent's Read first list at the resulting `team/knowledge/` file.
