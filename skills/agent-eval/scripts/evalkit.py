#!/usr/bin/env python3
"""evalkit: evaluation cases, recorded results and before/after comparison for agents.

The builder is never the judge: every case carries a fixed check (a shell command, exit 0 = pass)
or is graded by a named human or reviewer. Results are tied to a hash of the agent file and a hash of
the case, so a changed check can never make an agent look better.

  evalkit.py new <agent> <case> --check "<cmd>" [--kind capability|regression] [--task "..."]
  evalkit.py list [agent]
  evalkit.py check <agent> <case> [--cwd DIR] [--agent-file PATH] [--timeout S]
  evalkit.py record <agent> <case> pass|fail --grader NAME [--agent-file PATH] [--note "..."]
  evalkit.py report <agent> [--agent-file PATH]
  evalkit.py compare <agent> [--baseline HASH] [--candidate HASH] [--min-trials N]

Files: team/evals/<agent>/<case>.json (cases), team/evals/history.jsonl (append-only results).
Override the root with EVAL_DIR. Standard library only.
Ideas from ECC's eval-harness (pass@k, pass^k, capability vs regression), obra/superpowers'
writing-skills (baseline before change), Inspect and promptfoo (case = task + fixed scorer).
"""
import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import time
from datetime import datetime, timezone
from math import comb
from pathlib import Path

ROOT = Path(os.environ.get("EVAL_DIR", "team/evals"))
HISTORY = ROOT / "history.jsonl"
NAME = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
SECRETS = re.compile(r"(?i)(sk|pk|rk|ghp|gho|xox[abp]|AKIA)[-_A-Za-z0-9]{12,}|(?:password|secret|token|api[_-]?key)\s*[=:]\s*\S+")
K = 3


def die(msg, code=2):
    print(f"evalkit: {msg}", file=sys.stderr)
    sys.exit(code)


def valid(name, what):
    if not NAME.match(name or ""):
        die(f"{what} must be lowercase words joined by hyphens, got {name!r}")
    return name


def sha(data):
    return hashlib.sha256(data).hexdigest()[:12]


def case_path(agent, case):
    return ROOT / valid(agent, "agent") / f"{valid(case, 'case')}.json"


def load_case(agent, case):
    p = case_path(agent, case)
    if not p.exists():
        die(f"no case {agent}/{case} (create it with: evalkit.py new {agent} {case} --check ...)")
    raw = p.read_bytes()
    try:
        data = json.loads(raw)
    except json.JSONDecodeError as e:
        die(f"{p}: invalid JSON ({e})")
    return data, sha(raw)


def agent_hash(agent, agent_file=None):
    candidates = [Path(agent_file)] if agent_file else [Path(".claude/agents") / f"{agent}.md", Path("agents") / f"{agent}.md"]
    for c in candidates:
        if c.is_file():
            return sha(c.read_bytes())
    if agent_file:
        die(f"agent file not found: {agent_file}")
    return "no-file"


def history(agent=None):
    if not HISTORY.exists():
        return []
    rows = []
    for line in HISTORY.read_text(encoding="utf-8").splitlines():
        try:
            row = json.loads(line)
        except json.JSONDecodeError:
            continue
        if agent is None or row.get("agent") == agent:
            rows.append(row)
    return rows


def append(row):
    HISTORY.parent.mkdir(parents=True, exist_ok=True)
    with HISTORY.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(row, sort_keys=True) + "\n")


def now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def tail(text, lines=5, width=300):
    out = "\n".join(text.strip().splitlines()[-lines:])[-width:]
    return SECRETS.sub("[redacted]", out)


def pass_at_k(n, c, k):
    """Chance that at least one of k samples passes (unbiased estimator, Chen et al. 2021)."""
    if n == 0:
        return 0.0
    k = min(k, n)
    return 1.0 if n - c < k else 1.0 - comb(n - c, k) / comb(n, k)


def pass_hat_k(n, c, k):
    """Chance that all k samples pass: the reliability number."""
    if n == 0:
        return 0.0
    k = min(k, n)
    return comb(c, k) / comb(n, k)


def cmd_new(a):
    p = case_path(a.agent, a.case)
    if p.exists() and not a.force:
        die(f"{p} exists (use --force to overwrite; this resets comparability with earlier results)")
    if a.kind not in ("capability", "regression"):
        die("--kind must be capability or regression")
    case = {"id": a.case, "agent": a.agent, "kind": a.kind,
            "task": a.task or "TODO: the exact prompt given to the agent, with paths and the definition of done.",
            "check": a.check, "timeout": a.timeout, "created": now(),
            "source": a.source or "", "notes": "The agent under test must never edit this file or the check it runs."}
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(case, indent=2) + "\n")
    print(f"created {p}")


def cmd_list(a):
    agents = [a.agent] if a.agent else sorted(d.name for d in ROOT.iterdir() if d.is_dir()) if ROOT.is_dir() else []
    for ag in agents:
        for f in sorted((ROOT / ag).glob("*.json")):
            c = json.loads(f.read_text())
            print(f"{ag}/{c['id']}  [{c['kind']}]  check: {c['check']}")
    if not agents:
        print("no eval cases yet")


def record(a, case, case_sha, passed, extra):
    row = {"ts": now(), "agent": a.agent, "case": a.case, "kind": case["kind"], "pass": passed,
           "agent_hash": agent_hash(a.agent, a.agent_file), "case_hash": case_sha}
    row.update(extra)
    append(row)
    return row


def cmd_check(a):
    case, case_sha = load_case(a.agent, a.case)
    if not case.get("check"):
        die("case has no check command; grade it with: evalkit.py record ... --grader NAME")
    start = time.time()
    try:
        r = subprocess.run(case["check"], shell=True, cwd=a.cwd, capture_output=True, text=True,
                           timeout=a.timeout or case.get("timeout") or 600)
        code, out = r.returncode, (r.stdout + r.stderr)
    except subprocess.TimeoutExpired:
        code, out = 124, "timed out"
    row = record(a, case, case_sha, code == 0,
                 {"grader": "check", "exit": code, "seconds": round(time.time() - start, 1), "output": tail(out)})
    print(f"{'PASS' if row['pass'] else 'FAIL'} {a.agent}/{a.case} (exit {code}, agent {row['agent_hash']})")
    sys.exit(0 if row["pass"] else 1)


def cmd_record(a):
    case, case_sha = load_case(a.agent, a.case)
    if a.result not in ("pass", "fail"):
        die("result must be pass or fail")
    if not a.grader or a.grader.lower() in ("self", a.agent):
        die("--grader must name an independent grader (a person, judge, or reviewer), never the agent under test")
    row = record(a, case, case_sha, a.result == "pass", {"grader": a.grader, "note": (a.note or "")[:300]})
    print(f"recorded {a.result.upper()} {a.agent}/{a.case} by {row['grader']} (agent {row['agent_hash']})")


def summarize(rows):
    cases = {}
    for r in rows:
        cases.setdefault(r["case"], {"kind": r["kind"], "n": 0, "c": 0, "case_hashes": set()})
        s = cases[r["case"]]
        s["n"] += 1
        s["c"] += 1 if r["pass"] else 0
        s["case_hashes"].add(r["case_hash"])
    return cases


def cmd_report(a):
    rows = history(a.agent)
    if not rows:
        die(f"no results for {a.agent}", 1)
    current = agent_hash(a.agent, a.agent_file)
    versions = []
    for r in rows:
        if r["agent_hash"] not in versions:
            versions.append(r["agent_hash"])
    print(f"{a.agent}: {len(rows)} results across {len(versions)} versions; current file {current}")
    for v in versions:
        stats = summarize([r for r in rows if r["agent_hash"] == v])
        tag = " (current)" if v == current else ""
        print(f"\nversion {v}{tag}")
        for case, s in sorted(stats.items()):
            print(f"  {case:<32} {s['kind']:<10} {s['c']}/{s['n']}  pass@{min(K, s['n'])}={pass_at_k(s['n'], s['c'], K):.2f}"
                  f"  pass^{min(K, s['n'])}={pass_hat_k(s['n'], s['c'], K):.2f}")


def verdict(base, cand, min_trials):
    """Return (verdict, reasons). Pure function so it can be tested."""
    reasons, deltas = [], []
    shared = sorted(set(base) & set(cand))
    if not shared:
        return "INCONCLUSIVE", ["no case was run on both versions"]
    for case in shared:
        b, c = base[case], cand[case]
        if b["case_hashes"] != c["case_hashes"] or len(b["case_hashes"]) > 1:
            return "INCONCLUSIVE", [f"{case}: the case or its check changed between runs; re-run both versions"]
        if b["n"] < min_trials or c["n"] < min_trials:
            reasons.append(f"{case}: needs {min_trials} trials per version (has {b['n']} and {c['n']})")
            continue
        rb, rc = b["c"] / b["n"], c["c"] / c["n"]
        if c["kind"] == "regression" and rc < 1.0 and rb == 1.0:
            return "REGRESSED", [f"{case}: regression case now fails ({c['c']}/{c['n']}, was {b['c']}/{b['n']})"]
        deltas.append((case, rb, rc))
    if reasons and not deltas:
        return "INCONCLUSIVE", reasons
    worse = [d for d in deltas if d[2] < d[1] - 0.34]
    better = [d for d in deltas if d[2] > d[1] + 0.34]
    lines = [f"{case}: {rb:.0%} -> {rc:.0%}" for case, rb, rc in deltas] + reasons
    if worse:
        return "REGRESSED", lines
    if better:
        return "IMPROVED", lines
    return ("INCONCLUSIVE" if reasons else "UNCHANGED"), lines


def cmd_compare(a):
    rows = history(a.agent)
    order = []
    for r in rows:
        if r["agent_hash"] not in order:
            order.append(r["agent_hash"])
    base = a.baseline or (order[-2] if len(order) >= 2 else None)
    cand = a.candidate or (order[-1] if order else None)
    if not base or not cand or base == cand:
        die("need results from two different agent versions (run the cases before and after the change)", 1)
    pick = lambda h: summarize([r for r in rows if r["agent_hash"].startswith(h)])
    v, lines = verdict(pick(base), pick(cand), a.min_trials)
    print(f"{a.agent}: baseline {base} vs candidate {cand}: {v}")
    for line in lines:
        print(f"  {line}")
    print({"IMPROVED": "Keep the change.", "REGRESSED": "Revert the change.",
           "UNCHANGED": "No measurable gain: keep only if it simplifies the agent.",
           "INCONCLUSIVE": "Not enough evidence: run more trials before deciding."}[v])
    sys.exit({"IMPROVED": 0, "UNCHANGED": 0, "INCONCLUSIVE": 3, "REGRESSED": 4}[v])


def main():
    p = argparse.ArgumentParser(prog="evalkit.py", description=__doc__.split("\n")[0])
    sub = p.add_subparsers(dest="cmd", required=True)
    n = sub.add_parser("new"); n.add_argument("agent"); n.add_argument("case"); n.add_argument("--check", required=True)
    n.add_argument("--kind", default="capability"); n.add_argument("--task"); n.add_argument("--source")
    n.add_argument("--timeout", type=int, default=600); n.add_argument("--force", action="store_true")
    ls = sub.add_parser("list"); ls.add_argument("agent", nargs="?")
    c = sub.add_parser("check"); c.add_argument("agent"); c.add_argument("case"); c.add_argument("--cwd", default=".")
    c.add_argument("--agent-file"); c.add_argument("--timeout", type=int)
    r = sub.add_parser("record"); r.add_argument("agent"); r.add_argument("case"); r.add_argument("result")
    r.add_argument("--grader", required=True); r.add_argument("--note"); r.add_argument("--agent-file")
    rp = sub.add_parser("report"); rp.add_argument("agent"); rp.add_argument("--agent-file")
    cp = sub.add_parser("compare"); cp.add_argument("agent"); cp.add_argument("--baseline"); cp.add_argument("--candidate")
    cp.add_argument("--min-trials", type=int, default=3)
    a = p.parse_args()
    {"new": cmd_new, "list": cmd_list, "check": cmd_check, "record": cmd_record,
     "report": cmd_report, "compare": cmd_compare}[a.cmd](a)


if __name__ == "__main__":
    main()
