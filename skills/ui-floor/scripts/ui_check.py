#!/usr/bin/env python3
"""ui_check.py: deterministic UI floor and reflex checks on source files.

The mechanical half of the `ui-floor` skill. It reads CSS, SCSS, HTML, JSX, TSX,
Vue, Svelte and Astro files and reports:
  FLOOR   never ships; exit code 1 when any is found
  REFLEX  the generated look; reported, never fails the run unless --strict

It only reads files. It does not render pages, so contrast, overflow at 390px
and layout are left to a browser check (see the skill). Findings are evidence for
a person or a judge to verify in context, not verdicts.

Waive one finding with a comment on the same line or the line above, and a reason:
  /* ui-floor-ignore transition-all: animates a single opacity on a 2-item list */
A waiver without a reason is itself reported.

Usage:
  ui_check.py scan <path> [<path> ...] [--json FILE] [--strict] [--list-rules]
  ui_check.py removed [--base REF] [--accept "SIGNAL: reason" ...] [--approved FILE] [<path> ...]
`removed` reads the lines a change deleted since REF (default HEAD) and reports access and polish that
went away with nothing in its place: names, alt text, labels, focus styles, reduced-motion fallbacks.
A redesign is where these get lost, and the new page gives no sign that they were ever there.
Exit: 0 clean (or reflex only), 1 floor findings (or any finding with --strict), 2 bad usage.
Python 3 standard library only.
"""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

EXTS = {".css", ".scss", ".sass", ".less", ".html", ".htm", ".jsx", ".tsx", ".js", ".ts",
        ".vue", ".svelte", ".astro", ".mdx"}
MARKUP = {".html", ".htm", ".jsx", ".tsx", ".vue", ".svelte", ".astro", ".mdx"}
SKIP_DIRS = {"node_modules", ".git", "dist", "build", ".next", ".nuxt", ".svelte-kit", ".astro",
             "out", "coverage", "vendor", ".turbo", ".vercel", ".output", "storybook-static"}
# Files where literal colours belong: the token source of truth.
TOKEN_FILE = re.compile(r"(^|[/\\])(tailwind\.config\.[cm]?[jt]s|theme\.[a-z]+|tokens?\.[a-z]+|"
                        r"design-tokens\.[a-z]+|variables\.s?css|globals?\.s?css|_variables\.scss)$", re.I)
MAX_BYTES = 400_000

# (id, tier, description, pattern, applies_to) ; applies_to: "style" any file, "markup" markup only
RULES = [
    ("transition-all", "FLOOR", "transition on all properties; name the properties (transform, opacity)",
     re.compile(r"transition(-property)?\s*:\s*all\b|\btransition-all\b"), "style"),
    ("layout-animation", "FLOOR", "animates a layout property (width, height, top, left); use transform",
     re.compile(r"transition(-property)?\s*:[^;}\n]*(?<![-\w])(width|height|top|left|margin|padding)\b"), "style"),
    ("viewport-width", "FLOOR", "100vw width causes horizontal scroll next to a scrollbar; use 100%",
     re.compile(r"(?<![-\w])(min-|max-)?width\s*:\s*100vw|\bw-screen\b"), "style"),
    ("literal-color", "FLOOR", "literal colour in a component; use a token",
     re.compile(r"(?:(?<![-\w])(?:color|background|background-color|border-color|fill|stroke)\s*:\s*['\"]?#[0-9a-fA-F]{3,8}\b"
                r"|\b(?:bg|text|border|from|to|via|fill|stroke)-\[#[0-9a-fA-F]{3,8}\])"), "markup"),
    ("img-no-alt", "FLOOR", "image without alt text (use alt=\"\" for decoration)",
     re.compile(r"<img\b(?![^>]*\balt\s*=)[^>]*>", re.I), "markup"),
    ("gradient-text", "REFLEX", "gradient text; carry emphasis with weight or size",
     re.compile(r"background-clip\s*:\s*text|\bbg-clip-text\b"), "style"),
    ("purple-gradient", "REFLEX", "violet, purple or indigo gradient, the default generated accent",
     re.compile(r"\bfrom-(violet|purple|indigo|fuchsia)-\d{2,3}\b|linear-gradient\([^)]*\b(violet|purple|indigo)\b", re.I), "style"),
    ("side-stripe", "REFLEX", "coloured bar down one side of a box; use a full border, tint or leading icon",
     re.compile(r"border-left\s*:\s*[2-9]px\s+solid|border-left-width\s*:\s*[2-9]px|\bborder-l-[2-8]\b"), "style"),
    ("hard-offset-shadow", "REFLEX", "hard offset shadow with no blur, outside a neobrutalist brief",
     re.compile(r"box-shadow\s*:\s*-?\d+px\s+-?\d+px\s+0(px)?\s+(#|rgb|black|var\()|\bshadow-\[\d+px_\d+px_0"), "style"),
    ("glass-default", "REFLEX", "glass and blur as decoration; keep only where it does a job",
     re.compile(r"backdrop-filter\s*:\s*blur|\bbackdrop-blur(-\w+)?\b"), "style"),
    ("emoji-icon", "REFLEX", "emoji in markup, often standing in for an icon; use a real icon set",
     re.compile("[\U0001F300-\U0001FAFF\u2600-\u27BF]"), "markup"),
]
REDUCED_MOTION = re.compile(r"prefers-reduced-motion|\bmotion-(safe|reduce):")
MOTION = re.compile(r"@keyframes|\banimation\s*:|\banimate-\w+|transition\s*:|\btransition-")
OUTLINE_NONE = re.compile(r"outline\s*:\s*(none|0)\b|\boutline-none\b")
FOCUS_VISIBLE = re.compile(r"focus-visible|:focus\b|\bfocus:")
IGNORE = re.compile(r"ui-floor-ignore\s+([\w-]+)\s*(:\s*(\S.*?))?\s*(\*/|-->|\}|$)")


# What a redesign tends to lose. Each pattern counts equivalents together, so swapping aria-label for
# aria-labelledby, or a clickable div for a real button, is not a loss.
SIGNALS = [
    ("accessible-name", "a control or region lost its accessible name", re.compile(r"\baria-label(ledby)?\b")),
    ("announcement", "a live region or status message is no longer announced", re.compile(r"\baria-live\b|\brole=[\"'{]*(alert|status)\b")),
    ("state", "a control no longer says whether it is open, selected or invalid",
     re.compile(r"\baria-(expanded|selected|checked|pressed|current|invalid|describedby)\b")),
    ("alt-text", "an image lost its alt text", re.compile(r"\balt\s*=")),
    ("field-label", "a field lost its label", re.compile(r"<label\b|<Label\b")),
    ("focus-style", "keyboard users lost a focus style", re.compile(r"focus-visible|:focus\b|\bfocus:")),
    ("reduced-motion", "motion no longer respects the reduced-motion setting", REDUCED_MOTION),
    ("landmark", "a page landmark or list became a plain box", re.compile(r"<(nav|main|header|footer|ul|ol)\b")),
    ("native-control", "a native button or link was replaced", re.compile(r"<(button|a|Button|Link)\b")),
    ("language", "the page language or direction was dropped", re.compile(r"\b(lang|dir)\s*=\s*[\"'{]")),
    ("steady-numbers", "numbers that change will jitter again", re.compile(r"tabular-nums")),
]


def git(*args):
    r = subprocess.run(["git", *args], capture_output=True, text=True, errors="replace")
    if r.returncode:
        raise RuntimeError(r.stderr.strip().splitlines()[-1] if r.stderr.strip() else "git failed")
    return r.stdout


def removed(base, paths):
    """Signals with fewer uses after the change than before it, counted over the whole change."""
    lost, gained = {}, {}
    current = ""
    for line in git("diff", "-U0", "--no-color", "--no-ext-diff", "--src-prefix=a/", "--dst-prefix=b/", "--relative", base, "--", *paths).splitlines():
        if line.startswith("--- "):
            current = line[6:] if line.startswith("--- a/") else ""
        elif line.startswith("+++ "):
            current = line[6:] if line.startswith("+++ b/") else current
        elif line[:1] in "+-" and Path(current).suffix.lower() in EXTS:
            for key, _, pat in SIGNALS:
                n = len(pat.findall(line[1:]))
                if n and line[0] == "-":
                    lost.setdefault(key, []).extend([(current, line[1:].strip()[:140])] * n)
                elif n:
                    gained[key] = gained.get(key, 0) + n
    for name in git("ls-files", "--others", "--exclude-standard", "--", *paths).splitlines():
        f = Path(name)
        if f.suffix.lower() in EXTS and f.is_file():
            text = f.read_text(encoding="utf-8", errors="replace")[:MAX_BYTES]
            for key, _, pat in SIGNALS:
                gained[key] = gained.get(key, 0) + len(pat.findall(text))
    return [(key, why, len(lost[key]), gained.get(key, 0), lost[key]) for key, why, _ in SIGNALS
            if len(lost.get(key, [])) > gained.get(key, 0)]


def cmd_removed(args):
    accepted = {}
    if args.approved and Path(args.approved).is_file():     # lines like: accept landmark: the old nav became a menu
        args.accept += [line.strip()[7:] for line in Path(args.approved).read_text(encoding="utf-8").splitlines()
                        if line.strip().startswith("accept ")]
    for item in args.accept:
        key, _, reason = item.partition(":")
        if key.strip() not in {k for k, _, _ in SIGNALS} or not reason.strip():
            print(f"ui_check: --accept needs 'signal: reason', got {item!r}", file=sys.stderr)
            return 2
        accepted[key.strip()] = reason.strip()
    try:
        losses = removed(args.base, args.paths or ["."])
    except (RuntimeError, OSError) as e:
        print(f"ui_check: {e}", file=sys.stderr)
        return 2
    failing = 0
    for key, why, was, now, where in losses:
        if key in accepted:
            print(f"- accepted {key}: {accepted[key]}")
            continue
        failing += 1
        print(f"- {key}: {why} ({was} removed, {now} added)")
        for name, snippet in where[:5]:
            print(f"    {name}: {snippet}")
    print(f"ui_check: {failing} kind(s) of access or polish removed since {args.base} with nothing in place. "
          "Each is a lead: read the file before calling it a regression.")
    return 1 if failing else 0


def files_under(paths):
    for p in paths:
        p = Path(p)
        if p.is_file():
            if p.suffix.lower() in EXTS:
                yield p
            continue
        for f in sorted(p.rglob("*")):
            if f.is_file() and f.suffix.lower() in EXTS and not (SKIP_DIRS & set(f.parts)) \
                    and not f.name.endswith((".min.js", ".min.css", ".d.ts")):
                yield f


def waivers(lines):
    out = {}
    for i, line in enumerate(lines):
        for m in IGNORE.finditer(line):
            out.setdefault(i, []).append((m.group(1), (m.group(3) or "").strip()))
    return out


def scan(paths):
    findings, motion_files, reduced = [], [], False
    for f in files_under(paths):
        try:
            text = f.read_text(encoding="utf-8", errors="replace")[:MAX_BYTES]
        except OSError:
            continue
        lines = text.splitlines()
        waived = waivers(lines)
        markup = f.suffix.lower() in MARKUP
        token_file = bool(TOKEN_FILE.search(str(f)))
        if REDUCED_MOTION.search(text):
            reduced = True
        if MOTION.search(text):
            motion_files.append(str(f))

        def add(rule, tier, desc, lineno, snippet):
            near = waived.get(lineno, []) + waived.get(lineno - 1, [])
            for rid, reason in near:
                if rid == rule:
                    if not reason:
                        findings.append(dict(rule="waiver-without-reason", tier="FLOOR", file=str(f), line=lineno + 1,
                                             message=f"ui-floor-ignore {rule} has no reason", snippet=snippet))
                    return
            findings.append(dict(rule=rule, tier=tier, file=str(f), line=lineno + 1, message=desc, snippet=snippet))

        for rule, tier, desc, pat, scope in RULES:
            if scope == "markup" and not markup:
                continue
            if rule == "literal-color" and token_file:
                continue
            for i, line in enumerate(lines):
                if "ui-floor-ignore" in line and not pat.search(IGNORE.sub("", line)):
                    continue
                if pat.search(line):
                    add(rule, tier, desc, i, line.strip()[:160])
        if OUTLINE_NONE.search(text) and not FOCUS_VISIBLE.search(text):
            for i, line in enumerate(lines):
                if OUTLINE_NONE.search(line):
                    add("focus-removed", "FLOOR", "outline removed with no focus or focus-visible style in this file",
                        i, line.strip()[:160])
    if motion_files and not reduced:
        findings.append(dict(rule="no-reduced-motion", tier="FLOOR", file=motion_files[0], line=0,
                             message=f"motion in {len(motion_files)} file(s) and no prefers-reduced-motion fallback anywhere",
                             snippet=""))
    return findings


def main(argv=None):
    ap = argparse.ArgumentParser(description="Deterministic UI floor and reflex checks (read-only).")
    sub = ap.add_subparsers(dest="cmd")
    s = sub.add_parser("scan", help="scan files or folders")
    s.add_argument("paths", nargs="*")
    s.add_argument("--json", metavar="FILE", help="also write findings as JSON")
    s.add_argument("--strict", action="store_true", help="reflex findings also fail the run")
    s.add_argument("--list-rules", action="store_true")
    d = sub.add_parser("removed", help="what a change deleted and did not replace")
    d.add_argument("paths", nargs="*")
    d.add_argument("--base", default="HEAD", help="git ref to compare with (default HEAD)")
    d.add_argument("--accept", action="append", default=[], help="'signal: reason' for a loss that is intended")
    d.add_argument("--approved", help="file of owner-approved exceptions; its 'accept signal: reason' lines count")
    args = ap.parse_args(argv)
    if args.cmd == "removed":
        return cmd_removed(args)
    if args.cmd != "scan":
        ap.print_help()
        return 2
    if args.list_rules:
        for rule, tier, desc, _, _ in RULES:
            print(f"{tier:6} {rule:20} {desc}")
        print(f"{'FLOOR':6} {'focus-removed':20} outline removed with no focus style in the same file")
        print(f"{'FLOOR':6} {'no-reduced-motion':20} motion with no prefers-reduced-motion fallback")
        print(f"{'FLOOR':6} {'waiver-without-reason':20} ui-floor-ignore with no reason")
        return 0
    if not args.paths:
        print("ui_check: give at least one file or folder", file=sys.stderr)
        return 2
    missing = [p for p in args.paths if not Path(p).exists()]
    if missing:
        print(f"ui_check: no such path: {', '.join(missing)}", file=sys.stderr)
        return 2
    findings = scan(args.paths)
    floor = [x for x in findings if x["tier"] == "FLOOR"]
    reflex = [x for x in findings if x["tier"] == "REFLEX"]
    for title, group in (("FLOOR (never ships)", floor), ("REFLEX (overrule only with a reason)", reflex)):
        if group:
            print(f"## {title}: {len(group)}")
            for x in group:
                where = f"{x['file']}:{x['line']}" if x["line"] else x["file"]
                print(f"- {x['rule']} {where}: {x['message']}" + (f"\n    {x['snippet']}" if x["snippet"] else ""))
    print(f"ui_check: {len(floor)} floor, {len(reflex)} reflex. Mechanical checks only; contrast, overflow "
          f"and layout need a rendered look.")
    if args.json:
        Path(args.json).write_text(json.dumps({"floor": floor, "reflex": reflex}, indent=2), encoding="utf-8")
    return 1 if floor or (args.strict and reflex) else 0


if __name__ == "__main__":
    sys.exit(main())
