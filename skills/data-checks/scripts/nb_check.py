#!/usr/bin/env python3
"""nb_check.py: read-only hygiene checks for Jupyter notebooks.

A notebook that cannot be rerun top to bottom is not evidence. This checks the
committed .ipynb files and reports:
  FLOOR  exit code 1: secrets in code or outputs, cells run out of order or not
         at all, error outputs committed, absolute personal paths, credentials
         in connection strings
  WARN   reported only: large outputs, installs inside the notebook, no
         narrative (markdown) at all, data-looking outputs committed

It never prints a secret: findings name the cell and the kind of secret only.
It never runs a notebook.

Usage:
  nb_check.py <notebook or folder> [...] [--json FILE] [--strict] [--max-output-kb N]
Exit: 0 clean (or warnings only), 1 floor findings (or any with --strict), 2 bad usage.
Python 3 standard library only.
"""
import argparse
import json
import re
import sys
from pathlib import Path

SKIP_DIRS = {".git", "node_modules", ".venv", "venv", ".ipynb_checkpoints", "site-packages", ".tox", "build", "dist"}
SECRETS = {
    "AWS access key": re.compile(r"\b(AKIA|ASIA)[0-9A-Z]{16}\b"),
    "private key": re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    "GitHub token": re.compile(r"\bgh[pousr]_[A-Za-z0-9]{30,}\b"),
    "Slack token": re.compile(r"\bxox[abprs]-[A-Za-z0-9-]{10,}"),
    "API key": re.compile(r"\b(sk|rk)[-_](live|test|proj|ant)?[-_]?[A-Za-z0-9]{20,}\b"),
    "Google API key": re.compile(r"\bAIza[0-9A-Za-z_-]{35}\b"),
    "password or token assigned in code": re.compile(
        r"(?i)\b(password|passwd|pwd|secret|token|api_?key|access_?key)\s*[=:]\s*['\"][^'\"\s{}$]{6,}['\"]"),
}
CONN_CREDS = re.compile(r"\b[a-z][a-z0-9+]*://[^\s:/@'\"]+:[^\s@'\"{}$]{3,}@", re.I)
PERSONAL_PATH = re.compile(r"(/Users/[^/\s'\"]+/|/home/[^/\s'\"]+/|[A-Za-z]:\\\\?Users\\\\?[^\\\s'\"]+)")
INSTALL = re.compile(r"^\s*[!%]\s*(pip|conda|mamba|uv)\s+install\b", re.M)


def notebooks(paths):
    for p in paths:
        p = Path(p)
        if p.is_file() and p.suffix == ".ipynb":
            yield p
        elif p.is_dir():
            for f in sorted(p.rglob("*.ipynb")):
                if not (SKIP_DIRS & set(f.parts)):
                    yield f


def text_of(value):
    return "".join(value) if isinstance(value, list) else str(value or "")


def output_text(out):
    parts = [text_of(out.get("text"))]
    data = out.get("data") or {}
    for key in ("text/plain", "text/html", "text/markdown"):
        parts.append(text_of(data.get(key)))
    parts += [text_of(out.get("evalue")), "\n".join(out.get("traceback") or [])]
    return "\n".join(parts)


def check(path, max_output_kb):
    findings = []

    def add(tier, rule, cell, message):
        findings.append({"tier": tier, "rule": rule, "file": str(path), "cell": cell, "message": message})

    try:
        nb = json.loads(path.read_text(encoding="utf-8", errors="replace"))
        if isinstance(nb, dict) and "worksheets" in nb and "cells" not in nb:
            add("WARN", "old-format", 0, f"notebook format {nb.get('nbformat', '?')} is not checked; upgrade it with "
                                         "`jupyter nbconvert --to notebook --inplace`")
            return findings
        cells = nb["cells"]
    except (OSError, ValueError, KeyError, TypeError):
        add("FLOOR", "unreadable", 0, "not a readable notebook (invalid JSON or no cells)")
        return findings

    code_cells = [(i + 1, c) for i, c in enumerate(cells) if c.get("cell_type") == "code" and text_of(c.get("source")).strip()]
    counts = [c.get("execution_count") for _, c in code_cells]
    ran = [n for n in counts if n is not None]
    if ran:
        if any(n is None for n in counts):
            first = next(i for (i, c), n in zip(code_cells, counts) if n is None)
            add("FLOOR", "not-run", first, "some code cells were never run; restart and run all before committing")
        if ran != sorted(ran) or len(set(ran)) != len(ran):
            idx = next(i for i in range(1, len(ran)) if ran[i] <= ran[i - 1])
            add("FLOOR", "out-of-order", code_cells[counts.index(ran[idx])][0],
                "cells were run out of order; the saved results may not come from the code as written")
        elif ran[0] != 1 or ran[-1] - ran[0] + 1 != len(ran):
            add("WARN", "partial-rerun", code_cells[0][0], "execution counts have gaps; it was not run top to bottom in one go")

    markdown = sum(1 for c in cells if c.get("cell_type") == "markdown" and text_of(c.get("source")).strip())
    if code_cells and not markdown:
        add("WARN", "no-narrative", 0, "no markdown cells: say what question each part answers")

    total_out = 0
    for i, cell in enumerate(cells, 1):
        src = text_of(cell.get("source"))
        outs = cell.get("outputs") or []
        out_text = "\n".join(output_text(o) for o in outs)
        size = len(json.dumps(outs))
        total_out += size
        for label, pat in SECRETS.items():
            if pat.search(src):
                add("FLOOR", "secret", i, f"{label} in the code; move it to an environment variable and rotate it")
            if pat.search(out_text):
                add("FLOOR", "secret-in-output", i, f"{label} printed in an output; clear the output and rotate it")
        if CONN_CREDS.search(src) or CONN_CREDS.search(out_text):
            add("FLOOR", "connection-credentials", i, "username and password inside a connection string")
        if PERSONAL_PATH.search(src):
            add("FLOOR", "personal-path", i, "absolute path on one person's machine; use a path relative to the project or a setting")
        if any(o.get("output_type") == "error" for o in outs):
            add("FLOOR", "error-output", i, "an error output is saved in the notebook")
        if INSTALL.search(src):
            add("WARN", "install-in-notebook", i, "installs packages from inside the notebook; pin them in requirements instead")
        if size > max_output_kb * 1024:
            add("WARN", "large-output", i, f"output is {size // 1024} KB; clear it or write it to a file")
        if any("text/html" in (o.get("data") or {}) and "<table" in text_of((o.get("data") or {}).get("text/html"))
               for o in outs) and size > 20 * 1024:
            add("WARN", "data-in-output", i, "a large table is saved in the outputs; real rows may hold personal data")
    if total_out > 5 * max_output_kb * 1024:
        add("WARN", "heavy-notebook", 0, f"outputs total {total_out // 1024} KB; strip outputs before committing (nbstripout)")
    return findings


def main(argv=None):
    ap = argparse.ArgumentParser(description="Read-only hygiene checks for Jupyter notebooks.")
    ap.add_argument("paths", nargs="*")
    ap.add_argument("--json", metavar="FILE")
    ap.add_argument("--strict", action="store_true", help="warnings also fail the run")
    ap.add_argument("--max-output-kb", type=int, default=200)
    args = ap.parse_args(argv)
    if not args.paths:
        ap.print_usage(sys.stderr)
        return 2
    missing = [p for p in args.paths if not Path(p).exists()]
    if missing:
        print(f"nb_check: no such path: {', '.join(missing)}", file=sys.stderr)
        return 2
    findings, n = [], 0
    for nb in notebooks(args.paths):
        n += 1
        findings += check(nb, args.max_output_kb)
    floor = [f for f in findings if f["tier"] == "FLOOR"]
    warn = [f for f in findings if f["tier"] == "WARN"]
    for title, group in (("FLOOR (fix before committing)", floor), ("WARN", warn)):
        if group:
            print(f"## {title}: {len(group)}")
            for f in group:
                where = f"{f['file']} cell {f['cell']}" if f["cell"] else f["file"]
                print(f"- {f['rule']} {where}: {f['message']}")
    print(f"nb_check: {n} notebook(s), {len(floor)} floor, {len(warn)} warn.")
    if args.json:
        Path(args.json).write_text(json.dumps({"floor": floor, "warn": warn}, indent=2), encoding="utf-8")
    return 1 if floor or (args.strict and warn) else 0


if __name__ == "__main__":
    sys.exit(main())
