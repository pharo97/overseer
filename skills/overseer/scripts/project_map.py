#!/usr/bin/env python3
"""Project map: a reusable, structural model of a project so agents stop rediscovering it.

Usage:
  python3 -I project_map.py [PROJECT_DIR]            build (or rebuild) the map
  python3 -I project_map.py [PROJECT_DIR] --check    exit 0 if the map is fresh, 1 if stale or missing
  python3 -I project_map.py [PROJECT_DIR] --if-stale rebuild only when stale

Writes .overseer/project-map.json (machine) and team/PROJECT-MAP.md (human; .overseer/ when there is no team/).
Reads only; records environment variable NAMES, never values. Standard library only.
Idea credits: aider's repo map (a compact ranked map beats re-reading files) and ECC's skill-stocktake
results cache (re-audit only what changed).
"""
import hashlib
import importlib.util
import json
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCHEMA = "overseer.project-map.v1"
SKIP_DIRS = {".git", "node_modules", "dist", "build", ".next", ".nuxt", "out", "vendor", ".venv", "venv",
             "__pycache__", "target", ".turbo", ".cache", "coverage", "Pods", "Library", "DerivedData",
             ".gradle", "Intermediate", "Binaries", ".godot", ".overseer", ".svelte-kit", ".expo"}
LANGS = {".ts": "TypeScript", ".tsx": "TypeScript", ".js": "JavaScript", ".jsx": "JavaScript", ".mjs": "JavaScript",
         ".cjs": "JavaScript", ".py": "Python", ".go": "Go", ".rs": "Rust", ".rb": "Ruby", ".java": "Java",
         ".kt": "Kotlin", ".swift": "Swift", ".cs": "C#", ".dart": "Dart", ".vue": "Vue", ".svelte": "Svelte",
         ".php": "PHP", ".gd": "GDScript", ".cpp": "C++", ".c": "C", ".h": "C/C++", ".sql": "SQL",
         ".css": "CSS", ".scss": "CSS", ".html": "HTML", ".sh": "Shell", ".tf": "Terraform"}
COMMAND_KINDS = [("test:e2e", r"e2e|playwright|cypress"), ("test", r"^test|:test$|vitest|jest|pytest"),
                 ("typecheck", r"typecheck|type-check|tsc"), ("lint", r"lint"), ("format", r"format|prettier"),
                 ("build", r"^build"), ("dev", r"^dev$|^start$|^serve"), ("migrate", r"migrat|db:"),
                 ("deploy", r"deploy|release")]
LOCKFILES = {"pnpm-lock.yaml": "pnpm", "yarn.lock": "yarn", "package-lock.json": "npm", "bun.lockb": "bun",
             "bun.lock": "bun", "uv.lock": "uv", "poetry.lock": "poetry", "Pipfile.lock": "pipenv",
             "Cargo.lock": "cargo", "go.sum": "go", "Gemfile.lock": "bundler"}
JS_ROUTE = re.compile(r"\b(?:app|router|server|api|route)\.(get|post|put|patch|delete)\(\s*['\"`](/[^'\"`]*)")
PY_ROUTE = re.compile(r"@(?:app|router|bp|api|blueprint)\.(get|post|put|patch|delete|route)\(\s*['\"](/[^'\"]*)")
SQL_TABLE = re.compile(r"create\s+table\s+(?:if\s+not\s+exists\s+)?(?:[\w\"]+\.)?\"?(\w+)\"?", re.I)
MODEL_PATTERNS = [("prisma", re.compile(r"^model\s+(\w+)\s*\{", re.M)),
                  ("drizzle", re.compile(r"(?:pgTable|mysqlTable|sqliteTable)\(\s*['\"](\w+)")),
                  ("django", re.compile(r"^class\s+(\w+)\((?:models\.)?Model\)", re.M)),
                  ("sqlalchemy", re.compile(r"__tablename__\s*=\s*['\"](\w+)"))]
ENV_USE = re.compile(r"process\.env\.([A-Z][A-Z0-9_]+)|import\.meta\.env\.([A-Z][A-Z0-9_]+)"
                     r"|os\.environ(?:\.get)?\(?\[?\s*['\"]([A-Z][A-Z0-9_]+)|getenv\(\s*['\"]([A-Z][A-Z0-9_]+)")
ROLE_HINTS = {"src": "source", "app": "application", "apps": "applications", "packages": "packages",
              "lib": "library", "libs": "libraries", "server": "server", "api": "API", "web": "web client",
              "client": "client", "frontend": "frontend", "backend": "backend", "components": "UI components",
              "pages": "pages", "tests": "tests", "test": "tests", "e2e": "end-to-end tests", "docs": "docs",
              "scripts": "scripts", "migrations": "database migrations", "supabase": "Supabase project",
              "prisma": "Prisma schema", "db": "database", "infra": "infrastructure", "terraform": "infrastructure",
              ".github": "CI", "public": "static assets", "assets": "assets", "team": "Overseer project memory",
              ".claude": "Claude Code setup", "ios": "iOS app", "android": "Android app", "mobile": "mobile app"}
MAX_FILE_BYTES = 400_000


def read(path):
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as fh:
            return fh.read(MAX_FILE_BYTES)
    except OSError:
        return ""


def walk(root):
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS and (not d.startswith(".") or d in (".github", ".claude")))
        for name in sorted(filenames):
            yield Path(dirpath) / name


GENERATED = {"PROJECT-MAP.md"}


def fingerprint(files, root):
    """Hash of paths and sizes. Cheap, and ignores the map's own output so a build is immediately fresh."""
    h = hashlib.sha256()
    for f in files:
        if f.name in GENERATED:
            continue
        try:
            h.update(f"{f.relative_to(root)}:{f.stat().st_size}\n".encode())
        except OSError:
            continue
    return h.hexdigest()[:16]


def load_scanner():
    spec = importlib.util.spec_from_file_location("overseer_scan", HERE / "overseer_scan.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def classify(name, command):
    for kind, pattern in COMMAND_KINDS:
        if re.search(pattern, name) or (kind.startswith("test") and re.search(pattern, command)):
            return kind
    return None


def commands(root, files):
    found, manager = [], None
    for lock, mgr in LOCKFILES.items():
        if (root / lock).exists():
            manager = manager or mgr
    runner = {"pnpm": "pnpm", "yarn": "yarn", "bun": "bun run"}.get(manager, "npm run")
    for pj in [f for f in files if f.name == "package.json"]:
        try:
            scripts = json.loads(read(pj)).get("scripts", {})
        except json.JSONDecodeError:
            continue
        where = str(pj.parent.relative_to(root)) or "."
        for name, cmd in scripts.items():
            kind = classify(name, cmd)
            if kind:
                prefix = "" if where == "." else f"cd {where} && "
                found.append({"kind": kind, "run": f"{prefix}{runner} {name}", "where": where, "script": cmd[:120]})
    makefile = root / "Makefile"
    if makefile.exists():
        for target in re.findall(r"^([a-zA-Z][\w-]*):", read(makefile), re.M):
            kind = classify(target, "")
            if kind:
                found.append({"kind": kind, "run": f"make {target}", "where": ".", "script": "Makefile"})
    pyproject = read(root / "pyproject.toml")
    if "pytest" in pyproject or (root / "pytest.ini").exists():
        found.append({"kind": "test", "run": "pytest", "where": ".", "script": "pytest config"})
    if "ruff" in pyproject:
        found.append({"kind": "lint", "run": "ruff check .", "where": ".", "script": "ruff config"})
    if "mypy" in pyproject or (root / "mypy.ini").exists():
        found.append({"kind": "typecheck", "run": "mypy .", "where": ".", "script": "mypy config"})
    if (root / "go.mod").exists():
        found.append({"kind": "test", "run": "go test ./...", "where": ".", "script": "go.mod"})
    if (root / "Cargo.toml").exists():
        found.append({"kind": "test", "run": "cargo test", "where": ".", "script": "Cargo.toml"})
    return manager, found


def next_route(rel):
    parts = list(rel.parts)
    base = parts.index("app") if "app" in parts else parts.index("pages")
    segs = [p for p in parts[base + 1:-1] if not (p.startswith("(") and p.endswith(")")) and not p.startswith("@")]
    stem = rel.stem
    if parts[base] == "pages" and stem not in ("index", "_app", "_document"):
        segs.append(stem)
    if parts[base] == "pages" and stem in ("_app", "_document"):
        return None
    return "/" + "/".join(segs)


def routes(root, files):
    out = []
    for f in files:
        rel = f.relative_to(root)
        if f.suffix in (".ts", ".tsx", ".js", ".jsx") and ("app" in rel.parts or "pages" in rel.parts):
            if f.stem in ("page", "route") and "app" in rel.parts:
                path = next_route(rel)
                out.append({"method": "PAGE" if f.stem == "page" else "API", "path": path, "file": str(rel)})
                continue
            if "pages" in rel.parts and "app" not in rel.parts:
                path = next_route(rel)
                if path:
                    out.append({"method": "API" if "/api" in path else "PAGE", "path": path, "file": str(rel)})
                continue
        if f.suffix in (".ts", ".js", ".mjs", ".py"):
            text = read(f)
            pattern = PY_ROUTE if f.suffix == ".py" else JS_ROUTE
            for method, path in pattern.findall(text):
                out.append({"method": method.upper(), "path": path, "file": str(rel)})
    return out[:300]


def data_models(root, files):
    tables, models = [], []
    for f in files:
        rel = str(f.relative_to(root))
        if f.suffix == ".sql":
            tables += [{"name": n, "file": rel} for n in SQL_TABLE.findall(read(f))]
        elif f.suffix in (".prisma", ".ts", ".js", ".py"):
            text = read(f)
            for kind, pattern in MODEL_PATTERNS:
                if kind == "prisma" and f.suffix != ".prisma":
                    continue
                models += [{"name": n, "kind": kind, "file": rel} for n in pattern.findall(text)]
    seen, unique = set(), []
    for t in tables:
        if t["name"].lower() not in seen:
            seen.add(t["name"].lower())
            unique.append(t)
    return unique, models


def env_names(root, files):
    declared = set()
    for name in (".env.example", ".env.sample", ".env.template", ".env.local.example"):
        for line in read(root / name).splitlines():
            m = re.match(r"\s*(?:export\s+)?([A-Z][A-Z0-9_]+)\s*=", line)
            if m:
                declared.add(m.group(1))
    used = set()
    for f in files:
        if f.suffix in (".ts", ".tsx", ".js", ".jsx", ".mjs", ".py"):
            for groups in ENV_USE.findall(read(f)):
                used.update(g for g in groups if g)
    return sorted(declared), sorted(used - declared)


def ci_and_deploy(root):
    jobs = []
    wf = root / ".github" / "workflows"
    if wf.is_dir():
        for f in sorted(wf.glob("*.y*ml")):
            text = read(f)
            names = re.findall(r"^  ([a-zA-Z0-9_-]+):\s*$", text.split("jobs:", 1)[-1], re.M)
            triggers = re.findall(r"^\s{2}(push|pull_request|schedule|workflow_dispatch|release):", text, re.M)
            jobs.append({"file": f.name, "jobs": names[:10], "triggers": sorted(set(triggers))})
    targets = [name for name, marker in (("vercel", "vercel.json"), ("fly", "fly.toml"), ("netlify", "netlify.toml"),
                                         ("docker", "Dockerfile"), ("render", "render.yaml"), ("railway", "railway.json"),
                                         ("supabase", "supabase/config.toml"), ("firebase", "firebase.json"),
                                         ("serverless", "serverless.yml"), ("cloudflare", "wrangler.toml"))
               if (root / marker).exists()]
    if list(root.glob("*.tf")) or (root / "terraform").is_dir():
        targets.append("terraform")
    if (root / "k8s").is_dir() or (root / "kubernetes").is_dir() or (root / "helm").is_dir():
        targets.append("kubernetes")
    return jobs, targets


def layout(root, files):
    counts = {}
    for f in files:
        top = f.relative_to(root).parts[0] if len(f.relative_to(root).parts) > 1 else "(root)"
        counts[top] = counts.get(top, 0) + 1
    return [{"dir": d, "files": n, "role": ROLE_HINTS.get(d.lower(), "")} for d, n in sorted(counts.items(), key=lambda x: -x[1])][:25]


def ownership(root):
    owners = []
    for f in sorted((root / ".claude" / "agents").glob("*.md")) if (root / ".claude" / "agents").is_dir() else []:
        text = read(f)
        own = re.search(r"\*\*You own:\*\*\s*(.+)", text)
        forbid = re.search(r"\*\*You must not touch:\*\*\s*(.+)", text)
        owners.append({"agent": f.stem, "owns": own.group(1).strip() if own else "",
                       "must_not_touch": forbid.group(1).strip() if forbid else ""})
    return owners


def build(root):
    files = list(walk(root))
    scan = load_scanner()
    stack, manifests = scan.detect_stack(root)
    manager, cmds = commands(root, files)
    tables, models = data_models(root, files)
    declared, undeclared = env_names(root, files)
    ci, deploy = ci_and_deploy(root)
    langs = {}
    for f in files:
        lang = LANGS.get(f.suffix)
        if lang:
            langs[lang] = langs.get(lang, 0) + 1
    tests = [str(f.relative_to(root)) for f in files if re.search(r"(^|/)(tests?|__tests__|e2e|spec)/|\.(test|spec)\.\w+$|(^|/)test_\w+\.py$", str(f.relative_to(root)))]
    agents = scan.scan_agents(root / ".claude", root, "project")
    skills = scan.scan_skills(root / ".claude", root, "project")
    return {
        "schema": SCHEMA,
        "generated": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "fingerprint": fingerprint(files, root),
        "files": len(files),
        "languages": dict(sorted(langs.items(), key=lambda x: -x[1])),
        "stack": stack,
        "manifests": manifests,
        "package_manager": manager,
        "layout": layout(root, files),
        "commands": cmds,
        "routes": routes(root, files),
        "data": {"sql_tables": tables, "models": models},
        "env": {"declared": declared, "used_but_undeclared": undeclared},
        "tests": {"files": len(tests), "sample": tests[:10]},
        "ci": ci,
        "deploy": deploy,
        "ai": {"agents": [a["name"] for a in agents], "skills": [s["name"] for s in skills],
               "instructions": [p for p in ("CLAUDE.md", "AGENTS.md") if (root / p).exists()]},
        "ownership": ownership(root),
    }


def render(m):
    lines = [f"# Project map", "",
             f"Generated {m['generated']} by `project_map.py` (fingerprint `{m['fingerprint']}`). "
             "Regenerate with `project_map.py --if-stale`; do not hand-edit.", ""]
    lines += ["## Stack", f"- {', '.join(m['stack']) or 'unknown'}",
              f"- Languages: {', '.join(f'{k} ({v})' for k, v in list(m['languages'].items())[:8]) or 'none'}",
              f"- Package manager: {m['package_manager'] or 'none detected'}", ""]
    lines += ["## Commands"] + ([f"- **{c['kind']}**: `{c['run']}`" for c in m["commands"]] or ["- none detected"]) + [""]
    lines += ["## Layout"] + [f"- `{d['dir']}/` {d['files']} files" + (f": {d['role']}" if d["role"] else "") for d in m["layout"][:15]] + [""]
    if m["routes"]:
        lines += [f"## Routes ({len(m['routes'])})"] + [f"- {r['method']} `{r['path']}` ({r['file']})" for r in m["routes"][:40]] + [""]
    data = m["data"]
    if data["sql_tables"] or data["models"]:
        lines += ["## Data"]
        if data["sql_tables"]:
            lines.append(f"- SQL tables ({len(data['sql_tables'])}): " + ", ".join(t["name"] for t in data["sql_tables"][:60]))
        if data["models"]:
            lines.append(f"- Models ({len(data['models'])}): " + ", ".join(f"{x['name']} ({x['kind']})" for x in data["models"][:60]))
        lines.append("")
    if m["env"]["declared"] or m["env"]["used_but_undeclared"]:
        lines += ["## Environment variables (names only)",
                  f"- Declared in the example env file: {', '.join(m['env']['declared']) or 'none'}",
                  f"- Used in code but not declared: {', '.join(m['env']['used_but_undeclared']) or 'none'}", ""]
    lines += ["## Tests, CI, deploy", f"- Test files: {m['tests']['files']}"]
    lines += [f"- CI `{c['file']}`: jobs {', '.join(c['jobs']) or '?'}; on {', '.join(c['triggers']) or '?'}" for c in m["ci"]]
    lines += [f"- Deploy targets: {', '.join(m['deploy']) or 'none detected'}", ""]
    ai = m["ai"]
    lines += ["## AI environment", f"- Instructions: {', '.join(ai['instructions']) or 'none'}",
              f"- Agents ({len(ai['agents'])}): {', '.join(ai['agents']) or 'none'}",
              f"- Skills ({len(ai['skills'])}): {', '.join(ai['skills']) or 'none'}"]
    if m["ownership"]:
        lines += ["", "## Ownership"] + [f"- `{o['agent']}` owns {o['owns'] or '(unstated)'}" for o in m["ownership"]]
    return "\n".join(lines) + "\n"


def paths(root):
    json_path = root / ".overseer" / "project-map.json"
    md_path = (root / "team" / "PROJECT-MAP.md") if (root / "team").is_dir() else (root / ".overseer" / "PROJECT-MAP.md")
    return json_path, md_path


def is_fresh(root):
    json_path, _ = paths(root)
    if not json_path.exists():
        return False, "no map yet"
    try:
        old = json.loads(json_path.read_text())
    except json.JSONDecodeError:
        return False, "map is unreadable"
    if old.get("schema") != SCHEMA:
        return False, "map schema changed"
    current = fingerprint(list(walk(root)), root)
    return (True, "fresh") if old.get("fingerprint") == current else (False, "files changed since the map was built")


def main(argv):
    args = [a for a in argv if not a.startswith("--")]
    root = Path(args[0] if args else ".").resolve()
    if not root.is_dir():
        sys.exit(f"project_map: not a directory: {root}")
    if "--check" in argv or "--if-stale" in argv:
        fresh, why = is_fresh(root)
        if "--check" in argv:
            print(why)
            sys.exit(0 if fresh else 1)
        if fresh:
            print("project map is fresh")
            return
    m = build(root)
    json_path, md_path = paths(root)
    json_path.parent.mkdir(parents=True, exist_ok=True)
    md_path.parent.mkdir(parents=True, exist_ok=True)
    json_path.write_text(json.dumps(m, indent=2) + "\n")
    md_path.write_text(render(m))
    print(f"project map: {m['files']} files, {len(m['commands'])} commands, {len(m['routes'])} routes, "
          f"{len(m['data']['sql_tables']) + len(m['data']['models'])} data models -> {md_path.relative_to(root)}")


if __name__ == "__main__":
    main(sys.argv[1:])
