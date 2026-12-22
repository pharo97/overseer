#!/usr/bin/env python3
"""kit.py: match a project to the capabilities that fit it.

Reads the scanner's output, turns it into plain signals ("ui", "no-tests",
"payments"), and matches those against references/capabilities.json: bundle
skills, agent templates, project tools, workflows (agentic flows), loops, and
other people's plugins the owner may install. Prints a short kit, not a list of
everything. Overlapping plugins are grouped and only the best fit is picked.

It decides nothing and installs nothing. The Overseer shows the kit in the plan,
the owner says yes or no, and `runs.py decide` records the answer so the next
run does not ask again.

Usage:
  kit.py match [PROJECT] [--scan FILE] [--need TAG ...] [--json FILE] [--no-user]
  kit.py needs                 the tags --need accepts, with what each means
  kit.py check                 validate the directory (used by the tests)
Default files: PROJECT/.overseer/scan.json in, PROJECT/.overseer/kit.json out.
Python 3 standard library only. Reads project files; writes only the kit JSON.
"""
import argparse
import json
import re
import subprocess
import sys
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKILLS = HERE.parent.parent
DIRECTORY = HERE.parent / "references" / "capabilities.json"
KINDS = ["agent", "skill", "tool", "workflow", "loop", "upstream"]
TITLES = {"agent": "Agents to forge", "skill": "Skills to use", "tool": "Tools to copy into the project",
          "workflow": "Agentic flows", "loop": "Loops", "upstream": "Plugins to offer (the owner installs)"}
MAX_AGENTS = 7

WEB = {"nextjs", "react", "vue", "svelte", "angular", "astro", "tailwind", "html", "wordpress", "shopify",
       "jekyll", "hugo", "electron"}
MOBILE = {"expo", "react-native", "ios", "swift", "flutter", "android-or-jvm"}
GAME = {"unity", "unreal", "godot", "phaser", "threejs", "pixijs", "babylonjs"}
DATA = {"data", "duckdb", "spark", "dbt", "airflow", "dagster", "prefect", "data-quality", "sqlmesh", "dlt", "snowflake",
        "bigquery", "databricks", "notebooks", "stats", "data-app", "warehouse-profile", "looker"}
DATABASE = {"prisma", "drizzle", "supabase", "sql-migrations", "sqlalchemy"}
AI = {"anthropic-sdk", "openai-sdk", "vercel-ai-sdk", "langchain", "langgraph"}


def load(path):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def directory():
    data = load(DIRECTORY)
    if not data:
        sys.exit(f"kit: cannot read {DIRECTORY}")
    return data


def ui_counts(root):
    """Floor and reflex counts from the bundle's own checker, or None when it cannot run."""
    checker = SKILLS / "ui-floor" / "scripts" / "ui_check.py"
    if not checker.is_file():
        return None
    out = root / ".overseer" / "ui-check.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    try:
        r = subprocess.run([sys.executable, "-I", str(checker), "scan", str(root), "--json", str(out)],
                           capture_output=True, text=True, timeout=120)
    except (OSError, subprocess.TimeoutExpired):
        return None
    data = load(out) if r.returncode in (0, 1) else None
    return {"floor": len(data["floor"]), "reflex": len(data["reflex"])} if data else None


def security_flags(scan):
    n = len(scan["settings"]["risky_permissions"]) + len(scan["settings"]["issues"]) + len(scan["hygiene"]["issues"])
    return n + sum(1 for x in scan["agents"] + scan["skills"] for i in x["issues"]
                   if i.startswith("SECURITY") and "read it in context" not in i)


def measure(root, scan, ui):
    """The numbers compared between runs. runs.py knows which direction is better."""
    c, sig = scan["code"], scan["code"]["signals"]
    m = {
        "security_flags": security_flags(scan),
        "test_files": c["test_files"],
        "type_escapes": sig["as_any"] + sig["ts_ignore"] + sig["type_ignore"] + sig["eslint_disable"],
        "debug_leftovers": sig["console_log"] + sig["todo"],
        "files_over_1000_lines": len(c["files_over_1000_lines"]),
        "agent_and_skill_issues": sum(len(x["issues"]) for x in scan["agents"] + scan["skills"] if x["scope"] == "project"),
        "uncapped_loops": sum(1 for l in scan["loops"] if "NO " in l["detail"]),
        "plan_files": sum(1 for v in scan["memory"]["blueprint_pack"].values() if v),
        "logged_entries": scan["memory"]["task_log_entries"],
    }
    if ui:
        m["ui_floor"], m["ui_reflex"] = ui["floor"], ui["reflex"]
    return m


def derive(root, scan, needs, metrics):
    stack = set(scan["stack"])
    s = {"any"} | stack | {n for n in needs}
    if stack & WEB:
        s |= {"ui", "web"}
    if stack & MOBILE:
        s |= {"ui", "mobile"}
    if stack & GAME:
        s.add("game")
    if stack & DATA:
        s.add("data-work")
    if stack & DATABASE:
        s.add("database")
    if stack & AI:
        s.add("ai")
    if needs & {"design", "landing", "revamp"}:
        s |= {"ui", "design"}
    if "ui" in s and not (root / "DESIGN.md").exists():
        s.add("no-design-doc")
    if "ui" in s and metrics.get("ui_floor"):
        s.add("ui-floor-failing")
    if "ui" in s and metrics.get("ui_reflex", 0) >= 5:
        s.add("looks-generated")
    code, hyg, mem = scan["code"], scan["hygiene"], scan["memory"]
    has_code = code["source_files"] > 0 or metrics.get("ui_floor") is not None and bool(stack & WEB)
    if has_code:
        s.add("has-code")
        if not code["test_files"]:
            s.add("no-tests")
    if code["test_files"] or hyg["has_lint_config"]:
        s.add("has-check")
    if metrics["type_escapes"] + metrics["debug_leftovers"] >= 20:
        s.add("slop")
    if metrics["files_over_1000_lines"]:
        s.add("big-files")
    pack = mem["blueprint_pack"]
    s.add("has-plan" if pack.get("team/BUILD-PLAN.md") or pack.get("team/PHASES.md") else "no-plan")
    if not scan["instructions"]:
        s.add("no-instructions")
    if len([a for a in scan["agents"] if a["scope"] == "project"]) >= 3:
        s.add("agent-team")
    if metrics["uncapped_loops"]:
        s.add("uncapped-loop")
    if metrics["security_flags"]:
        s.add("security-flag")
    if stack & {"stripe", "auth"} or needs & {"payments", "personal-data"}:
        s.add("sensitive")
    if stack & {"vercel", "netlify", "fly", "docker", "github-actions"}:
        s.add("ships")
    return s


def level(root, scan, metrics):
    """A ladder every project can climb. Each rung is a fact on disk, not an opinion."""
    hyg, pack = scan["hygiene"], scan["memory"]["blueprint_pack"]
    reports = list((root / "team" / "reports").glob("*-judge.md"))
    retros = list((root / "team" / "reports").glob("retro-*.md"))
    evals = (root / "team" / "evals").is_dir()
    past = sum(1 for r in rows(root) if r.get("type") == "run")
    rungs = [
        ("Safe", [(hyg["git"], "put the project under git"), (metrics["security_flags"] == 0, "clear the security flags")]),
        ("Steady", [(bool(scan["instructions"]), "add a lean AGENTS.md or CLAUDE.md"),
                    (metrics["test_files"] > 0, "add a first test on the core action"),
                    (hyg["has_lint_config"] or hyg["has_ci"], "wire a linter or CI")]),
        ("Planned", [(pack["team/BUILD-PLAN.md"], "write the build plan"), (pack["team/PHASES.md"], "write the phases"),
                     (metrics["logged_entries"] > 0, "start the task log")]),
        ("Checked", [(pack["team/LOOP.md"], "write team/LOOP.md"), (bool(reports), "have the judge decide a card"),
                     (metrics["uncapped_loops"] == 0, "cap every loop"),
                     (not metrics.get("ui_floor"), "clear the UI floor findings")]),
        ("Evolving", [(past >= 2, "record two Overseer runs"), (bool(retros) or evals, "run a retro or an agent eval")]),
    ]
    reached, name = 0, "Unblessed"
    for i, (title, checks) in enumerate(rungs, 1):
        todo = [why for ok, why in checks if not ok]
        if todo:
            return {"level": reached, "name": name, "next": title, "todo": todo}
        reached, name = i, title
    return {"level": reached, "name": name, "next": None, "todo": []}


def rows(root):
    out = []
    try:
        for line in (root / "team" / "evolution.jsonl").read_text(encoding="utf-8").splitlines():
            try:
                row = json.loads(line)
            except ValueError:
                continue
            if isinstance(row, dict):
                out.append(row)
    except OSError:
        pass
    return out


def decisions(root):
    """Latest decision per capability."""
    return {r["id"]: r for r in rows(root) if r.get("type") == "decision" and r.get("id")}


def installed(scan, use_user):
    names = {p["plugin"].split("@")[0].lower() for p in scan["settings"]["plugins"] if p["enabled"]}
    names |= {s["name"].lower() for s in scan["skills"] if s["name"]}
    if use_user:
        home = Path.home() / ".claude"
        for f in ("settings.json", "settings.local.json"):
            data = load(home / f) or {}
            names |= {k.split("@")[0].lower() for k, on in (data.get("enabledPlugins") or {}).items() if on}
        if (home / "skills").is_dir():
            names |= {p.name.lower() for p in (home / "skills").iterdir()}
    return names


def match_one(item, signals):
    when = item["when"]
    hit = sorted(set(when.get("any", [])) & signals)
    if when.get("any") and not hit:
        return None
    if not set(when.get("all", [])) <= signals or set(when.get("not", [])) & signals:
        return None
    return sorted(set(hit) | set(when.get("all", [])))


def build(root, scan, needs, use_user=True):
    data = directory()
    ui = ui_counts(root) if (set(scan["stack"]) & (WEB | {"expo", "react-native"})) or needs & {"design", "landing", "revamp"} else None
    metrics = measure(root, scan, ui)
    signals = derive(root, scan, needs, metrics)
    have, said = installed(scan, use_user), decisions(root)
    forged = {a["name"] for a in scan["agents"] if a["scope"] == "project"}
    kit = []
    for item in data["capabilities"]:
        hit = match_one(item, signals)
        if hit is None:
            continue
        entry = {k: item[k] for k in ("id", "kind", "name", "stage", "why") if k in item}
        entry.update({k: item[k] for k in ("how", "install", "caution", "group", "check") if k in item})
        entry["because"] = [h for h in hit if h != "any"] or ["every project"]
        entry["score"] = 10 * item.get("priority", 2) + len([h for h in hit if h != "any"])
        entry["status"] = "new"
        missing = [r for r in item.get("requires", []) if r not in signals]
        if missing:
            entry["status"], entry["blocked_by"] = "not yet", [data["signals"].get(m, m) for m in missing]
        if item["kind"] == "upstream" and item.get("plugin", item["name"]).lower() in have:
            entry["status"] = "installed"
        if item["kind"] == "agent" and item["name"] in forged:
            entry["status"] = "in place"
        past = said.get(item["id"])
        if past and entry["status"] not in ("installed", "in place"):
            fresh = sorted(set(entry["because"]) - set(past.get("because", [])) - {"every project"})
            if past["status"] in ("declined", "removed") and fresh:
                entry["status"], entry["reconsider"] = "reconsider", fresh
            else:
                entry["status"] = past["status"]
        kit.append(entry)
    kit.sort(key=lambda e: (KINDS.index(e["kind"]), -e["score"], e["id"]))
    best = {}
    for e in kit:                       # one pick per overlapping group: an installed one, else the best fit
        if "group" in e and e["status"] not in ("declined", "removed"):
            rank = (e["status"] == "installed", e["status"] in ("accepted", "applied"), e["score"])
            if e["group"] not in best or rank > best[e["group"]][0]:
                best[e["group"]] = (rank, e["id"])
    for e in kit:
        if "group" in e and e["status"] in ("new", "reconsider") and best.get(e["group"], (0, ""))[1] != e["id"]:
            e["status"], e["instead"] = "alternative", best[e["group"]][1]
    agents = [e for e in kit if e["kind"] == "agent" and e["status"] in ("new", "reconsider", "accepted", "applied", "in place")]
    for e in agents[MAX_AGENTS:]:
        if e["status"] == "new":
            e["status"] = "later"
    return {"date": date.today().isoformat(), "directory": data["version"], "needs": sorted(needs), "signals": sorted(signals),
            "metrics": metrics, "level": level(root, scan, metrics), "kit": kit,
            "known": sorted(i["id"] for i in data["capabilities"])}


def show(result):
    lv = result["level"]
    print(f"# Kit\n\n**Signals:** {', '.join(x for x in result['signals'] if x != 'any')}  ")
    print(f"**Level:** {lv['level']} of 5, {lv['name']}." + (f" Next is {lv['next']}: {'; '.join(lv['todo'])}." if lv["next"] else ""))
    for kind in KINDS:
        group = [e for e in result["kit"] if e["kind"] == kind and e["status"] in
                 ("new", "reconsider", "not yet", "accepted", "applied", "installed", "in place")]
        if not group:
            continue
        print(f"\n## {TITLES[kind]}")
        for e in group:
            tag = "" if e["status"] == "new" else f" [{e['status']}]"
            print(f"- **{e['name']}** (`{e['id']}`, {e['stage']}){tag}: {e['why']} Because: {', '.join(e['because'])}.")
            if e.get("reconsider"):
                print(f"  - Declined before. New since then: {', '.join(e['reconsider'])}.")
            if e.get("blocked_by"):
                print(f"  - Needs first: {'; '.join(e['blocked_by'])}.")
            elif e.get("how"):
                print(f"  - How: {e['how']}")
            if e.get("check"):
                print(f"  - Ends when: `{e['check']}` exits 0.")
            if e.get("install") and e["status"] != "installed":
                print(f"  - Install: {e['install']}")
            if e.get("caution") and e["status"] != "installed":
                print(f"  - Watch: {e['caution']}")
    other = [e for e in result["kit"] if e["status"] == "alternative"]
    if other:
        print("\nAlso fits, but overlaps a pick above: " + ", ".join(f"{e['name']} (instead of {e['instead']})" for e in other) + ".")
    quiet = [e for e in result["kit"] if e["status"] in ("declined", "removed", "later")]
    if quiet:
        print("Not proposed: " + ", ".join(f"{e['name']} ({e['status']})" for e in quiet) + ".")


def check():
    data, problems = directory(), []
    vocabulary, seen = set(data["signals"]) | set(data["needs"]), set()
    scanner = (HERE / "overseer_scan.py").read_text(encoding="utf-8")
    for item in data["capabilities"]:
        i = item.get("id", "?")
        if i in seen:
            problems.append(f"{i}: duplicate id")
        seen.add(i)
        for field in ("id", "kind", "name", "when", "stage", "why"):
            if not item.get(field):
                problems.append(f"{i}: missing {field}")
        kind, name = item.get("kind"), item.get("name", "")
        if kind not in KINDS:
            problems.append(f"{i}: unknown kind {kind}")
        if kind == "skill" and not (SKILLS / name / "SKILL.md").is_file():
            problems.append(f"{i}: no bundle skill {name}")
        if kind == "agent" and not (HERE.parent / "templates" / "agents" / f"{name}.md").is_file():
            problems.append(f"{i}: no agent template {name}")
        if kind == "tool" and not (SKILLS / item.get("source", "missing")).is_file():
            problems.append(f"{i}: no tool file {item.get('source')}")
        if kind == "workflow" and item.get("bundled", True) and not (SKILLS / "workflow" / "workflows" / f"{name}.json").is_file():
            problems.append(f"{i}: no workflow {name}")
        if kind == "loop" and not item.get("check"):
            problems.append(f"{i}: a loop needs a check that ends it")
        if kind == "upstream" and not (item.get("install") and item.get("vetted")):
            problems.append(f"{i}: upstream needs install and vetted")
        used = [t for part in item.get("when", {}).values() for t in part] + item.get("requires", [])
        for tag in used:
            if tag not in vocabulary and not re.search(rf'"{re.escape(tag)}"', scanner):
                problems.append(f"{i}: unknown signal {tag}")
    return problems


def main(argv=None):
    ap = argparse.ArgumentParser(description="Match a project to the capabilities that fit it.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    m = sub.add_parser("match")
    m.add_argument("project", nargs="?", default=".")
    m.add_argument("--scan")
    m.add_argument("--need", action="append", default=[], help="what the owner said, from `kit.py needs`; repeatable")
    m.add_argument("--json")
    m.add_argument("--no-user", action="store_true", help="do not look at ~/.claude for installed plugins")
    sub.add_parser("needs")
    sub.add_parser("check")
    a = ap.parse_args(argv)
    if a.cmd == "needs":
        for tag, meaning in directory()["needs"].items():
            print(f"{tag:14} {meaning}")
        return 0
    if a.cmd == "check":
        problems = check()
        print("\n".join(problems) or f"kit: {len(directory()['capabilities'])} capabilities, all resolve")
        return 1 if problems else 0
    root = Path(a.project).resolve()
    if not root.is_dir():
        print(f"kit: no such folder {root}", file=sys.stderr)
        return 2
    needs = {n for part in a.need for n in part.split(",") if n}
    unknown = needs - set(directory()["needs"])
    if unknown:
        print(f"kit: unknown need {', '.join(sorted(unknown))} (see: kit.py needs)", file=sys.stderr)
        return 2
    scan_path = Path(a.scan) if a.scan else root / ".overseer" / "scan.json"
    scan = load(scan_path)
    if not scan or "hygiene" not in scan:
        print(f"kit: no usable scan at {scan_path}; run overseer_scan.py {a.project} --json {scan_path} first", file=sys.stderr)
        return 2
    previous = load(root / ".overseer" / "kit.json") or {}
    if not needs and previous.get("needs"):
        needs = set(previous["needs"]) & set(directory()["needs"])
    result = build(root, scan, needs, not a.no_user)
    out = Path(a.json) if a.json else root / ".overseer" / "kit.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, indent=2), encoding="utf-8")
    show(result)
    return 0


if __name__ == "__main__":
    sys.exit(main())
