#!/usr/bin/env python3
"""design_read.py: record the design a project really has, then prove what a revamp kept.

read     lists the colours, fonts, type sizes, corner radii, shadows, motion timings,
         breakpoints, tokens and pages found in the source, with how often each is used,
         and points out near-duplicate colours.
compare  checks an "after" record against a "before" one, for the choice the owner made:
           keep     same colours and fonts, new layout and flow: any new colour or font fails
           upgrade  same look and same flow, better made: any new colour or font fails, and
                    growing the number of sizes, radii or shadows is reported
           new      a new direction: old brand colours or fonts left behind fail
         In every choice, a page that disappeared fails (use --moved OLD=NEW for a redirect).

Colours in hex, rgb(), hsl(), oklch() and bare HSL tokens are compared as hex, so changing the
notation is not a change of colour. Transparency is ignored: 10% ink is still ink.
It reads source text, not a rendered page. For a site with no source, run read_page.js in the
browser and compare those records with each other.

Usage:
  design_read.py read <path> [...] [--json FILE] [--map .overseer/project-map.json]
  design_read.py compare BEFORE.json AFTER.json --choice keep|upgrade|new [--allow VALUE ...] [--moved OLD=NEW ...]
                         [--approved team/revamp/APPROVED.txt]
The approvals file holds the owner's exceptions, one per line, each with a reason:
  allow #0f766e: owner asked for a success colour
  moved /pricing.html=/plans.html: merged, redirect added
Exit: 0 fine, 1 the choice was not honoured, 2 bad usage. Python 3 standard library only, read-only.
"""
import argparse
import colorsys
import json
import math
import re
import sys
from collections import Counter
from pathlib import Path

EXTS = {".css", ".scss", ".sass", ".less", ".html", ".htm", ".jsx", ".tsx", ".js", ".ts", ".mjs", ".cjs",
        ".vue", ".svelte", ".astro", ".mdx", ".liquid", ".php", ".erb"}
SKIP_DIRS = {"node_modules", "dist", "build", "out", "coverage", "vendor", "storybook-static", "team", "tests", "__tests__"}
MAX_BYTES = 400_000
HUES = ("slate|gray|grey|zinc|neutral|stone|red|orange|amber|yellow|lime|green|emerald|teal|cyan|sky|blue|indigo|violet|"
        "purple|fuchsia|pink|rose")
GENERIC = {"serif", "sans-serif", "monospace", "cursive", "fantasy", "system-ui", "ui-sans-serif", "ui-serif", "ui-monospace",
           "ui-rounded", "inherit", "initial", "unset", "revert", "-apple-system", "blinkmacsystemfont", "emoji", "math", "none"}
NUM = r"-?[\d.]+(?:e-?\d+)?"
HEX = re.compile(r"(?<![\w&/#-])#([0-9a-fA-F]{8}|[0-9a-fA-F]{6}|[0-9a-fA-F]{3,4})\b(?![\w-])")
RGB = re.compile(rf"\brgba?\(\s*({NUM})(%?)[\s,]+({NUM})%?[\s,]+({NUM})%?")
HSL = re.compile(rf"\bhsla?\(\s*({NUM})(?:deg)?[\s,]+({NUM})%[\s,]+({NUM})%")
OKLCH = re.compile(rf"\boklch\(\s*({NUM})(%?)\s+({NUM})\s+({NUM})")
TW_COLOR = re.compile(rf"\b(?:bg|text|border|from|via|to|ring|fill|stroke|outline|accent|decoration|divide|caret|shadow)-((?:{HUES})-(?:50|[1-9]00|950))\b")
TOKEN = re.compile(r"(?<![\w-])(--[\w-]+)\s*:\s*([^;}\n]+)")
BARE_HSL = re.compile(rf"^({NUM})(?:deg)?\s+({NUM})%\s+({NUM})%$")
IMPORT_FONT = re.compile(r"import\s*\{([^}]+)\}\s*from\s*['\"]next/font/google['\"]")
GOOGLE = re.compile(r"fonts\.googleapis\.com/css2?\?([^\"')\s]+)")
SCALARS = {
    "sizes": [re.compile(r"(?:font-size|fontSize)\s*:\s*['\"]?([^;}'\",\n]+)"), re.compile(r"(?<![\w-])(text-(?:xs|sm|base|lg|xl|[2-9]xl|\[\d[^\]]*\]))")],
    "radii": [re.compile(r"(?:border-radius|borderRadius)\s*:\s*['\"]?([^;}'\",\n]+)"), re.compile(r"(?<![\w-])(rounded(?:-(?:none|xs|sm|md|lg|xl|[234]xl|full|\[[^\]]+\]))?)(?![\w-])")],
    "shadows": [re.compile(r"box-shadow\s*:\s*([^;}\n]+)"), re.compile(r"(?<![\w-])(shadow-(?:2xs|xs|sm|md|lg|xl|2xl|inner|\[[^\]]+\]))")],
    "timings": [re.compile(r"(?:transition|animation)[\w-]*\s*:[^;}\n]*?\b(\d*\.?\d+m?s)\b"), re.compile(r"(?<![\w-])(duration-\d+)\b")],
    "breakpoints": [re.compile(r"@media[^{]*?width\s*(?::|[<>]=?)\s*([\d.]+(?:px|r?em))")],
}


def to_hex(r, g, b):
    return "#" + "".join(f"{max(0, min(255, round(c))):02x}" for c in (r, g, b))


def from_hsl(h, s, l):
    return to_hex(*(255 * c for c in colorsys.hls_to_rgb((h % 360) / 360, min(l, 100) / 100, min(s, 100) / 100)))


def from_oklch(l, c, h):
    a, b = c * math.cos(math.radians(h)), c * math.sin(math.radians(h))
    x, y, z = ((l + p * a + q * b) ** 3 for p, q in ((0.3963377774, 0.2158037573), (-0.1055613458, -0.0638541728), (-0.0894841775, -1.2914855480)))
    linear = (4.0767416621 * x - 3.3077115913 * y + 0.2309699292 * z, -1.2684380046 * x + 2.6097574011 * y - 0.3413193965 * z,
              -0.0041960863 * x - 0.7034186147 * y + 1.7076147010 * z)
    return to_hex(*(255 * (12.92 * v if v <= 0.0031308 else 1.055 * v ** (1 / 2.4) - 0.055) for v in (max(0, n) for n in linear)))


def is_selector(line, end):
    """True when a #word on this line is a CSS id (#fade { ... }), not a colour."""
    rest = line[end:]
    brace = rest.find("{")
    return (brace != -1 and ":" not in line[:end] and ";" not in rest[:brace]) or bool(re.match(r"^\s*#[\w-]+\s*,?\s*$", line)) \
        or bool(re.match(r"\s*[.>+~:]", rest))


def colours(text):
    text = re.sub(r"(?:href|xlink:href|id|for|to)\s*=\s*\{?[\"'][^\"']*#[^\"']*[\"']", "", text)
    text = re.sub(r"url\(\s*['\"]?#[^)]*\)", "", text)
    found = []
    for line in text.splitlines():
        for m in HEX.finditer(line):
            if not is_selector(line, m.end()):
                h = m.group(1).lower()
                found.append("#" + ("".join(c * 2 for c in h[:3]) if len(h) < 6 else h[:6]))
    for m in RGB.finditer(text):
        scale = 2.55 if m.group(2) else 1
        found.append(to_hex(*(float(m.group(i)) * scale for i in (1, 3, 4))))
    found += [from_hsl(*map(float, m.groups())) for m in HSL.finditer(text)]
    found += [from_oklch(float(m.group(1)) / (100 if m.group(2) else 1), float(m.group(3)), float(m.group(4))) for m in OKLCH.finditer(text)]
    for m in TOKEN.finditer(text):
        bare = BARE_HSL.match(m.group(2).strip())
        if bare:
            found.append(from_hsl(*map(float, bare.groups())))
    return found + ["tailwind " + m.group(1).replace("grey", "gray") for m in TW_COLOR.finditer(text)]


def first_family(value):
    name = value.split(",")[0].strip().strip("'\"` ").strip()
    if not name or name.lower() in GENERIC or not re.match(r"^[A-Za-z][\w .&-]*$", name):
        return None
    return name


def fonts(text):
    out = []
    for m in re.finditer(r"(?:font-family|(?<![\w-])--font-(?!size|weight|feature)[\w-]+)\s*:\s*([^;}\n]+)|fontFamily\s*:\s*(['\"][^\n;}]+)", text):
        out.append(first_family(m.group(1) or m.group(2)))
    for block in re.findall(r"fontFamily\s*:\s*\{([^}]*)\}", text):
        out += [first_family(q) for q in re.findall(r"\[\s*['\"]([^'\"]+)['\"]", block)]
    for names in IMPORT_FONT.findall(text):
        out += [first_family(n.split(" as ")[0].strip().replace("_", " ")) for n in names.split(",") if n.strip()]
    for query in GOOGLE.findall(text):
        out += [first_family(n.replace("+", " ").split(":")[0]) for n in re.findall(r"family=([^&]+)", query) for n in n.split("|")]
    return [f for f in out if f]


def files_under(paths):
    for p in map(Path, paths):
        if p.is_file():
            yield p, p.parent
            continue
        for f in sorted(p.rglob("*")):
            parts = f.relative_to(p).parts
            if f.is_file() and f.suffix.lower() in EXTS and not any(x in SKIP_DIRS or x.startswith(".") for x in parts[:-1]) \
                    and not f.name.endswith((".min.js", ".min.css", ".d.ts")) and not re.search(r"\.(test|spec|stories)\.", f.name):
                yield f, p


def read(paths, project_map=None):
    counts = {k: Counter() for k in ("colors", "fonts", *SCALARS)}
    tokens, pages, n = {}, set(), 0
    for f, base in files_under(paths):
        try:
            text = f.read_text(encoding="utf-8", errors="replace")[:MAX_BYTES]
        except OSError:
            continue
        n += 1
        text = re.sub(r"/\*.*?\*/|<!--.*?-->", "", text, flags=re.S)
        counts["colors"].update(colours(text))
        counts["fonts"].update(fonts(text))
        for key, patterns in SCALARS.items():
            for pat in patterns:
                counts[key].update(v.strip() for v in pat.findall(text) if "var(" not in v and v.strip() not in ("inherit", "none", "0"))
        if f.suffix.lower() in (".css", ".scss", ".less", ".html", ".vue", ".svelte", ".astro", ".liquid"):
            tokens.update({k: v.strip() for k, v in TOKEN.findall(text)})
        if f.suffix.lower() in (".html", ".htm"):
            pages.add("/" + re.sub(r"(^|/)index\.html?$", r"\1", f.relative_to(base).as_posix()))
    if project_map:
        data = json.loads(Path(project_map).read_text(encoding="utf-8"))
        pages |= {r["path"] for r in data.get("routes", []) if r.get("path") and r.get("method", "PAGE").upper() in ("PAGE", "GET", "VIEW")}
    out = {"source": "files", "files": n, **{k: dict(c.most_common()) for k, c in counts.items()}, "tokens": tokens, "pages": sorted(pages)}
    out["near_duplicates"] = near(out["colors"])
    return out


def rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def near(cols, limit=14):
    hexes, seen, groups = [c for c in cols if c.startswith("#")], set(), []
    for c in hexes:
        if c in seen:
            continue
        twins = [d for d in hexes if d != c and d not in seen and math.dist(rgb(c), rgb(d)) <= limit]
        if twins:
            groups.append([c, *twins])
            seen |= {c, *twins}
    return groups


def neutral(c):
    if c.startswith("tailwind "):
        return bool(re.match(r"tailwind (slate|gray|zinc|neutral|stone)-", c))
    return max(rgb(c)) - min(rgb(c)) <= 14


def show(d):
    print(f"# The design as it is ({d['files']} files)\n")
    for key, title in (("colors", "Colours"), ("fonts", "Fonts"), ("sizes", "Type sizes"), ("radii", "Corner radii"),
                       ("shadows", "Shadows"), ("timings", "Motion timings"), ("breakpoints", "Breakpoints")):
        items = list(d[key].items())
        more = f", and {len(items) - 12} more" if len(items) > 12 else ""
        print(f"- **{title}** ({len(items)}): " + (", ".join(f"{k} x{v}" for k, v in items[:12]) + more if items else "none found"))
    print(f"- **Tokens** ({len(d['tokens'])}): " + (", ".join(list(d["tokens"])[:12]) or "none: values are written straight into components"))
    print(f"- **Pages** ({len(d['pages'])}): " + (", ".join(d["pages"][:20]) or "none found; pass --map with the project map"))
    if d["near_duplicates"]:
        print("\nColours so close they are probably one colour:")
        for g in d["near_duplicates"][:10]:
            print(f"- {', '.join(g)}")


def compare(before, after, choice, allow, moved):
    fails, notes = [], []
    allow = {a.lower() for a in allow}
    allowed = lambda v: v.lower() in allow or v in ("#ffffff", "#000000")
    for key, one in (("colors", "colour"), ("fonts", "font")):
        old, new = set(before[key]), set(after[key])
        if choice == "new":
            left = sorted(v for v in old & new if not allowed(v) and not (key == "colors" and neutral(v)))
            fails += [f"old {one} still in use: {v} (x{after[key][v]})" for v in left]
        else:
            fails += [f"new {one} that was not in the design: {v} (x{after[key][v]})" for v in sorted(new - old) if not allowed(v)]
            gone = sorted(v for v in old - new if key == "fonts" or not neutral(v))
            notes += [f"{one} no longer used: {v}" for v in gone]
    pages = {p.rstrip("/") or "/" for p in after["pages"]}
    for page in sorted({p.rstrip("/") or "/" for p in before["pages"]} - pages):
        target = moved.get(page)
        if target and (target.rstrip("/") or "/") in pages:
            notes.append(f"{page} moved to {target}: confirm the redirect works")
        else:
            fails.append(f"page disappeared: {page}")
    if choice == "upgrade":
        for key, title in (("sizes", "type sizes"), ("radii", "corner radii"), ("shadows", "shadows")):
            a, b = len(before[key]), len(after[key])
            if b > a:
                notes.append(f"more {title} than before ({a} to {b}); an upgrade usually ends with fewer")
    return fails, notes


def approvals(path):
    """Exceptions the owner approved. A line with no reason is refused, so nothing slips in quietly."""
    allow, moved = [], []
    if not path or not Path(path).is_file():
        return allow, moved
    for n, line in enumerate(Path(path).read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip() or line.lstrip().startswith(("# ", "accept ")):
            continue
        m = re.match(r"^(allow|moved)\s+(.+?):\s+(\S.*)$", line.strip())
        if not m:
            raise ValueError(f"{path} line {n} needs 'allow VALUE: reason' or 'moved OLD=NEW: reason'")
        (allow if m.group(1) == "allow" else moved).append(m.group(2).strip())
    return allow, moved


def main(argv=None):
    ap = argparse.ArgumentParser(description="Record a project's real design, then prove what a revamp kept.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("read")
    r.add_argument("paths", nargs="+")
    r.add_argument("--json")
    r.add_argument("--map", help="project-map.json, for the list of pages")
    c = sub.add_parser("compare")
    c.add_argument("before")
    c.add_argument("after")
    c.add_argument("--choice", required=True, choices=["keep", "upgrade", "new"])
    c.add_argument("--allow", action="append", default=[], help="a colour or font the owner approved")
    c.add_argument("--moved", action="append", default=[], help="OLD=NEW page path")
    c.add_argument("--approved", help="file of exceptions the owner approved, each with a reason")
    a = ap.parse_args(argv)
    try:
        if a.cmd == "read":
            missing = [p for p in a.paths if not Path(p).exists()]
            if missing:
                raise ValueError(f"no such path: {', '.join(missing)}")
            data = read(a.paths, a.map)
            if a.json:
                Path(a.json).parent.mkdir(parents=True, exist_ok=True)
                Path(a.json).write_text(json.dumps(data, indent=2), encoding="utf-8")
            show(data)
            if not data["files"]:
                raise ValueError("no style or page files found there, so there is nothing to compare later")
            return 0
        before, after = (json.loads(Path(p).read_text(encoding="utf-8")) for p in (a.before, a.after))
        if before.get("source") != after.get("source"):
            raise ValueError("one record came from files and the other from a rendered page; compare like with like")
        if not before["colors"] and not before["fonts"]:
            raise ValueError("the before record is empty, so this comparison would prove nothing")
        allow, moved_pages = approvals(a.approved)
        allow, moved_pages = allow + a.allow, moved_pages + a.moved
        if any("=" not in m for m in moved_pages):
            raise ValueError("--moved needs OLD=NEW")
        moved = {k.rstrip("/") or "/": v for k, v in (m.split("=", 1) for m in moved_pages)}
        fails, notes = compare(before, after, a.choice, allow, moved)
    except (OSError, ValueError, KeyError) as e:
        print(f"design_read: {e}", file=sys.stderr)
        return 2
    for title, items in (("Not honoured", fails), ("Worth knowing", notes)):
        if items:
            print(f"## {title}\n" + "\n".join(f"- {i}" for i in items))
    print(f"design_read: choice '{a.choice}' " + (f"broken in {len(fails)} place(s)" if fails else "honoured"))
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
