---
paths:
  - "**/*.{ts,tsx,py}"
---

# Honest types

- No `as any`, `@ts-ignore`, `@ts-expect-error` without a reason on the same line, or `# type: ignore` without a code.
- Parse external data at the edge (zod, valibot, pydantic) and trust the parsed type inside.
- Do not widen a type to make an error go away; fix the producer or narrow the consumer.
- Optional fields mean the value can really be absent. Required data is required.
