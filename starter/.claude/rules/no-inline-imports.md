---
paths:
  - "**/*.{ts,tsx,js,jsx,mjs,cjs,py}"
---

<!-- Adapted from poteto/plugins pstack (MIT, Lauren Tan). -->

# No inline imports

Put imports at the top of the module. No `import()` or `require()` inside functions, and no imports inside Python functions, unless one of these holds and a comment says which:

- The module is heavy and the code path is rare (measured, not guessed).
- It breaks a real circular import that cannot be fixed by moving code.
- It is platform- or environment-specific and must not load elsewhere.
- Route-level code splitting in a frontend framework.

Inline imports hide dependencies, defeat static analysis and make load order surprising.
