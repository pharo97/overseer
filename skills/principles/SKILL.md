---
name: principles
description: Index of 20 small engineering principles, each loaded only when its trigger fires. Use when designing, refactoring, debugging, sequencing multi-step work, writing types, deciding whether to ask the user, or when a review needs a named reason. Read the one or two matching files in references/, not all of them.
---

<!-- Principles adapted from poteto/plugins pstack (MIT, Lauren Tan). -->

# Principles

One giant prompt gets skimmed. These are small, single-concern files. Find the trigger that matches the moment, read that file, apply it, and cite it by name when it drove a decision.

| When you are... | Read |
|---|---|
| choosing core types or data structures, or ordering scaffold vs feature work | `references/foundational-thinking.md` |
| about to add a feature, layer or option to a complex system | `references/subtract-before-you-add.md` |
| refactoring, judging diff size, tempted to add an abstraction or thread a new signal through layers | `references/laziness-protocol.md` |
| reviewing code that is hard to trace | `references/minimize-reader-load.md` |
| writing validation, error handling or framework adapters | `references/boundary-discipline.md` |
| designing types or reading a signature in a typed language | `references/type-system-discipline.md` |
| integrating a new requirement into an existing design | `references/redesign-from-first-principles.md` |
| facing a novel UI or architecture decision with no precedent | `references/exhaust-the-design-space.md` |
| making product or UX scope tradeoffs | `references/experience-first.md` |
| debugging | `references/fix-root-causes.md` |
| about to say "done" | `references/prove-it-works.md` |
| doing non-trivial edits, migrations or checks by hand | `references/build-the-lever.md` |
| running a sweep, migration or series of similar edits, or stacking commits | `references/sequence-verifiable-units.md` |
| designing commands, startup steps or loops that may crash and retry | `references/make-operations-idempotent.md` |
| letting concurrent actors share a file, branch, key or state object | `references/separate-before-serializing-shared-state.md` |
| introducing a new internal API while old callers exist | `references/migrate-callers-then-delete-legacy-apis.md` |
| in a planned rewrite with explicit phase boundaries | `references/outcome-oriented-execution.md` |
| writing the same instruction a second time, or seeing a recurring correction | `references/encode-lessons-in-structure.md` |
| context is filling up with large outputs or repeated reads | `references/guard-the-context-window.md` |
| tempted to ask "should I do X?" about reversible work | `references/never-block-on-the-human.md` |

Two principles pull against each other on purpose: `never-block-on-the-human` (proceed on reversible work) and the project's own permission rules (always confirm irreversible or outward-facing actions). The second wins on anything destructive, public, paid or sent to someone.
