# Architecture pack: start here

Status: <proposed | sections approved by the owner on YYYY-MM-DD>. Traffic and cost figures are modeled, not measured.

| File | Covers |
| --- | --- |
| [01-system.md](01-system.md) | System and sequence diagrams for every main flow, failure table, security policy, secrets |
| [02-capacity.md](02-capacity.md) | Load at three scales; the first bottleneck at each; connections; cost |
| [03-data-and-identity.md](03-data-and-identity.md) | Data model by area, sign-in, access per table, indexes, retention |
| [04-limits-and-resilience.md](04-limits-and-resilience.md) | Limits per endpoint, abuse protection, retries, behaviour when each dependency is down, background jobs |
| [../ERD.mermaid](../ERD.mermaid) | The schema diagram |
| [../adr/](../adr/) | Architecture decision records |

## Decisions for the owner

Status: ☐ open · ☑ answered.

### A. Before P1 (they shape the schema)

| # | Decision | Recommendation | Source |
| --- | --- | --- | --- |
| A1 | ☐ <question> | <recommended answer and why> | <file § section> |
