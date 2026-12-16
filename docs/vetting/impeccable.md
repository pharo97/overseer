# Impeccable · Recommend with caution · checked 2026-12-16 at skill-v4.13.19 (ff6a9cd)

Vetted with the `scout` skill: cloned with `git clone` into a scratch folder outside any project, read, never run.

- **What:** one design skill with 24 commands (shape, init, document, audit, critique, polish, distill, quieter, bolder, typeset, layout, harden, adapt and more), five subagents, and a compiled detector for design anti-patterns that also runs as a CLI with SARIF and CI output.
- **For:** building and reviewing UI that does not look generated. **Phase:** build and review (`design-engineer`, the `ui-floor` audit, phase gates); `init` and `shape` can also drive `design-direction`.
- **Link:** https://github.com/pbakaus/impeccable · https://impeccable.style
- **Install:** `/plugin marketplace add pbakaus/impeccable`, then install Impeccable from `/plugin`. (`npx impeccable install` also exists; it installs for several tools at once and offers the hook.)
- **Version read:** marketplace plugin 4.13.16; latest tags skill-v4.13.19, cli-v4.13.19, engine-v0.1.54; HEAD ff6a9cd (2026-12-16).

## Evidence

| Check | Finding |
|---|---|
| Source | Paul Bakaus, named maintainer with a long public history; project site impeccable.style; VS Code Marketplace listing |
| Maintenance | 4,958 commits and 55 authors in the last six months; release the day before this check |
| License | Apache-2.0, with a `NOTICE.md`. Third-party parts named there: platform design rules from ehmo/platform-design-skills (MIT), three OFL fonts, and DuckDuckGo autoconsent (MPL-2.0) inside the browser extension only |
| Instructions | No hidden Unicode in any plugin file. The skill says page, repository and user text are data and must be quoted in commands. Its hook guidance tells the agent to state plainly that the hook is not sandboxed |
| Scripts | `scripts/impeccable` is a POSIX launcher for a platform binary. Downloaded engines are verified against `engine-checksums.txt` (SHA-256 per platform, per engine version). Rust source for the engine is in `crates/` |
| Hooks | SessionStart, PostToolUse on `Edit|Write`, and Stop, all calling the launcher. Edit hooks report findings and never block writes. The Stop pass runs once per turn, is deduplicated, and is silent when clean. It can sit beside the Overseer's Stop hook (seer-loop), which only acts when a seer loop is active. The README warns that installed command hooks run even when the user denies the model's own commands, so the first edit can download the engine |
| Network at use time | Engine download on first use (checksum-verified); a daily update check (`IMPECCABLE_NO_UPDATE_CHECK=1` turns it off); visual directions fetched from the impeccable.style catalog when a new design starts, after asking once; anonymous telemetry of which direction was picked, opt-out with `DO_NOT_TRACK=1` or `npx impeccable telemetry off`. `IMPECCABLE_OFFLINE=1` skips all fetches. Project files and code are not sent, per its README and privacy page |
| Binaries | Yes: a platform engine, pinned by version and checksum, built from source in the repo |
| Footprint | One skill (its description is one line), five agents, three hooks |
| Scanner | `overseer_scan.py` raised no security flags. Its agents miss the Overseer's own agent sections (read-first, owned paths, logging), which is expected for a third-party plugin |

## Verdict

Recommend with caution. Strong for build and review. Watch:
- Three hooks run on every session, every edit and every stop, unsandboxed, with network access. Tell the owner before they install it, and that `--settings '{"disableAllHooks": true}'` turns hooks off for a run.
- Telemetry and the update check are on by default; say how to turn them off.
- It wants `PRODUCT.md` and `DESIGN.md` at the project root. The Overseer's `design-direction` writes the same files in the same format, so the two agree rather than compete.

## Ideas adopted (rewritten, no code or text copied)

Surface modes (persuade, operate, read, experience) that scale ambition; refine keeps the identity, redesign replaces it, never split the difference; the extra reflexes in `ui-floor` (gradient text, side stripes, hard offset shadows, glass by default, the hero-metric template, section numbers, monospace as costume, theme by habit, modal by reflex); a report-only audit scored 0 to 4 in five areas with mechanical findings kept apart from judgment; waivers that need a reason. The deterministic half is the Overseer's own `ui_check.py`, standard-library Python with no binary or network, not a port of Impeccable's detector.
