#!/usr/bin/env python3
"""data_check.py: machine-decidable checks on query results exported as CSV.

Warehouse-agnostic: export the result with the project's own tool (dbt show,
bq, snowsql, psql \\copy, duckdb, pandas .to_csv), then:

  diff    <old.csv> <new.csv> [--key a,b] [--tolerance 1e-9] [--ignore c,d]
          Did a refactor change the data? Columns, row counts, duplicate keys,
          keys only on one side, changed values per column, numeric totals.
  profile <file.csv>
          Rows, and per column: empty values, distinct count, numeric min,
          max and sum. Never prints text values, so it is safe on personal data.
  assert  <file.csv> [--rows N | --rows MIN:MAX] [--unique a,b] [--not-null a,b]
          [--expect 'sum(amount)=1043.5' ...] [--tolerance 0.005]
          Turn a headline number or a data contract into exit 0 or 1.
          Expressions: count=N, sum(col)=X, min(col)=X, max(col)=X, col=X
          (col=X needs a one-row file).

Exit: 0 pass, 1 a check failed or the files differ, 2 bad usage or unreadable file.
Key examples printed by diff are capped at five per kind; --no-examples hides them.
Python 3 standard library only.
"""
import argparse
import csv
import json
import math
import re
import sys
from pathlib import Path

NULLS = {"", "null", "none", "nan", "na", "n/a", "\\n"}
csv.field_size_limit(10_000_000)


class UsageError(Exception):
    pass


def load(path):
    p = Path(path)
    if not p.is_file():
        raise UsageError(f"no such file: {path}")
    with p.open(newline="", encoding="utf-8-sig", errors="replace") as fh:
        sample = fh.read(65536)
        fh.seek(0)
        try:
            dialect = csv.Sniffer().sniff(sample, delimiters=",;\t|")
        except csv.Error:
            dialect = csv.excel
        reader = csv.DictReader(fh, dialect=dialect)
        rows = list(reader)
        return list(reader.fieldnames or []), rows


def num(value):
    if value is None or value.strip().lower() in NULLS:
        return None
    try:
        x = float(value.replace(",", "") if re.fullmatch(r"-?\d{1,3}(,\d{3})+(\.\d+)?", value.strip()) else value)
    except ValueError:
        return None
    return x if math.isfinite(x) else None


def is_null(value):
    return value is None or value.strip().lower() in NULLS


def same(a, b, tol):
    if a == b:
        return True
    x, y = num(a or ""), num(b or "")
    if x is not None and y is not None:
        return abs(x - y) <= tol * max(1.0, abs(x), abs(y))
    return is_null(a) and is_null(b)


def numeric_columns(cols, rows):
    out = []
    for c in cols:
        vals = [r.get(c) for r in rows if not is_null(r.get(c))]
        if vals and all(num(v) is not None for v in vals):
            out.append(c)
    return out


def keyed(rows, keys):
    index, dupes = {}, set()
    for r in rows:
        k = tuple(r.get(c, "") for c in keys)
        if k in index:
            dupes.add(k)
        index[k] = r
    return index, dupes


def diff(args):
    cols_a, a = load(args.old)
    cols_b, b = load(args.new)
    ignore = set(filter(None, (args.ignore or "").split(",")))
    keys = [k for k in (args.key or "").split(",") if k]
    report, failed = [], False

    def say(line, fail=True):
        nonlocal failed
        report.append(line)
        failed = failed or fail

    only_a = [c for c in cols_a if c not in cols_b and c not in ignore]
    only_b = [c for c in cols_b if c not in cols_a and c not in ignore]
    if only_a:
        say(f"- columns removed: {', '.join(only_a)}")
    if only_b:
        say(f"- columns added: {', '.join(only_b)}")
    shared = [c for c in cols_a if c in cols_b and c not in ignore and c not in keys]
    if len(a) != len(b):
        say(f"- row count: {len(a)} -> {len(b)} ({len(b) - len(a):+d})")
    missing_keys = [k for k in keys if k not in cols_a or k not in cols_b]
    if missing_keys:
        raise UsageError(f"key column not in both files: {', '.join(missing_keys)}")
    if keys:
        ia, da = keyed(a, keys)
        ib, db = keyed(b, keys)
        for label, d in (("old", da), ("new", db)):
            if d:
                say(f"- duplicate keys in {label}: {len(d)}" + ex(sorted(d), args))
        gone, new = sorted(set(ia) - set(ib)), sorted(set(ib) - set(ia))
        if gone:
            say(f"- keys only in old: {len(gone)}" + ex(gone, args))
        if new:
            say(f"- keys only in new: {len(new)}" + ex(new, args))
        changed = {}
        for k in set(ia) & set(ib):
            for c in shared:
                if not same(ia[k].get(c), ib[k].get(c), args.tolerance):
                    changed.setdefault(c, []).append(k)
        for c, ks in sorted(changed.items()):
            say(f"- column `{c}` changed in {len(ks)} row(s)" + ex(sorted(ks), args))
    else:
        def canon(r):
            return tuple(r.get(c, "") for c in shared)
        ca, cb = sorted(map(canon, a)), sorted(map(canon, b))
        if len(ca) == len(cb):
            mismatched = sum(1 for x, y in zip(ca, cb) if not all(same(p, q, args.tolerance) for p, q in zip(x, y)))
        else:
            mismatched = abs(len(ca) - len(cb))
        if mismatched:
            say(f"- {mismatched} row(s) differ (no --key given, compared as sorted rows; add --key to see which)")
    for c in numeric_columns(shared, a + b):
        sa = sum(num(r.get(c)) or 0 for r in a)
        sb = sum(num(r.get(c)) or 0 for r in b)
        if not math.isclose(sa, sb, rel_tol=args.tolerance, abs_tol=args.tolerance):
            say(f"- total of `{c}`: {sa:.6g} -> {sb:.6g} ({sb - sa:+.6g})", fail=False)
    print(f"## diff {args.old} -> {args.new}")
    print("\n".join(report) if report else "- identical within tolerance")
    return 1 if failed else 0


def ex(keys, args):
    if args.no_examples or not keys:
        return ""
    return "; e.g. " + ", ".join("/".join(k) for k in keys[:5])


def profile(args):
    cols, rows = load(args.file)
    out = {"file": args.file, "rows": len(rows), "columns": {}}
    for c in cols:
        vals = [r.get(c) for r in rows]
        present = [v for v in vals if not is_null(v)]
        info = {"empty": len(vals) - len(present), "distinct": len(set(present))}
        nums = [num(v) for v in present]
        if present and all(n is not None for n in nums):
            info.update(min=min(nums), max=max(nums), sum=sum(nums))
        out["columns"][c] = info
    if args.json:
        print(json.dumps(out, indent=2))
        return 0
    print(f"## {args.file}: {len(rows)} rows, {len(cols)} columns")
    for c, i in out["columns"].items():
        pct = 100 * i["empty"] / len(rows) if rows else 0
        extra = f"; min {i['min']:.6g}, max {i['max']:.6g}, sum {i['sum']:.6g}" if "sum" in i else ""
        unique = " (unique)" if rows and i["distinct"] == len(rows) else ""
        print(f"- `{c}`: {i['empty']} empty ({pct:.1f}%), {i['distinct']} distinct{unique}{extra}")
    return 0


EXPR = re.compile(r"^\s*(?:(count)|(sum|min|max)\(\s*([\w .-]+?)\s*\)|([\w .-]+?))\s*=\s*(-?[\d.eE+-]+)\s*$")


def assert_(args):
    cols, rows = load(args.file)
    failures = []
    if args.rows:
        lo, _, hi = args.rows.partition(":")
        lo_n = int(lo) if lo else 0
        hi_n = int(hi) if hi else (lo_n if not _ else None)
        if len(rows) < lo_n or (hi_n is not None and len(rows) > hi_n):
            failures.append(f"rows: expected {args.rows}, got {len(rows)}")
    for c in filter(None, (args.unique or "").split(",")):
        if c not in cols:
            raise UsageError(f"no column `{c}`")
    if args.unique:
        keys = [c for c in args.unique.split(",") if c]
        _, dupes = keyed(rows, keys)
        if dupes:
            failures.append(f"unique({','.join(keys)}): {len(dupes)} duplicate key(s)")
    for c in filter(None, (args.not_null or "").split(",")):
        if c not in cols:
            raise UsageError(f"no column `{c}`")
        empty = sum(1 for r in rows if is_null(r.get(c)))
        if empty:
            failures.append(f"not_null({c}): {empty} empty value(s)")
    for e in args.expect or []:
        m = EXPR.match(e)
        if not m:
            raise UsageError(f"cannot read --expect '{e}' (use count=N, sum(col)=X, min(col)=X, max(col)=X or col=X)")
        count, fn, fcol, col, want = m.groups()
        want = float(want)
        if count:
            got = float(len(rows))
        else:
            c = fcol or col
            if c not in cols:
                raise UsageError(f"no column `{c}`")
            vals = [num(r.get(c)) for r in rows if not is_null(r.get(c))]
            if None in vals:
                failures.append(f"{e}: column `{c}` is not numeric")
                continue
            if fn:
                got = {"sum": sum, "min": min, "max": max}[fn](vals) if vals else float("nan")
            elif len(rows) != 1:
                failures.append(f"{e}: `{c}=X` needs a one-row file, got {len(rows)} rows (use sum, min or max)")
                continue
            else:
                got = vals[0] if vals else float("nan")
        if not math.isclose(got, want, rel_tol=args.tolerance, abs_tol=args.tolerance):
            failures.append(f"{e}: got {got:.10g}")
    print(f"## assert {args.file}: {len(rows)} rows")
    print("\n".join(f"- FAIL {f}" for f in failures) if failures else "- all checks pass")
    return 1 if failures else 0


def main(argv=None):
    ap = argparse.ArgumentParser(description="Machine-decidable checks on CSV query results (read-only).")
    sub = ap.add_subparsers(dest="cmd")
    d = sub.add_parser("diff", help="compare two result files")
    d.add_argument("old")
    d.add_argument("new")
    d.add_argument("--key", help="comma-separated key columns")
    d.add_argument("--ignore", help="comma-separated columns to ignore (load timestamps)")
    d.add_argument("--tolerance", type=float, default=1e-9, help="relative tolerance for numbers")
    d.add_argument("--no-examples", action="store_true", help="do not print example keys")
    p = sub.add_parser("profile", help="shape of one result file")
    p.add_argument("file")
    p.add_argument("--json", action="store_true")
    a = sub.add_parser("assert", help="exit 1 unless every check passes")
    a.add_argument("file")
    a.add_argument("--rows", help="N, MIN:, :MAX or MIN:MAX")
    a.add_argument("--unique", help="comma-separated columns that together are unique")
    a.add_argument("--not-null", help="comma-separated columns with no empty values")
    a.add_argument("--expect", action="append", help="count=N, sum(col)=X, min(col)=X, max(col)=X, col=X")
    a.add_argument("--tolerance", type=float, default=1e-9, help="relative tolerance for numbers")
    args = ap.parse_args(argv)
    if not args.cmd:
        ap.print_help()
        return 2
    try:
        return {"diff": diff, "profile": profile, "assert": assert_}[args.cmd](args)
    except (UsageError, ValueError) as e:
        print(f"data_check: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
