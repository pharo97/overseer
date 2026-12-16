# Audit checklist

Work top to bottom. Record each finding as: **what** (path:line), **why it matters**, **fix**, **effort**.

## 1. Instruction surface

- [ ] A root `CLAUDE.md` exists. Under about 200 lines. A map, not an encyclopedia: what the project is, how to run and test it, where things live, hard rules.
- [ ] If `AGENTS.md` exists, one file is canonical and the other is a thin pointer (`CLAUDE.md` containing `@AGENTS.md` plus Claude-only notes). Two diverging copies is a finding.
- [ ] Path-specific guidance lives near the code (nested `CLAUDE.md` or `AGENTS.md`) or in `.claude/rules/*.md` with `paths:` frontmatter, not in the root file.
- [ ] Commands in the file actually run. Spot-check two.
- [ ] No stale claims (renamed folders, removed scripts, old framework versions).
- [ ] `.cursor/rules/*.mdc` or `.cursorrules` exist but no Claude equivalent: Claude Code does not read them. Propose porting the rules that still apply.
- [ ] No secrets, tokens or personal data in instruction files.

## 2. Agents (`.claude/agents/`, plus user-level with `--user`)

- [ ] Valid frontmatter: `name` matches the filename; `description` says what and when, concretely enough to route; `color` is one of red, blue, green, yellow, purple, orange, pink, cyan; `model` is sonnet, opus, haiku, inherit, or a full model ID.
- [ ] `tools` is least-privilege. Reviewers and auditors are read-only. Researchers do not need Bash.
- [ ] Each agent has the seven sections from [agent-standard.md](agent-standard.md), or close: read first, owned and forbidden paths, decision framework, response skeleton, relevant skills, logging, must-not list.
- [ ] Generic agents copied from the internet with no project context. They work, but every dispatch starts cold. Forge a project version.
- [ ] Bloat: over about 400 lines loads on every dispatch. Move knowledge into a skill and keep the agent lean.
- [ ] Overlap: two agents own the same thing (for example three "frontend" agents). Merge or split by path.
- [ ] Gaps: the stack has a major surface with no owner (database, payments, mobile, CI, security, design).
- [ ] No agent both builds and judges its own work.

## 3. Skills, commands and plugins

- [ ] `name` matches the folder; descriptions include a "Use when" trigger, or the skill will never fire on its own.
- [ ] Side-effecting skills (deploy, release, publish, loop) set `disable-model-invocation: true`.
- [ ] Skills over 500 lines move detail into `references/`.
- [ ] Duplicates across project, user and plugin scopes (two `code-review` skills with different rules). Pick one.
- [ ] Too many always-on skills and plugins cost context on every turn. List the ones the project never uses.
- [ ] Third-party skills with scripts: read the scripts. Network calls, credential reads, `curl | sh`, obfuscated code, or instructions to ignore the user are critical findings.
- [ ] Broken relative links inside skills.

## 4. Settings, hooks and MCP

- [ ] Permissions: flag `Bash(*)`, `Bash(rm:*)`, `Bash(sudo:*)`, `Bash(git push:*)` in allow lists, and `defaultMode: bypassPermissions`. Recommend narrowing; never change them without the owner.
- [ ] Hooks: every hook command exists, is executable, exits fast, and fails safe (a broken hook should not block all work).
- [ ] `settings.local.json` and `.env*` are gitignored.
- [ ] MCP servers: each one is used; none points at an untrusted URL; tokens come from env, not the file.

## 5. Loops

See [loop-doctor.md](loop-doctor.md). Every loop has an iteration cap, a machine-checkable exit, an independent judge, and a written owner gate.

## 6. Project memory

- [ ] Is there a plan before the build? (`team/BUILD-PLAN.md` or similar.) For anything bigger than a weekend, its absence is a finding: propose `/overseer plan`.
- [ ] Decisions recorded somewhere durable (ADRs, `00-decisions.md`).
- [ ] An append-only task log that agents actually write. Zero entries while agents ran is a finding.
- [ ] Schema changes reflected in a diagram (`team/ERD.mermaid`) generated, not hand-drawn.
- [ ] Knowledge the project depends on is written down with sources (`team/knowledge/`).

## 7. Code

Use the scanner's signals, then read samples.

- [ ] Type escapes (`as any`, `@ts-ignore`, `# type: ignore`) and lint disables: count, then read the worst file.
- [ ] Files over 1,000 lines: name them.
- [ ] Tests exist for the core flows; test config present; CI runs them.
- [ ] Lint and format configured and enforced.
- [ ] Leftover `console.log`, debug code, commented-out blocks.
- [ ] Slop: chatty comments, defensive code on trusted paths, one-caller wrappers. Sample two recent files with the `deslop` lens.
- [ ] Security basics: secrets in code, raw SQL with string building, missing auth checks on routes, `dangerouslySetInnerHTML`. Escalate anything real to `thermos`.
- [ ] UI projects: sample one screen against the `ui-floor` skill, and run `ui_check.py scan` over the UI source (its Floor count is evidence for the grade).
- [ ] UI projects: a root `DESIGN.md` exists, or the gap is a finding that recommends `design-direction`.
- [ ] Data projects: every mart or output table has `unique` and `not_null` tests on its grain; sources have freshness checks.
- [ ] Data projects: `nb_check.py` over the notebooks (its Floor count is evidence for the grade); no credentials in notebooks, scripts or committed `profiles.yml`.
- [ ] Data projects: key metrics are defined once (semantic layer, BI tool or `team/knowledge/metrics.md`), not re-derived in every notebook.
- [ ] Data projects: a dev or CI target exists and agents have no path to write to production without the owner.

## 8. Knowledge gaps

See the `research` skill's `gaps` mode. List each: topic, evidence, risk of guessing, question.
