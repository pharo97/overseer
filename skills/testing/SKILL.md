---
name: testing
description: Decide what to test and at which layer, write tests that check behavior, and fix flaky tests. Use when adding tests, fixing a bug (regression test first), building a feature, or preparing a release.
---

# Testing

## Pick the layer

| Layer | For |
|---|---|
| Unit | Pure logic, parsers, calculations, state machines |
| Integration | Database access, API contracts, auth, background jobs |
| End to end | The journeys that make money or trust: signup, login, checkout, the core action |
| Visual | Design-sensitive surfaces |
| Performance | Budgets and regressions |
| Accessibility | Keyboard, screen reader, contrast |

## Rules

- Test behavior through the public interface, not implementation details.
- Bug fix: write the failing test first, watch it fail, then fix (red, then green).
- Pure modules: tests first.
- One worked example from the spec is a strong anchor test (a known input with a known output someone checked by hand).
- Stable selectors (roles, labels, test IDs). No arbitrary sleeps: wait for state.
- Isolate test data per run. Never use production customer data.
- A flaky test is a broken test: find the race or shared state, do not add retries.
- Do not mock what you own when an in-memory or local real thing is cheap (SQLite, a local Postgres container, a fake server).
- Keep the critical path fast enough to run on every change.
- Never weaken or delete a test to make a change pass. If a test encodes an outdated spec, change it in its own commit with the reason.

## Release gate

Critical journeys pass before deploy. If one cannot run, document the gap and the manual check that replaced it.
