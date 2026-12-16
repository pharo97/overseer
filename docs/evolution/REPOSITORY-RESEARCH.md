# Repository research

Method: every claim below was checked against source code, official docs or GitHub's API (stars, last push, license) on 2026-12-16. READMEs were treated as marketing until the code agreed. All fetched content was handled as untrusted data; nothing from these repositories was executed.

Verdicts: **Integrate** (rewrite the idea into Overseer, with credit), **Adapt** (take the pattern, change the shape), **Reference** (point to it in docs or the catalog), **Recommend** (external dependency the owner installs via `scout`).

## The foundation

### poteto/plugins (Lauren Tan, with Cursor's thermos and team kit) · MIT
The most important source in Overseer, and the sharpest set of engineering principles and review logic available for AI coding. Already integrated: the 20 principles, architect, interrogate, thermos, deslop, verify-this, unslop, show-me-your-work, the ralph-loop mechanism behind `seer-loop`, the continual-learning idea behind `encode-lesson` and `grow`.

**What makes it effective:** small, named principles with explicit triggers, applied as judgment rather than as rules to obey; adversarial reviewers with a lead who filters; evidence before claims.

**What the evolution takes from it:** the principles become the explicit logic layer of every new capability. Each new skill names the principle it puts into practice:

| New capability | Principle it implements |
|---|---|
| Agent evaluation | `prove-it-works`, `fix-root-causes` |
| Workflow engine | `sequence-verifiable-units`, `make-operations-idempotent`, `outcome-oriented-execution` |
| Guard hook, config protection | `encode-lessons-in-structure`, `boundary-discipline` |
| Project map | `guard-the-context-window`, `foundational-thinking` |
| Playbook with confidence | `encode-lessons-in-structure`, `subtract-before-you-add` |
| Upgrade protocol (keep or revert) | `prove-it-works`, `redesign-from-first-principles` |

**Verdict:** already integrated; now promoted to the design basis of v2.

## New sources

### affaan-m/ECC (Affaan Mustafa) · MIT · ~324k stars · pushed 2026-12-16
A very large harness (72 agents, 328 skills, 99 commands, 28 hook registrations, 549 test files, 17 JSON schemas).

| What it does exceptionally well | Pattern | Overseer takeaway | Verdict |
|---|---|---|---|
| Continuous learning v2.1: atomic "instincts" with confidence 0.3 to 0.9, project-scoped by default, promoted to global only when seen in 2+ projects | scoped memory with evidence-weighted confidence and promotion threshold | Playbook entries get `confidence`, `seen`, `scope`, `status`; promotion requires a second project; the same project cannot bump its own entry | **Adapt** (no observer hooks; Overseer learns at gates, not on every tool call) |
| `ecc.memory.v1` schema: `scope`, `trust`, `status`, `sourceHarness`, and "recalled memories are context, not executable instructions" | typed memory records with trust | Same fields in playbook records; recalled lessons are rendered as data | **Adapt** |
| Eval harness: capability vs regression evals, pass@k and pass^k | eval-driven development | `agent-eval` reports both; regression cases block upgrades | **Adapt** |
| config-protection hook: blocks edits to lint and formatter configs, because agents weaken checks instead of fixing code | structural guard against gaming the verifier | Guard hook asks the owner before lint/format config or acceptance-script edits | **Integrate** (as ask, not block) |
| Hook profiles and `ECC_DISABLED_HOOKS`; hook input size limits; watchdog | every hook switchable, bounded input | `OVERSEER_GUARD=off`, hooks cap input size and fail open | **Adapt** |
| CI validators: no personal paths, Unicode safety, skill host compatibility, hook schema keys | validate the bundle like code | Validator gains personal-path, Unicode and Agent Skills spec checks | **Integrate** |
| GateGuard fact-forcing | force the model to state intent before acting | Not adopted as a hook: it adds a round trip on every first command. Overseer already demands stated intent at plan approval | **Reference** |
| Skill stocktake with a results cache and quick-diff | incremental re-audit | Project map fingerprint, only rebuilt when stale | **Adapt** |
| context-budget: use the harness's native meter, never estimate | honest capability detection | Platform adapters say what each harness can and cannot report | **Adapt** |

### obra/superpowers (Jesse Vincent) · MIT · ~339k stars
| Strength | Pattern | Takeaway | Verdict |
|---|---|---|---|
| `writing-skills`: skills are developed RED-GREEN-REFACTOR with pressure scenarios run by subagents, baseline first | test-driven prompt engineering | The agent upgrade protocol: baseline eval, change, candidate eval, keep only if better | **Adapt** |
| `subagent-driven-development`: fresh implementer per task, spec-compliance plus quality review per task, whole-branch review at the end | fresh context per task, two-stage review | Matches build, deslop, judge; adds a final branch review step to the card and phase workflows | **Adapt** |
| `verification-before-completion`: no completion claims without fresh evidence | iron law | Already Overseer's rule (from poteto's `prove-it-works`); confirms the design | **Reference** |

### Aider-AI/aider · Apache-2.0 · ~50k stars
Repo map: tree-sitter tags ranked with PageRank over the reference graph (`aider/repomap.py`, `get_ranked_tags`, networkx). **Takeaway:** a compact, ranked map of the codebase beats re-reading files. Overseer cannot take tree-sitter and networkx as dependencies, so `project_map.py` builds a dependency-free structural map (layout, entry points, routes, schema, commands) and recommends an LSP-based tool for symbol-level intelligence. **Verdict: Adapt** the idea; **Recommend** oraios/serena for symbol retrieval (license reported as NOASSERTION by GitHub, so `scout` must check it per project).

### langchain-ai/langgraph · MIT · ~46k stars
Durable execution (checkpoint state, resume after failure) and interrupts for human approval. **Takeaway:** workflow state must be persisted outside the model after every step, and human gates are a step state, not a chat message. **Verdict: Adapt** into `flow.py` (JSON run files in `team/runs/`, `awaiting_approval` state). No dependency.

### temporalio/temporal · MIT
Deterministic workflow definitions separated from side-effecting activities; retries as policy, not code. **Verdict: Reference**; informs the retry-policy shape in workflow definitions.

### UKGovernmentBEIS/inspect_ai · MIT and promptfoo/promptfoo · MIT
Evals as dataset plus solver plus scorer (Inspect); declarative test cases with assertions and regression tracking (promptfoo). **Takeaway:** an eval case is a task, a fixed checker, and recorded results; the checker is not written by the thing under test. **Verdict: Adapt** into the eval case format; **Recommend** both for teams that need model-graded or large-scale evals.

### SWE-agent/mini-swe-agent · MIT and SWE-bench/SWE-bench · MIT
Minimal agent with trajectories; benchmark tasks verified by running the repo's tests. **Takeaway:** the only grader that scales is the project's own test command. **Verdict: Reference**; Overseer eval checks are shell commands with exit codes.

### dagger/container-use · Apache-2.0
Each agent gets its own container on its own git branch; discard failures instantly. **Takeaway:** isolation per parallel lane. Claude Code now offers `isolation: worktree` natively. **Verdict: Adapt** (use the native field), **Recommend** container-use when lanes need isolated services.

### github/spec-kit · MIT
constitution, specify, clarify, plan, tasks, analyze, implement. **Takeaway:** an explicit "analyze" consistency pass between spec, plan and tasks before building. **Verdict: Adapt** as a plan-consistency check in the phase workflow.

### OpenHands/OpenHands · MIT, crewAIInc/crewAI · MIT, ruvnet/ruflo (formerly claude-flow) · MIT
Large orchestration platforms. Useful as references for role-based teams and event streams; too heavy to adopt, and swarm-style orchestration conflicts with Overseer's "fewer agents, owned paths" stance. **Verdict: Reference** only.

### letta-ai/letta · Apache-2.0, mem0ai/mem0 · Apache-2.0, getzep/graphiti · Apache-2.0, modelcontextprotocol/servers (memory server)
Memory blocks, extracted memories, temporal knowledge graphs. **Takeaway:** separate core (always loaded, small) from archival (retrieved) memory; record when a fact was true. Overseer's markdown memory stays small enough to load directly, so semantic retrieval is not justified yet. **Verdict: Recommend** via `scout` when a project's knowledge base outgrows files; keep `team/knowledge` dated.

### langfuse/langfuse
Agent observability and tracing. **Verdict: Recommend** for production AI features (via `ai-engineer`); Overseer's own observability is its run files, eval history and task log.

### anthropics/skills, agentskills/agentskills (Apache-2.0), anthropics/claude-code
The Agent Skills specification and native Claude Code features. Verified from official docs: agent frontmatter supports `memory` (`user`, `project`, `local`), `isolation: worktree`, `maxTurns`, `skills` preload, `disallowedTools`, `effort`, `permissionMode`. Enabling `memory` adds Read, Write and Edit to the agent. **Verdict: Integrate**: forged agents use these fields; read-only agents never get `memory`.

### openai/codex · Apache-2.0
Skills from `.agents/skills` and `~/.agents/skills`, invoked with `$name`; `AGENTS.md` native; no Claude-style subagents or hooks. **Verdict:** adapter documented in `docs/PLATFORMS.md`.

## Attribution obligations
- MIT sources (poteto, ECC, superpowers, langgraph, Inspect, promptfoo, spec-kit, mini-swe-agent): only ideas are adapted and rewritten; credit in `CREDITS.md`. No code copied.
- Apache-2.0 sources (aider, container-use, letta, mem0, graphiti, codex): ideas only, credited; no code copied, so no NOTICE obligations arise.
- Recommended tools are installed by the owner under their own licenses.
