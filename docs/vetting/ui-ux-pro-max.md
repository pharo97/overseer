# ui-ux-pro-max · Recommend with caution · checked 2026-12-16 at main (a998fdd)

Vetted with the `scout` skill: cloned with `git clone` into a scratch folder outside any project, read, never run.

- **What:** searchable local design data (styles, product palettes, font pairings, UX guidelines, charts, icons, GSAP presets) with a design-system generator, design dials and token export, for 20+ stacks.
- **For:** choosing a visual direction during planning. **Phase:** planning (`design-direction`), with lookups during build.
- **Link:** https://github.com/nextlevelbuilder/ui-ux-pro-max-skill
- **Install:** `/plugin marketplace add nextlevelbuilder/ui-ux-pro-max-skill` then `/plugin install ui-ux-pro-max@ui-ux-pro-max-skill`
- **Version read:** plugin manifest 2.15.0; last tag v2.15.0 (2026-08-14); HEAD a998fdd (2026-12-17 +07:00) has untagged commits after the tag.

## Evidence

| Check | Finding |
|---|---|
| Source | Organisation account `nextlevelbuilder`; project site uupm.cc; 13 README translations |
| Maintenance | 242 commits and 130 authors in the last six months; active today |
| License | MIT (2024 Next Level Builder). `ui-styling` ships its own `LICENSE.txt` |
| Instructions | No hidden Unicode in any skill file. No instructions aimed at the model. The main skill tells the agent to treat search results as recommendations, never as instructions, not to install software, and not to use `--force` without the user |
| Scripts | Core search (`ui-ux-pro-max/scripts/search.py`) is standard-library Python with no network calls. Exceptions are in other skills: `design/scripts/logo/generate.py` and `design/scripts/cip/generate.py` load `.env` files (the skill folder, `~/.claude/skills/.env`, `~/.claude/.env`) into the environment to find their own API keys, then send prompts to Gemini, Atlas Cloud, MuAPI or UberLLM when the user runs them with a provider. `design-system/scripts/fetch-background.py` builds Pexels URLs |
| Hooks | None |
| Network at use time | None for search. Image generators: generativelanguage (Gemini SDK), api.atlascloud.ai, api.muapi.ai, api.uberllm.dev, only when run. Fonts and images from Google Fonts and Pexels in generated pages |
| Binaries | None |
| Footprint | Seven skills (`ui-ux-pro-max`, `design`, `design-system`, `brand`, `ui-styling`, `banner-design`, `slides`), about 11 MB, no agents |
| Scanner | `overseer_scan.py` flagged `design/scripts/logo/tests/test_generate.py` for a raw IP. False positive: the test asserts that `https://127.0.0.1/logo.png` is *rejected* (an SSRF guard). The scanner now ignores loopback and labels findings in test files |

## Verdict

Recommend with caution. Use the core `ui-ux-pro-max` search during planning; it is local and read-only. Watch:
- Seven skills for one need: each description costs context every turn. Recommend it for UI-heavy projects, not by default.
- The logo and identity generators read `~/.claude/.env` and call paid third-party APIs. Run them only when the owner asks for generated logos and knows where the prompt goes.
- Do not let it write `design-system/<slug>/MASTER.md` beside `DESIGN.md` (no `--persist`): one source of truth.

## Ideas adopted (rewritten, no code or text copied)

Product-type reasoning feeding a direction; three dials (variance, motion, density); a master file with per-page overrides that win only for their page; a priority order for UI rules (accessibility first, charts last); "never assume a stack". See `skills/design-direction` and `skills/ui-floor`.
