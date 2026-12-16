---
paths:
  - "**/*.{ts,tsx}"
---

<!-- Adapted from poteto/plugins pstack (MIT, Lauren Tan). -->

# Exhaustive switches

A `switch` over a union or enum handles every member and ends with a `never` check, so adding a member is a compile error, not a silent fallthrough:

```ts
function label(status: Status): string {
  switch (status) {
    case "draft": return "Draft";
    case "live": return "Live";
    case "archived": return "Archived";
    default: {
      const unreachable: never = status;
      throw new Error(`Unhandled status: ${String(unreachable)}`);
    }
  }
}
```

No `default` that quietly returns a fallback for a closed union. If the project has a helper such as `assertNever`, use it.
