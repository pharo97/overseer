#!/usr/bin/env python3
"""runs.py: remember each Overseer run so the next one starts from it.

A run opens by comparing today's scan with the last recorded run, and closes by
appending what happened. Three things come out of that:
  - what got better, what got worse, in numbers
  - whether each thing the owner accepted actually helped (keep it or drop it)
  - what is new since last time, without re-asking what was declined

State: team/evolution.jsonl (append-only, committed). team/EVOLUTION.md is a
readable page generated from it. Input: .overseer/kit.json from kit.py.

Usage:
  runs.py open   [PROJECT] [--json]
  runs.py decide ID accepted|applied|declined|later|removed [--reason T] [--watch METRIC] [--project DIR]
  runs.py close  [PROJECT] --did "..." [--mode M] [--grade Area=B ...] [--focus "..."]
Python 3 standard library only.
"""
import argparse
import json
import sys
from datetime import date
from pathlib import Path

STATUSES = ("accepted", "applied", "declined", "later", "removed")
MORE_IS_BETTER = {"test_files", "plan_files", "logged_entries"}
LABELS = {
    "security_flags": "security flags", "test_files": "test files", "type_escapes": "type escapes",
    "debug_leftovers": "leftover logs and TODOs", "files_over_1000_lines": "files over 1,000 lines",
    "agent_and_skill_issues": "agent and skill issues", "uncapped_loops": "loops with no cap",
    "plan_files": "plan files", "logged_entries": "task log entries",
    "ui_floor": "UI floor findings", "ui_reflex": "generated-look patterns",
}
GRADES = "FDCBA"


def fail(msg):
    print(f"runs: {msg}", file=sys.stderr)
    sys.exit(2)


def ledger(root):
    path, out, bad = root / "team" / "evolution.jsonl", [], 0
    if path.is_file():
        for line in path.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            try:
                row = json.loads(line)
                if row["type"] not in ("run", "decision"):
                    raise ValueError
                out.append(row)
            except (ValueError, KeyError, TypeError):
                bad += 1
    if bad:
        print(f"runs: skipped {bad} unreadable line(s) in {path.name}", file=sys.stderr)
    return out


def append(root, row):
    path = root / "team" / "evolution.jsonl"
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(row, sort_keys=True) + "\n")


def kit(root):
    path = root / ".overseer" / "kit.json"
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        fail(f"no usable {path}; run overseer_scan.py and kit.py match first")


def verdict(metric, before, now):
    if before == now:
        return "no change"
    return "better" if (now > before) == (metric in MORE_IS_BETTER) else "worse"


def compare(before, now):
    out = []
    for m in LABELS:
        if m in before and m in now and before[m] != now[m]:
            out.append({"metric": m, "before": before[m], "now": now[m], "verdict": verdict(m, before[m], now[m])})
    return out


def latest_decisions(rows):
    return {r["id"]: r for r in rows if r["type"] == "decision"}


def opening(root):
    rows, k = ledger(root), kit(root)
    past = [r for r in rows if r["type"] == "run"]
    last, said = (past[-1] if past else None), latest_decisions(rows)
    names = {e["id"]: e["name"] for e in k["kit"]}
    status = {e["id"]: e["status"] for e in k["kit"]}
    out = {"run": len(past) + 1, "level": k["level"], "changes": [], "scorecard": [], "unfinished": [], "new_signals": [],
           "gone_signals": [], "new_in_directory": [], "reconsider": [], "last_focus": None, "last_date": None}
    for i, d in said.items():
        if d["status"] == "accepted" and status.get(i) not in ("installed", "in place"):
            out["unfinished"].append({"id": i, "name": d.get("name", i)})
        w = d.get("watch")
        if d["status"] == "applied" and w and w in k["metrics"] and d.get("baseline") is not None and d["run"] <= len(past):
            v = verdict(w, d["baseline"], k["metrics"][w])
            out["scorecard"].append({"id": i, "name": d.get("name", i), "metric": w, "before": d["baseline"], "now": k["metrics"][w],
                                     "verdict": v, "advice": {"better": "keep", "no change": "look again", "worse": "fix or remove"}[v]})
    out["reconsider"] = [{"id": e["id"], "name": e["name"], "because": e["reconsider"]} for e in k["kit"] if e["status"] == "reconsider"]
    if last:
        out["last_focus"], out["last_date"] = last.get("focus"), last["date"]
        out["changes"] = compare(last["metrics"], k["metrics"])
        out["new_signals"] = sorted(set(k["signals"]) - set(last["signals"]))
        out["gone_signals"] = sorted(set(last["signals"]) - set(k["signals"]))
        fresh = set(k["known"]) - set(last.get("known", k["known"]))
        out["new_in_directory"] = [{"id": i, "name": names[i]} for i in sorted(fresh) if status.get(i) in ("new", "not yet", "reconsider")]
        out["level_before"] = last["level"]["level"]
    out["focus"] = pick_focus(out, k, last)
    return out


def pick_focus(o, k, last):
    """One thing to improve this run. Safety first, then what slipped, then the next rung."""
    if k["metrics"]["security_flags"]:
        return f"clear {k['metrics']['security_flags']} security flag(s)"
    worse = [c for c in o["changes"] if c["verdict"] == "worse"]
    if worse:
        c = worse[0]
        return f"{LABELS[c['metric']]} slipped from {c['before']} to {c['now']}: find out why and fix the cause"
    if o["unfinished"]:
        return f"finish what was agreed: {', '.join(u['name'] for u in o['unfinished'])}"
    if k["level"]["todo"]:
        return f"reach level {k['level']['level'] + 1}, {k['level']['next']}: {k['level']['todo'][0]}"
    grades = (last or {}).get("grades") or {}
    if grades:
        area = min(sorted(grades), key=lambda a: GRADES.index(grades[a]))
        if grades[area] != "A":
            return f"raise {area} from {grades[area]}"
    return "nothing is slipping: raise the bar on what the owner values most, or stop here"


def show_open(o):
    print(f"# Overseer run {o['run']}")
    lv = o["level"]
    if o["run"] == 1:
        print(f"\nFirst recorded run. Level {lv['level']} of 5, {lv['name']}. Nothing to compare with yet.")
    else:
        moved = lv["level"] - o["level_before"]
        print(f"\nLast run: {o['last_date']}. Level {lv['level']} of 5, {lv['name']}"
              + (f" (was {o['level_before']})." if moved else " (same as last time)."))
        if o["last_focus"]:
            print(f"Last run aimed at: {o['last_focus']}.")
        for title, v in (("Better", "better"), ("Worse", "worse")):
            hits = [c for c in o["changes"] if c["verdict"] == v]
            if hits:
                print(f"\n## {title}")
                for c in hits:
                    print(f"- {LABELS[c['metric']]}: {c['before']} to {c['now']}")
        if not o["changes"]:
            print("\nNo measured change since the last run.")
        if o["new_signals"]:
            print(f"\nNew in the project: {', '.join(o['new_signals'])}.")
        if o["gone_signals"]:
            print(f"No longer true: {', '.join(o['gone_signals'])}.")
    if o["scorecard"]:
        print("\n## Did last time's changes help?\n\n| Change | Watched | Before | Now | Verdict | Do |\n|---|---|---|---|---|---|")
        for s in o["scorecard"]:
            print(f"| {s['name']} | {LABELS[s['metric']]} | {s['before']} | {s['now']} | {s['verdict']} | {s['advice']} |")
    for title, key in (("Agreed but not done", "unfinished"), ("New in the Overseer since last run", "new_in_directory")):
        if o[key]:
            print(f"\n## {title}")
            for x in o[key]:
                print(f"- {x['name']} (`{x['id']}`)")
    if o["reconsider"]:
        print("\n## Declined before, but the project changed")
        for x in o["reconsider"]:
            print(f"- {x['name']} (`{x['id']}`): now {', '.join(x['because'])}")
    print(f"\n**Focus for this run:** {o['focus']}.")


def cmd_decide(a):
    root = Path(a.project).resolve()
    k = kit(root)
    entry = next((e for e in k["kit"] if e["id"] == a.id), None)
    if not entry and a.id not in k["known"]:
        fail(f"no capability {a.id!r} (ids are in .overseer/kit.json)")
    if a.watch and a.watch not in k["metrics"]:
        fail(f"cannot watch {a.watch!r}; choose from {', '.join(k['metrics'])}")
    if a.status in ("declined", "removed") and not a.reason:
        fail(f"{a.status} needs --reason in the owner's words, so nobody asks again without cause")
    rows = ledger(root)
    prior = latest_decisions(rows).get(a.id, {})
    row = {"type": "decision", "run": sum(1 for r in rows if r["type"] == "run") + 1, "date": date.today().isoformat(), "id": a.id,
           "name": entry["name"] if entry else prior.get("name", a.id), "status": a.status,
           "because": entry["because"] if entry else prior.get("because", [])}
    if a.reason:
        row["reason"] = a.reason
    watch = a.watch or prior.get("watch")
    if watch:
        row["watch"] = watch
        # The number before the change: keep the one taken when it was first agreed.
        row["baseline"] = prior["baseline"] if prior.get("watch") == watch and "baseline" in prior and prior["status"] == "accepted" else k["metrics"].get(watch)
    append(root, row)
    page(root)
    print(f"runs: {row['name']} is {a.status}" + (f", watching {LABELS[watch]} (now {k['metrics'].get(watch)})" if watch else ""))


def cmd_close(a):
    root = Path(a.project).resolve()
    grades = {}
    for g in a.grade:
        area, _, mark = g.partition("=")
        if not area or mark not in GRADES or len(mark) != 1:
            fail(f"--grade needs Area=A to Area=F, got {g!r}")
        grades[area] = mark
    k, rows = kit(root), ledger(root)
    n = sum(1 for r in rows if r["type"] == "run") + 1
    row = {"type": "run", "run": n, "date": date.today().isoformat(), "mode": a.mode, "did": a.did, "metrics": k["metrics"],
           "signals": k["signals"], "level": k["level"], "directory": k["directory"], "known": k["known"]}
    if grades:
        row["grades"] = grades
    if a.focus:
        row["focus"] = a.focus
    append(root, row)
    page(root)
    print(f"runs: run {n} recorded in team/evolution.jsonl; readable page in team/EVOLUTION.md")


def cell(text):
    return str(text).replace("|", "/").replace("\n", " ")


def page(root):
    rows = ledger(root)
    past, said = [r for r in rows if r["type"] == "run"], latest_decisions(rows)
    lines = ["# How this project has evolved", "",
             "Generated by the Overseer from `team/evolution.jsonl`. Edit that through `runs.py`, not this page.", ""]
    if past:
        lv = past[-1]["level"]
        lines += [f"**Level {lv['level']} of 5: {lv['name']}.**" + (f" Next: {'; '.join(lv['todo'])}." if lv["todo"] else ""), "",
                  "| Run | Date | Mode | Level | What it did | Aim for next time |", "|---|---|---|---|---|---|"]
        lines += [f"| {r['run']} | {r['date']} | {r['mode']} | {r['level']['level']} | {cell(r['did'])} | {cell(r.get('focus', ''))} |" for r in past]
        first, now = past[0]["metrics"], past[-1]["metrics"]
        moved = compare(first, now)
        if len(past) > 1 and moved:
            lines += ["", "## Since the first run", ""] + [f"- {LABELS[c['metric']]}: {c['before']} to {c['now']} ({c['verdict']})" for c in moved]
    for title, group in (("In use", ("accepted", "applied")), ("Not now", ("declined", "later", "removed"))):
        hits = [d for d in said.values() if d["status"] in group]
        if hits:
            lines += ["", f"## {title}", ""] + [f"- **{cell(d['name'])}** ({d['status']}, run {d['run']})" + (f": {cell(d['reason'])}" if d.get("reason") else "")
                                                for d in sorted(hits, key=lambda d: d["name"])]
    (root / "team" / "EVOLUTION.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main(argv=None):
    ap = argparse.ArgumentParser(description="Remember each Overseer run so the next one starts from it.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    o = sub.add_parser("open")
    o.add_argument("project", nargs="?", default=".")
    o.add_argument("--json", action="store_true")
    d = sub.add_parser("decide")
    d.add_argument("id")
    d.add_argument("status", choices=STATUSES)
    d.add_argument("--reason")
    d.add_argument("--watch", help="the metric this should move")
    d.add_argument("--project", default=".")
    c = sub.add_parser("close")
    c.add_argument("project", nargs="?", default=".")
    c.add_argument("--did", required=True)
    c.add_argument("--mode", default="overseer")
    c.add_argument("--grade", action="append", default=[])
    c.add_argument("--focus")
    a = ap.parse_args(argv)
    if a.cmd == "open":
        result = opening(Path(a.project).resolve())
        print(json.dumps(result, indent=2)) if a.json else show_open(result)
    elif a.cmd == "decide":
        cmd_decide(a)
    else:
        cmd_close(a)
    return 0


if __name__ == "__main__":
    sys.exit(main())
