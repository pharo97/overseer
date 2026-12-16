---
name: deslop
description: Scrub AI-generated slop from the current diff before it is committed. Use before every commit or PR, when the user says "deslop", "clean this up", or "remove the AI slop", or when a diff has chatty comments, defensive try/catch on trusted paths, `any` casts, or deep nesting.
---

<!-- Adapted from poteto/plugins cursor-team-kit/deslop (MIT, Cursor). -->

# Deslop

Diff the branch against its base (`git diff $(git merge-base HEAD main)`, or the uncommitted changes if there is no branch) and remove slop that this branch introduced. Leave code you did not touch alone.

## What counts as slop

- **Chatty comments.** Comments that narrate what the next line does, restate the function name, apologize, or say "added X". Keep a comment only when it says why and the code cannot.
- **Defensive code on trusted paths.** try/catch, null checks, `?.` chains and fallbacks inside code whose inputs were already validated at a boundary. Validation belongs at the boundary (see the `boundary-discipline` principle).
- **Type escapes.** `as any`, `as unknown as T`, `// @ts-ignore`, `# type: ignore`, non-null `!` added only to quiet the compiler. Fix the type instead.
- **Deep nesting.** Three or more levels where early returns read flatter.
- **Dead weight.** Unused imports, variables, parameters, exports, and `console.log` or `print` debugging left behind.
- **One-caller wrappers.** A helper that only forwards to another function.
- **Inline imports** inside function bodies, unless a documented circular dependency forces it.
- **Anything that does not match the file.** Naming, error style, logging style and structure that differ from the surrounding code.

## Rules

- Behavior stays the same unless you are fixing an obvious bug. Name any bug you fix.
- Small, targeted edits. No broad rewrites.
- Run the project's typecheck, lint and tests afterwards. Do not report done on a red check.
- Finish with one to three sentences: what you removed and what you left on purpose.
