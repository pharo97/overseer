# Report template

Write to `.overseer/report.md`. Show the summary block in chat.

```markdown
# Overseer report: <project> · <YYYY-MM-DD>

**Tier: <Blessed | Anointed | Promising | Wandering | Lost in the Scroll>** (overall <grade>)
<one line verdict>

## The three things that matter most
1. <finding> (evidence) → <boost>
2. ...
3. ...

## Scorecard
| Area | Grade | Evidence |
|---|---|---|

## What you have
- Stack: ...
- Instructions: ...
- Agents (<n>): ...
- Skills (<n>) and plugins: ...
- Hooks, MCP, loops: ...
- Memory: ...

## Findings
### Must fix
- **<title>** `path:line` · why · fix · effort
### Should fix
### Nice to have

## Knowledge gaps
| Topic | Evidence | Risk of guessing | Status (researched → file / open) |

## Boost plan
### Safe now
1. <change> · files · verification
### Needs a look
### Owner only

## Not checked
- <what, and why>
```
