#!/usr/bin/env python3
"""flow: persistent, version-controlled multi-agent workflows with dependencies, conditions,
retries, verification, human gates and session recovery.

  flow.py validate <workflow>
  flow.py start <workflow> [--var key=value ...] [--id RUN]
  flow.py next <run> [--json]                 steps that are ready now (parallel when several)
  flow.py begin <run> <step>                  mark a step running (counts an attempt)
  flow.py done <run> <step> [--note TEXT]     runs the step's verify command; passes only on exit 0
  flow.py fail <run> <step> --reason TEXT     retry, loop back (on_fail), or block
  flow.py approve <run> <step> --by NAME      clear a human gate
  flow.py status [run]                        one run, or every open run
  flow.py graph <workflow-or-run>             Mermaid flowchart with live status
  flow.py stats                               per-agent first-pass rate, attempts, blocks

Workflows: team/workflows/<name>.json, falling back to the bundled ones beside this script.
Runs: team/runs/<run>.json (state is written after every transition, so any session can resume).
Override the roots with FLOW_DIR (default "team"). Standard library only.
Ideas from LangGraph (durable state, interrupts for human approval), Temporal (retries as policy),
obra/superpowers (fresh agent per task, review after each) and poteto's build loop principles.
"""
import argparse
import hashlib
import json
import os
import re
import shlex
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

BASE = Path(os.environ.get("FLOW_DIR", "team"))
WORKFLOWS = BASE / "workflows"
RUNS = BASE / "runs"
BUNDLED = Path(__file__).resolve().parent.parent / "workflows"
NAME = re.compile(r"^[a-z0-9]+(?:[-_][a-z0-9]+)*$")
VAR = re.compile(r"\{\{\s*([a-zA-Z_][a-zA-Z0-9_]*)\s*\}\}")
OPEN = {"pending", "running", "awaiting_approval"}
MAX_ATTEMPTS_PER_RUN = 60


def die(msg, code=2):
    print(f"flow: {msg}", file=sys.stderr)
    sys.exit(code)


def now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def write_atomic(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=".tmp-")
    with os.fdopen(fd, "w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=2)
        fh.write("\n")
    os.replace(tmp, path)


# ---------- workflow definitions ----------

def find_workflow(name):
    if not NAME.match(name):
        die(f"bad workflow name {name!r}")
    for root in (WORKFLOWS, BUNDLED):
        p = root / f"{name}.json"
        if p.is_file():
            return p
    die(f"no workflow {name!r} in {WORKFLOWS}/ or the bundled set")


def load_workflow(name):
    p = find_workflow(name)
    raw = p.read_bytes()
    try:
        wf = json.loads(raw)
    except json.JSONDecodeError as e:
        die(f"{p}: invalid JSON ({e})")
    problems = check_workflow(wf)
    if problems:
        die(f"{p}: " + "; ".join(problems))
    return wf, hashlib.sha256(raw).hexdigest()[:12]


def ancestors(steps, sid, seen=None):
    seen = set() if seen is None else seen
    for dep in steps[sid].get("depends_on", []):
        if dep in steps and dep not in seen:
            seen.add(dep)
            ancestors(steps, dep, seen)
    return seen


def check_workflow(wf):
    problems = []
    steps = wf.get("steps")
    if not isinstance(steps, list) or not steps:
        return ["needs a non-empty steps list"]
    ids = [s.get("id") for s in steps]
    if len(ids) != len(set(ids)):
        problems.append("step ids must be unique")
    for s in steps:
        if not isinstance(s.get("id"), str) or not NAME.match(s["id"]):
            problems.append(f"bad step id {s.get('id')!r}")
    by_id = {s["id"]: s for s in steps if isinstance(s.get("id"), str)}
    for s in steps:
        for dep in s.get("depends_on", []):
            if dep not in by_id:
                problems.append(f"{s['id']}: unknown dependency {dep!r}")
        if s.get("gate") not in (None, "owner"):
            problems.append(f"{s['id']}: gate must be 'owner' or absent")
        if not isinstance(s.get("retries", 0), int) or not 0 <= s.get("retries", 0) <= 5:
            problems.append(f"{s['id']}: retries must be 0..5")
        if s.get("when"):
            try:
                condition(s["when"], {})
            except ValueError as e:
                problems.append(f"{s['id']}: {e}")
    if problems:
        return problems
    state = {}

    def visit(n):
        if state.get(n) == 1:
            raise ValueError(n)
        if state.get(n) == 2:
            return
        state[n] = 1
        for d in by_id[n].get("depends_on", []):
            visit(d)
        state[n] = 2
    try:
        for n in by_id:
            visit(n)
    except ValueError as e:
        return [f"dependency cycle through {e}"]
    for s in steps:
        target = s.get("on_fail")
        if target and target not in ancestors(by_id, s["id"]):
            problems.append(f"{s['id']}: on_fail target {target!r} must be an earlier step it depends on")
    return problems


# ---------- conditions: `var`, `not var`, `var == value`, `var != value`, joined by and/or ----------

def truthy(v):
    return str(v).strip().lower() not in ("", "0", "false", "no", "none", "off")


def atom(expr, env):
    expr = expr.strip()
    m = re.fullmatch(r"(not\s+)?([a-zA-Z_]\w*)", expr)
    if m:
        val = truthy(env.get(m.group(2), ""))
        return not val if m.group(1) else val
    m = re.fullmatch(r"([a-zA-Z_]\w*)\s*(==|!=)\s*['\"]?([\w.-]*)['\"]?", expr)
    if m:
        eq = str(env.get(m.group(1), "")) == m.group(3)
        return eq if m.group(2) == "==" else not eq
    raise ValueError(f"cannot read condition {expr!r}")


def condition(expr, env):
    return any(all(atom(part, env) for part in re.split(r"\s+and\s+", clause)) for clause in re.split(r"\s+or\s+", expr))


def render(text, env, quote=False, raw=()):
    """Fill {{vars}}. In commands, values are shell-quoted unless the workflow lists the var in command_vars
    (a whole command the lead wrote, such as the directive's acceptance command)."""
    def sub(m):
        name = m.group(1)
        if not quote:
            return str(env.get(name, m.group(0)))
        return str(env.get(name, "")) if name in raw else shlex.quote(str(env.get(name, "")))
    return VAR.sub(sub, text or "")


def verify_cmd(run, s):
    return render(s.get("verify", ""), run["vars"], quote=True, raw=set(run["workflow"].get("command_vars", [])))


# ---------- runs ----------

def run_path(run_id):
    if not NAME.match(run_id or ""):
        die(f"bad run id {run_id!r}")
    return RUNS / f"{run_id}.json"


def load_run(run_id):
    p = run_path(run_id)
    if not p.exists():
        die(f"no run {run_id!r} (see: flow.py status)")
    return json.loads(p.read_text())


def save_run(run):
    run["updated"] = now()
    write_atomic(run_path(run["id"]), run)


def event(run, step, what, detail=""):
    run["events"].append({"ts": now(), "step": step, "event": what, "detail": detail[:500]})


def downstream(wf_steps, sid):
    out, frontier = set(), {sid}
    while frontier:
        nxt = {s["id"] for s in wf_steps if set(s.get("depends_on", [])) & frontier} - out
        out |= nxt
        frontier = nxt
    return out


def ready(run):
    steps = {s["id"]: s for s in run["workflow"]["steps"]}
    out = []
    changed = True
    while changed:  # resolve skips caused by false conditions before reporting ready steps
        changed = False
        for sid, s in steps.items():
            st = run["steps"][sid]
            if st["status"] != "pending":
                continue
            deps = [run["steps"][d]["status"] for d in s.get("depends_on", [])]
            if any(d in ("failed", "blocked") for d in deps) or not all(d in ("passed", "skipped") for d in deps):
                continue
            if s.get("when") and not condition(s["when"], run["vars"]):
                st["status"] = "skipped"
                event(run, sid, "skipped", f"condition false: {s['when']}")
                changed = True
    for sid, s in steps.items():
        st = run["steps"][sid]
        deps = [run["steps"][d]["status"] for d in s.get("depends_on", [])]
        if st["status"] == "pending" and all(d in ("passed", "skipped") for d in deps):
            out.append(sid)
    return out


def run_state(run):
    statuses = [s["status"] for s in run["steps"].values()]
    if any(s == "blocked" for s in statuses):
        return "blocked"
    if all(s in ("passed", "skipped") for s in statuses):
        return "complete"
    if any(s == "awaiting_approval" for s in statuses):
        return "waiting_on_owner"
    return "in_progress"


def step_def(run, sid):
    for s in run["workflow"]["steps"]:
        if s["id"] == sid:
            return s
    die(f"run {run['id']} has no step {sid!r}")


def describe(run, sid):
    s = step_def(run, sid)
    st = run["steps"][sid]
    return {"step": sid, "agent": render(s.get("agent", "lead"), run["vars"]), "does": render(s.get("does", ""), run["vars"]),
            "verify": verify_cmd(run, s) or None, "gate": s.get("gate"),
            "attempt": st["attempts"] + 1, "max_attempts": s.get("retries", 0) + 1}


# ---------- commands ----------

def cmd_validate(a):
    wf, h = load_workflow(a.workflow)
    print(f"{a.workflow}: OK ({len(wf['steps'])} steps, hash {h})")


def cmd_start(a):
    wf, h = load_workflow(a.workflow)
    env = {}
    for kv in a.var or []:
        if "=" not in kv:
            die(f"--var needs key=value, got {kv!r}")
        k, v = kv.split("=", 1)
        if not re.fullmatch(r"[a-zA-Z_]\w*", k):
            die(f"bad variable name {k!r}")
        env[k] = v
    missing = [v for v in wf.get("inputs", []) if v not in env]
    if missing:
        die(f"{a.workflow} needs --var for: {', '.join(missing)}")
    base = a.id or re.sub(r"[^a-z0-9-]+", "-", f"{a.workflow}-{env.get('card', '') or datetime.now().strftime('%Y%m%d-%H%M%S')}".lower()).strip("-")
    run_id, n = base, 2
    while run_path(run_id).exists():
        if a.id:
            die(f"run {run_id} already exists")
        run_id, n = f"{base}-{n}", n + 1
    run = {"schema": "overseer.run.v1", "id": run_id, "workflow_name": a.workflow, "workflow_hash": h,
           "workflow": wf, "vars": env, "created": now(), "updated": now(),
           "steps": {s["id"]: {"status": "pending", "attempts": 0, "agent": render(s.get("agent", "lead"), env)} for s in wf["steps"]},
           "events": []}
    event(run, "-", "started", json.dumps(env))
    ready(run)
    save_run(run)
    print(f"started {run_id}")
    print_next(run)


def print_next(run, as_json=False):
    ids = ready(run)
    state = run_state(run)
    items = [describe(run, sid) for sid in ids]
    waiting = [sid for sid, st in run["steps"].items() if st["status"] == "awaiting_approval"]
    running = [sid for sid, st in run["steps"].items() if st["status"] == "running"]
    if as_json:
        print(json.dumps({"run": run["id"], "state": state, "ready": items, "running": running, "awaiting_approval": waiting}, indent=2))
        return
    print(f"run {run['id']}: {state}")
    for sid in running:
        print(f"  running: {sid} (finish with: flow.py done|fail {run['id']} {sid})")
    for sid in waiting:
        print(f"  waiting on the owner: {sid} (flow.py approve {run['id']} {sid} --by <name>)")
    if items:
        print("  ready" + (" (independent: may run in parallel)" if len(items) > 1 else "") + ":")
        for it in items:
            print(f"    {it['step']}: agent {it['agent']}, attempt {it['attempt']}/{it['max_attempts']}" + (f" - {it['does']}" if it["does"] else ""))
            if it["verify"]:
                print(f"      verify: {it['verify']}")


def cmd_next(a):
    run = load_run(a.run)
    print_next(run, a.json)
    save_run(run)


def total_attempts(run):
    return sum(s["attempts"] for s in run["steps"].values())


def cmd_begin(a):
    run = load_run(a.run)
    st = run["steps"].get(a.step) or die(f"no step {a.step!r}")
    if a.step not in ready(run):
        die(f"{a.step} is not ready (status {st['status']}); see flow.py next {a.run}")
    if total_attempts(run) >= MAX_ATTEMPTS_PER_RUN:
        die(f"run has used {MAX_ATTEMPTS_PER_RUN} attempts; stop and tell the owner", 1)
    st["status"], st["attempts"], st["started"] = "running", st["attempts"] + 1, now()
    event(run, a.step, "began", f"attempt {st['attempts']}")
    save_run(run)
    print(f"{a.step}: running (attempt {st['attempts']})")


def cmd_done(a):
    run = load_run(a.run)
    s, st = step_def(run, a.step), run["steps"].get(a.step)
    if st["status"] != "running":
        die(f"{a.step} is {st['status']}, not running (flow.py begin first)")
    verify = verify_cmd(run, s)
    if verify:
        try:
            r = subprocess.run(verify, shell=True, capture_output=True, text=True, timeout=a.timeout)
            code, out = r.returncode, (r.stdout + r.stderr).strip()[-400:]
        except subprocess.TimeoutExpired:
            code, out = 124, "timed out"
        if code != 0:
            event(run, a.step, "verify_failed", f"exit {code}: {out}")
            save_run(run)
            print(f"{a.step}: verify failed (exit {code}). Not done. Record it with: flow.py fail {a.run} {a.step} --reason ...")
            print(out)
            sys.exit(1)
        event(run, a.step, "verified", verify)
    st["note"] = (a.note or "")[:500]
    if s.get("gate") == "owner":
        st["status"] = "awaiting_approval"
        event(run, a.step, "awaiting_approval", a.note or "")
        save_run(run)
        print(f"{a.step}: done, waiting on the owner's approval")
        return
    st["status"], st["finished"] = "passed", now()
    event(run, a.step, "passed", a.note or "")
    save_run(run)
    print(f"{a.step}: passed")
    print_next(run)
    save_run(run)


def cmd_fail(a):
    run = load_run(a.run)
    s, st = step_def(run, a.step), run["steps"].get(a.step)
    if st["status"] not in ("running", "awaiting_approval"):
        die(f"{a.step} is {st['status']}; only a running or gated step can fail")
    event(run, a.step, "failed", a.reason)
    st["last_failure"] = a.reason[:500]
    target = s.get("on_fail")
    if target:
        tdef, tst = step_def(run, target), run["steps"][target]
        if tst["attempts"] >= tdef.get("retries", 0) + 1:
            st["status"] = "blocked"
            event(run, a.step, "blocked", f"{target} is out of retries")
            save_run(run)
            print(f"{a.step}: BLOCKED. {target} used all {tst['attempts']} attempts. Tell the owner in plain words.")
            sys.exit(1)
        for sid in {target} | downstream(run["workflow"]["steps"], target):
            if run["steps"][sid]["status"] != "skipped" or sid == target:
                run["steps"][sid]["status"] = "pending"
        run["steps"][target]["retry_reason"] = a.reason[:500]
        event(run, target, "retry", f"looped back from {a.step}")
        save_run(run)
        print(f"{a.step}: failed; looping back to {target} (attempt {tst['attempts'] + 1}/{tdef.get('retries', 0) + 1}) with the reason")
        print_next(run)
        save_run(run)
        return
    if st["attempts"] < s.get("retries", 0) + 1:
        st["status"] = "pending"
        save_run(run)
        print(f"{a.step}: failed; will retry (attempt {st['attempts'] + 1}/{s.get('retries', 0) + 1})")
        return
    st["status"] = "blocked"
    event(run, a.step, "blocked", "out of retries")
    save_run(run)
    print(f"{a.step}: BLOCKED after {st['attempts']} attempts. Tell the owner in plain words.")
    sys.exit(1)


def cmd_approve(a):
    run = load_run(a.run)
    st = run["steps"].get(a.step) or die(f"no step {a.step!r}")
    if st["status"] != "awaiting_approval":
        die(f"{a.step} is {st['status']}, not waiting for approval")
    agent = st.get("agent", "").lower()
    if not a.by or a.by.lower() in ("self", "agent", "claude", "lead") or (agent not in ("owner", "") and a.by.lower() == agent):
        die("--by must name the person who approved, never an agent")
    st["status"], st["approved_by"], st["finished"] = "passed", a.by, now()
    event(run, a.step, "approved", a.by)
    save_run(run)
    print(f"{a.step}: approved by {a.by}")
    print_next(run)
    save_run(run)


def all_runs():
    return [json.loads(p.read_text()) for p in sorted(RUNS.glob("*.json"))] if RUNS.is_dir() else []


def cmd_status(a):
    if a.run:
        run = load_run(a.run)
        print(f"{run['id']} ({run['workflow_name']}, {run_state(run)}) vars: {run['vars']}")
        for sid, st in run["steps"].items():
            extra = f" - {st.get('last_failure')}" if st["status"] in ("blocked", "pending") and st.get("last_failure") else ""
            print(f"  {sid:<18} {st['status']:<18} attempts {st['attempts']}  agent {st['agent']}{extra}")
        return
    runs = [r for r in all_runs() if run_state(r) != "complete"]
    if not runs:
        print("no open runs")
    for r in runs:
        print(f"{r['id']}: {run_state(r)} ({r['workflow_name']}, updated {r['updated']})")


def cmd_graph(a):
    p = run_path(a.target) if NAME.match(a.target) and run_path(a.target).exists() else None
    if p:
        run = json.loads(p.read_text())
        wf, status = run["workflow"], {k: v["status"] for k, v in run["steps"].items()}
    else:
        wf, _ = load_workflow(a.target)
        status = {}
    lines = ["flowchart TD"]
    for s in wf["steps"]:
        label = f"{s['id']}<br/>{s.get('agent', 'lead')}" + ("<br/>gate: owner" if s.get("gate") else "")
        lines.append(f'    {s["id"].replace("-", "_")}["{label}"]')
        for d in s.get("depends_on", []):
            arrow = f'-- "{s["when"]}" -->' if s.get("when") else "-->"
            lines.append(f"    {d.replace('-', '_')} {arrow} {s['id'].replace('-', '_')}")
        if s.get("on_fail"):
            lines.append(f"    {s['id'].replace('-', '_')} -. fail .-> {s['on_fail'].replace('-', '_')}")
    colors = {"passed": "#2e7d32", "running": "#1565c0", "blocked": "#c62828", "awaiting_approval": "#ef6c00", "skipped": "#9e9e9e"}
    for name, color in colors.items():
        members = [k.replace("-", "_") for k, v in status.items() if v == name]
        if members:
            lines.append(f"    classDef {name} fill:{color},color:#fff")
            lines.append(f"    class {','.join(members)} {name}")
    print("\n".join(lines))


def cmd_stats(a):
    per = {}
    for run in all_runs():
        for e in run["events"]:
            sid = e["step"]
            if sid == "-":
                continue
            agent = run["steps"].get(sid, {}).get("agent", "lead")
            s = per.setdefault(agent, {"steps": set(), "began": 0, "passed": 0, "failed": 0, "blocked": 0, "first_pass": 0})
            key = (run["id"], sid)
            if e["event"] == "began":
                s["began"] += 1
                s["steps"].add(key)
            elif e["event"] in ("passed", "approved"):
                s["passed"] += 1
            elif e["event"] in ("failed", "verify_failed"):
                s["failed"] += 1
            elif e["event"] == "blocked":
                s["blocked"] += 1
        for sid, st in run["steps"].items():
            if st["status"] == "passed" and st["attempts"] == 1 and not any(
                    e["step"] == sid and e["event"] in ("failed", "verify_failed", "retry") for e in run["events"]):
                per.setdefault(st["agent"], {"steps": set(), "began": 0, "passed": 0, "failed": 0, "blocked": 0, "first_pass": 0})["first_pass"] += 1
    if not per:
        print("no runs yet")
        return
    print(f"{'agent':<24} {'steps':>5} {'attempts':>8} {'1st-pass':>8} {'fails':>5} {'blocked':>7}")
    for agent, s in sorted(per.items(), key=lambda x: -x[1]["failed"]):
        n = len(s["steps"]) or 1
        print(f"{agent:<24} {len(s['steps']):>5} {s['began']:>8} {s['first_pass'] / n:>8.0%} {s['failed']:>5} {s['blocked']:>7}")
    print("\nAgents with the lowest first-pass rate are the first candidates for agent-eval cases.")


def main():
    p = argparse.ArgumentParser(prog="flow.py", description=__doc__.split("\n")[0])
    sub = p.add_subparsers(dest="cmd", required=True)
    v = sub.add_parser("validate"); v.add_argument("workflow")
    s = sub.add_parser("start"); s.add_argument("workflow"); s.add_argument("--var", action="append"); s.add_argument("--id")
    n = sub.add_parser("next"); n.add_argument("run"); n.add_argument("--json", action="store_true")
    b = sub.add_parser("begin"); b.add_argument("run"); b.add_argument("step")
    d = sub.add_parser("done"); d.add_argument("run"); d.add_argument("step"); d.add_argument("--note"); d.add_argument("--timeout", type=int, default=900)
    f = sub.add_parser("fail"); f.add_argument("run"); f.add_argument("step"); f.add_argument("--reason", required=True)
    ap = sub.add_parser("approve"); ap.add_argument("run"); ap.add_argument("step"); ap.add_argument("--by", required=True)
    st = sub.add_parser("status"); st.add_argument("run", nargs="?")
    g = sub.add_parser("graph"); g.add_argument("target")
    sub.add_parser("stats")
    a = p.parse_args()
    {"validate": cmd_validate, "start": cmd_start, "next": cmd_next, "begin": cmd_begin, "done": cmd_done,
     "fail": cmd_fail, "approve": cmd_approve, "status": cmd_status, "graph": cmd_graph, "stats": cmd_stats}[a.cmd](a)


if __name__ == "__main__":
    main()
