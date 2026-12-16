---
name: architect
description: "Design before implementing: write the caller's usage first, sketch types, signatures and module boundaries with unimplemented bodies, compare two or three whole-shape alternatives, then implement against the chosen sketch and scrap it when friction repeats. Use for \"architect this\", \"design this\", multi-file changes, schema plus API changes, or anything where jumping to code would lock in the wrong shape."
argument-hint: "[what to design] [with checkpoint]"
---

<!-- Adapted from poteto/plugins pstack/architect (MIT, Lauren Tan). Cursor model slugs replaced with Claude Code subagents. -->

# Architect

Open a task list with one entry per phase: Ground, Sketch, Agree, Implement, Scrap.

## A. Ground

Build a real model of every system the new code touches: trace the entry points, data flow, types and callers you will change. Naming a file is not grounding. If the design changes ownership or layering, find out why the current shape exists (git log, ADRs, `team/` docs) so the old reasons become constraints, not guesses. Skip only for true greenfield work.

## B. Sketch

1. **Usage first.** Write how a caller will use the thing: the import, the call, the result handling. The types come from the usage, not the other way round.
2. **Explore whole shapes.** Launch two or three Plan subagents in parallel, one message, each with the same grounding and a different framing (for example "minimal change in the existing modules", "new module that owns the concept", "data-model-first redesign"). Each returns a usage sketch, type sketch, signatures, module map and a short rationale. This is the `exhaust-the-design-space` principle made concrete.
3. **Synthesize** one design. Record what you took from each candidate and what you rejected, in `team/adr/` or the directive if the project has them, otherwise in the reply.

The sketch is real code with `throw new Error("not implemented")` (or the language's equivalent) bodies. It may ship as its own commit so later commits read as filling in a stable contract.

## C. Agree (opt in)

Default: go straight to implementation. Stop for sign-off only when the user asked ("with checkpoint", "show me first") or the design changes a locked decision. For adversarial pressure first, run the `interrogate` skill on the sketch.

## D. Implement against the sketch

Fill in bodies. A deviation (a parameter the sketch missed, a type that needs an escape hatch) is a signal: say whether the sketch was wrong, the requirement was missed, or the implementation is overreaching. Surface it; do not bolt it on.

## E. Scrap when the design is wrong

The trigger is a repeated pattern, not one hard case:
- the same workaround in unrelated places;
- several unrelated edge cases that all need special branches;
- types that only compile with `any`, casts, or optional fields that are always set;
- "we need a lock" when the sketch said state was not shared;
- callers that must know the abstraction's internals;
- two or more Phase D deviations of the same shape.

When you scrap: re-ground on what was built, redesign as if the new constraints were known on day one, make the new sketch smaller than the old one before it grows, and return to B.

## Output

The usage sketch, the type and signature sketch (one file for small work, a module map plus types for larger work), the rationale with the synthesis decision, then the implementation.
