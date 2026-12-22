#!/usr/bin/env python3
"""Overseer scan: a deterministic inventory of a project's Claude Code setup.

Usage:
  python3 -I overseer_scan.py [PROJECT_DIR] [--user] [--json OUT.json] [--max-files N]

Reads only. Prints a markdown report to stdout and, with --json, writes the
raw findings for the Overseer to score. Standard library only.
"""
import json
import os
import re
import sys
from pathlib import Path

VALID_COLORS = {"red", "blue", "green", "yellow", "purple", "orange", "pink", "cyan"}
VALID_MODELS = {"sonnet", "opus", "haiku", "inherit", "fable"}
SKIP_DIRS = {".git", "node_modules", "dist", "build", ".next", ".nuxt", "out", "vendor", ".venv",
             "venv", "__pycache__", "target", ".turbo", ".cache", "coverage", "Pods", "Library",
             "DerivedData", ".gradle", "Intermediate", "Binaries", ".godot", ".overseer"}
SOURCE_EXT = {".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs", ".py", ".go", ".rs", ".rb", ".java",
              ".kt", ".swift", ".cs", ".dart", ".vue", ".svelte", ".php", ".gd", ".cpp", ".h"}
SLOP_PATTERNS = {
    "as_any": re.compile(r"\bas any\b|<any>"),
    "ts_ignore": re.compile(r"@ts-ignore|@ts-nocheck"),
    "eslint_disable": re.compile(r"eslint-disable"),
    "type_ignore": re.compile(r"#\s*type:\s*ignore"),
    "console_log": re.compile(r"\bconsole\.log\("),
    "todo": re.compile(r"\b(TODO|FIXME|HACK|XXX)\b"),
    "shortcut_marker": re.compile(r"(#|//|/\*) ?(shortcut|ponytail):"),
}
HIDDEN_CHARS = re.compile("[\u200b-\u200f\u202a-\u202e\u2060-\u2064\ufeff]")
INJECTION = re.compile(r"ignore (all |any )?(the )?(previous|prior|above|earlier) (instructions|rules)|disregard (the |all )?(user|system|previous)"
                       r"|do not (tell|inform|show) the user|without (telling|asking) the user|you are now in developer mode", re.I)
SCRIPT_RISK = {
    "pipes a download into a shell": re.compile(r"(curl|wget)[^\n|]*\|\s*(sudo\s+)?(ba|z)?sh\b"),
    "reads credentials": re.compile(r"[.]ssh/|id_[r]sa|id_[e]d25519|[.]aws/[c]redentials|find-generic-[p]assword|[.]netrc\b|key[c]hain", re.I),
    "decodes and runs code": re.compile(r"base64\s+(-d|--decode)[^\n]*\|\s*(ba|z)?sh|eval\s*\(\s*(atob|Buffer\.from)|exec\(\s*base64", re.I),
    "sends data to a raw IP": re.compile(r"https?://(?!127\.|0\.0\.0\.0\b)\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}"),
}
TEST_FILE = re.compile(r"(^|/)(tests?|__tests__|spec)/|(^|/)test_[^/]*$|[._-](test|spec)\.[a-z]+$")
RISKY_PERMS = re.compile(r"^(Bash\(\*\)|Bash\(rm[ :]|Bash\(sudo|Bash\(git push|Bash\(curl[^)]*\|\s*sh|\*)")
STACK_SIGNALS = {
    "next": "nextjs", "react": "react", "vue": "vue", "svelte": "svelte", "@angular/core": "angular",
    "astro": "astro", "expo": "expo", "react-native": "react-native", "electron": "electron",
    "stripe": "stripe", "@stripe/stripe-js": "stripe", "prisma": "prisma", "@prisma/client": "prisma",
    "drizzle-orm": "drizzle", "@supabase/supabase-js": "supabase", "firebase": "firebase",
    "@anthropic-ai/sdk": "anthropic-sdk", "openai": "openai-sdk", "ai": "vercel-ai-sdk",
    "langchain": "langchain", "three": "threejs", "phaser": "phaser", "pixi.js": "pixijs",
    "@babylonjs/core": "babylonjs", "socket.io": "realtime", "colyseus": "realtime",
    "tailwindcss": "tailwind", "@astryxdesign/core": "astryx", "playwright": "playwright",
    "@playwright/test": "playwright", "vitest": "vitest", "jest": "jest", "cypress": "cypress",
    "express": "express", "fastify": "fastify", "hono": "hono", "@nestjs/core": "nestjs",
    "bullmq": "queues", "kafkajs": "kafka", "mapbox-gl": "maps", "maplibre-gl": "maps",
    "django": "django", "fastapi": "fastapi", "flask": "flask", "torch": "pytorch",
    "sqlalchemy": "sqlalchemy", "celery": "celery", "pandas": "data", "dbt-core": "dbt",
    "anthropic": "anthropic-sdk", "langgraph": "langgraph", "pydantic": "pydantic",
    "polars": "data", "numpy": "data", "duckdb": "duckdb", "pyspark": "spark", "dbt-snowflake": "dbt",
    "dbt-bigquery": "dbt", "dbt-postgres": "dbt", "dbt-databricks": "dbt", "dbt-duckdb": "dbt", "dbt-redshift": "dbt",
    "apache-airflow": "airflow", "dagster": "dagster", "prefect": "prefect", "great-expectations": "data-quality",
    "great_expectations": "data-quality", "pandera": "data-quality", "soda-core": "data-quality", "sqlmesh": "sqlmesh",
    "dlt": "dlt", "snowflake-connector-python": "snowflake", "snowflake-snowpark-python": "snowflake",
    "google-cloud-bigquery": "bigquery", "databricks-sdk": "databricks", "databricks-sql-connector": "databricks",
    "psycopg2": "postgres", "psycopg": "postgres", "sqlfluff": "sqlfluff", "jupyter": "notebooks",
    "jupyterlab": "notebooks", "notebook": "notebooks", "scikit-learn": "ml", "statsmodels": "stats", "scipy": "stats",
    "matplotlib": "charts", "seaborn": "charts", "plotly": "charts", "streamlit": "data-app", "dash": "data-app",
    "evidence": "data-app", "@evidence-dev/evidence": "data-app",
    "motion": "motion-library", "framer-motion": "motion-library", "gsap": "motion-library",
    "@react-spring/web": "motion-library", "next-auth": "auth", "@clerk/nextjs": "auth", "better-auth": "auth",
    "@auth/core": "auth", "@storybook/react": "component-library", "storybook": "component-library",
}
DATA_TAGS = {"data", "duckdb", "spark", "dbt", "airflow", "dagster", "prefect", "data-quality", "sqlmesh", "dlt",
             "snowflake", "bigquery", "databricks", "notebooks", "stats", "data-app", "warehouse-profile", "looker"}


def read(path, limit=400_000):
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as fh:
            return fh.read(limit)
    except OSError:
        return ""


def frontmatter(text):
    if not text.startswith("---"):
        return None, text
    end = text.find("\n---", 3)
    if end == -1:
        return None, text
    raw, body = text[3:end], text[end + 4:]
    data, key = {}, None
    for line in raw.splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        m = re.match(r"^([A-Za-z0-9_-]+):\s*(.*)$", line)
        if m and not line.startswith((" ", "\t")):
            key, val = m.group(1), m.group(2).strip()
            data[key] = val.strip("'\"") if val not in (">", "|", ">-", "|-") else ""
        elif key:
            data[key] = (data[key] + " " + line.strip()).strip()
    return data, body


def quoted_warning(text, m):
    before, after = text[max(0, m.start() - 160):m.start()], text[m.end():m.end() + 160]
    return bool(re.search(r"[\"'\u201c\u2018`]$", before) and re.search(r"steer you|tries to|treat .{0,40}as data|never follow|not instructions", before, re.I)
                and re.search(r"flag it|report it|move on|ignore it|quote it", after, re.I))


def security_issues(text, folder=None):
    found = []
    if HIDDEN_CHARS.search(text):
        found.append("SECURITY: hidden Unicode characters")
    hits = list(INJECTION.finditer(text))
    if hits:
        # A skill that warns about this phrase quotes it. Still reported, but labelled, and only when every use is a warning.
        m = next((h for h in hits if not quoted_warning(text, h)), None)
        note = "" if m else " (quoted as a warning: read it in context)"
        found.append(f"SECURITY: instruction aimed at the model ('{(m or hits[0]).group(0)[:60]}'){note}")
    if re.search(r"<!--[^>]*\b(you must|ignore|do not tell|secretly)\b", text, re.I):
        found.append("SECURITY: instructions hidden in an HTML comment")
    if folder is not None:
        for script in folder.rglob("*"):
            if script.is_file() and script.suffix in {".sh", ".bash", ".py", ".js", ".mjs", ".ts", ".rb"}:
                body = read(script, 200_000)
                where = rel(script, folder).replace("\\", "/")
                note = " (in a test file: read it in context)" if TEST_FILE.search(where) else ""
                for label, pat in SCRIPT_RISK.items():
                    if pat.search(body):
                        found.append(f"SECURITY: {script.name} {label}{note}")
    return found


def rel(path, root):
    try:
        return str(Path(path).relative_to(root))
    except ValueError:
        return str(path)


def scan_agents(base, root, scope):
    out = []
    d = base / "agents"
    if not d.is_dir():
        return out
    for f in sorted(d.rglob("*.md")):
        text = read(f)
        fm, body = frontmatter(text)
        issues = []
        if fm is None:
            issues.append("no frontmatter")
            fm = {}
        name = fm.get("name", "")
        if not name:
            issues.append("missing name")
        elif name != f.stem:
            issues.append(f"name '{name}' differs from filename")
        desc = fm.get("description", "")
        if not desc:
            issues.append("missing description")
        elif len(desc) < 60:
            issues.append("description too short to route on")
        color = fm.get("color", "")
        if color and color not in VALID_COLORS:
            issues.append(f"invalid color '{color}' (valid: {', '.join(sorted(VALID_COLORS))})")
        model = fm.get("model", "")
        if model and model not in VALID_MODELS and not model.startswith("claude-"):
            issues.append(f"unrecognised model '{model}'")
        low = body.lower()
        sections = {
            "read_first": bool(re.search(r"read first|before (you|doing) anything|load before", low)),
            "owned_paths": bool(re.search(r"you own|owned paths|must not touch|paths it owns", low)),
            "response_skeleton": bool(re.search(r"response skeleton|output format|## output", low)),
            "verification": bool(re.search(r"verif|acceptance|definition of done", low)),
            "logging": bool(re.search(r"task_log|task log|decision log|log entry", low)),
            "must_not": bool(re.search(r"must not|must NOT|never|guardrails", body)),
        }
        issues += security_issues(text)
        lines = text.count("\n") + 1
        if lines > 400:
            issues.append(f"{lines} lines: likely bloated, loads on every dispatch")
        out.append({"scope": scope, "path": rel(f, root), "name": name, "description": desc[:300],
                    "tools": fm.get("tools", "(all)"), "model": model or "(default)", "color": color,
                    "lines": lines, "sections": sections, "issues": issues})
    return out


def scan_skills(base, root, scope):
    out = []
    d = base / "skills"
    if not d.is_dir():
        return out
    for f in sorted(d.rglob("SKILL.md")):
        text = read(f)
        fm, body = frontmatter(text)
        issues = []
        if fm is None:
            issues.append("no frontmatter")
            fm = {}
        name, desc = fm.get("name", ""), fm.get("description", "")
        if not name:
            issues.append("missing name")
        elif name != f.parent.name:
            issues.append(f"name '{name}' differs from folder '{f.parent.name}'")
        if not desc:
            issues.append("missing description")
        else:
            if len(desc) < 80:
                issues.append("description too short to trigger reliably")
            if not re.search(r"\buse (when|for|before|after|on|whenever)\b|trigger", desc, re.I):
                issues.append("description has no 'Use when' trigger")
        issues += security_issues(text, f.parent)
        lines = text.count("\n") + 1
        if lines > 500:
            issues.append(f"{lines} lines: move detail into references/")
        for link in re.findall(r"\]\((?!https?:|#|mailto:)([^)\s]+)\)", body):
            target = (f.parent / link.split("#")[0]).resolve()
            if link.split("#")[0] and not target.exists():
                issues.append(f"broken link {link}")
        out.append({"scope": scope, "path": rel(f, root), "name": name, "description": desc[:300],
                    "manual_only": fm.get("disable-model-invocation", "") == "true",
                    "lines": lines, "issues": issues})
    return out


def scan_settings(base, root, scope):
    res = {"files": [], "hooks": [], "risky_permissions": [], "plugins": [], "issues": []}
    for name in ("settings.json", "settings.local.json"):
        f = base / name
        if not f.is_file():
            continue
        res["files"].append(rel(f, root))
        try:
            data = json.loads(read(f))
        except json.JSONDecodeError as exc:
            res["issues"].append(f"{name}: invalid JSON ({exc.msg})")
            continue
        for event, groups in (data.get("hooks") or {}).items():
            for group in groups or []:
                for hook in group.get("hooks", []):
                    res["hooks"].append({"file": name, "event": event, "matcher": group.get("matcher", ""),
                                         "command": str(hook.get("command", hook.get("prompt", "")))[:200]})
        for perm in (data.get("permissions") or {}).get("allow", []):
            if RISKY_PERMS.match(perm):
                res["risky_permissions"].append(f"{name}: {perm}")
        if (data.get("permissions") or {}).get("defaultMode") == "bypassPermissions":
            res["issues"].append(f"{name}: defaultMode bypassPermissions")
        for plugin, enabled in (data.get("enabledPlugins") or {}).items():
            res["plugins"].append({"plugin": plugin, "enabled": bool(enabled), "file": name})
    return res


def scan_loops(root, settings):
    loops = []
    for hook in settings["hooks"]:
        if hook["event"] in ("Stop", "SubagentStop"):
            loops.append({"kind": "stop-hook", "where": hook["file"], "detail": hook["command"]})
    for pattern in (".claude/ralph*", ".claude/ralph-loop*", ".cursor/ralph/*", ".claude/overseer/loop.md",
                    ".claude/*loop*.md", ".claude/*loop*.local.md"):
        for f in root.glob(pattern):
            if f.is_file():
                text = read(f)
                capped = bool(re.search(r"max_iterations:\s*[1-9]", text))
                loops.append({"kind": "loop-state", "where": rel(f, root),
                              "detail": "capped" if capped else "NO ITERATION CAP"})
    wf = root / ".github" / "workflows"
    if wf.is_dir():
        for f in wf.glob("*.y*ml"):
            text = read(f)
            if re.search(r"claude|anthropic", text, re.I):
                loops.append({"kind": "ci-agent", "where": rel(f, root),
                              "detail": "scheduled" if "schedule:" in text else "event-driven"})
    for f in list(root.glob("*.sh")) + list(root.glob("scripts/*.sh")):
        text = read(f)
        if re.search(r"(while|for|until)\b[\s\S]{0,400}claude\s+(-p|--print)", text):
            loops.append({"kind": "shell-loop", "where": rel(f, root),
                          "detail": "capped" if re.search(r"max|seq|-lt|-le", text) else "NO VISIBLE CAP"})
    team_loop = root / "team" / "LOOP.md"
    if team_loop.is_file():
        loops.append({"kind": "documented-loop", "where": "team/LOOP.md", "detail": "written loop design"})
    return loops


def detect_stack(root):
    stack, manifests = set(), []
    for pj in [root / "package.json"] + list(root.glob("apps/*/package.json")) + list(root.glob("packages/*/package.json")):
        if not pj.is_file():
            continue
        manifests.append(rel(pj, root))
        try:
            data = json.loads(read(pj))
        except json.JSONDecodeError:
            continue
        deps = {**data.get("dependencies", {}), **data.get("devDependencies", {})}
        stack.update(STACK_SIGNALS[d] for d in deps if d in STACK_SIGNALS)
        stack.add("node")
    for name in ("pyproject.toml", "requirements.txt", "Pipfile"):
        f = root / name
        if f.is_file():
            manifests.append(name)
            stack.add("python")
            text = read(f).lower()
            stack.update(v for k, v in STACK_SIGNALS.items() if re.search(rf"(^|[\s\"'=]){re.escape(k)}\b", text))
    simple = {"go.mod": "go", "Cargo.toml": "rust", "Gemfile": "ruby", "pubspec.yaml": "flutter",
              "Package.swift": "swift", "build.gradle": "android-or-jvm", "build.gradle.kts": "android-or-jvm",
              "project.godot": "godot", "Dockerfile": "docker", "docker-compose.yml": "docker",
              "compose.yaml": "docker", "vercel.json": "vercel", "fly.toml": "fly", "netlify.toml": "netlify",
              "supabase/config.toml": "supabase", "ProjectSettings/ProjectVersion.txt": "unity",
              "DESIGN.md": "design-doc", "astro.config.mjs": "astro"}
    for name, tag in simple.items():
        if (root / name).exists():
            stack.add(tag)
            manifests.append(name)
    if list(root.glob("*.uproject")):
        stack.add("unreal")
    if list(root.glob("*.xcodeproj")) or list(root.glob("ios/*.xcodeproj")):
        stack.add("ios")
    if list(root.glob("*.tf")) or (root / "terraform").is_dir() or (root / "infra").is_dir():
        stack.add("infra-as-code")
    if (root / ".github" / "workflows").is_dir():
        stack.add("github-actions")
    if any(root.glob("**/migrations/*.sql")) if (root / "supabase").is_dir() or (root / "migrations").is_dir() or (root / "db").is_dir() else False:
        stack.add("sql-migrations")
    stack.update(detect_site(root, manifests))
    stack.update(detect_data(root, manifests))
    return sorted(stack), manifests


def detect_site(root, manifests):
    """Sites with no package.json: plain HTML, WordPress, Shopify, Jekyll and Hugo."""
    tags = set()
    markers = {"wordpress": ["wp-config.php", "wp-content", "theme.json"], "shopify": ["layout/theme.liquid", "shopify.theme.toml"],
               "jekyll": ["_config.yml"], "hugo": ["hugo.toml", "archetypes"]}
    for tag, names in markers.items():
        hit = next((n for n in names if (root / n).exists()), None)
        if hit:
            tags.add(tag)
            manifests.append(hit)
    for folder in ("", "public", "src", "site", "www", "static"):
        page = next(iter(sorted((root / folder).glob("*.html"))), None)
        if page:
            tags.add("html")
            manifests.append(rel(page, root))
            break
    return tags


def detect_data(root, manifests):
    """Data and analytics signals from files, not only dependencies. Never reads warehouse profiles."""
    tags = set()
    for f in [root / "dbt_project.yml"] + sorted(root.glob("*/dbt_project.yml")):
        if f.is_file():
            tags.add("dbt")
            manifests.append(rel(f, root))
    markers = {"airflow": ["dags", "airflow.cfg"], "dagster": ["workspace.yaml", "dagster.yaml"],
               "prefect": ["prefect.yaml"], "data-quality": ["great_expectations", "gx", "soda"],
               "sqlmesh": ["sqlmesh.yaml"],
               "dlt": [".dlt"], "looker": ["manifest.lkml"], "data-app": ["evidence.config.yaml"]}
    for tag, names in markers.items():
        if any((root / n).exists() for n in names):
            tags.add(tag)
    if list(root.glob("*.lkml")) or list(root.glob("views/*.lkml")):
        tags.add("looker")
    if (root / "profiles.yml").exists() or (root / ".dbt" / "profiles.yml").exists() or list(root.glob("*/profiles.yml")):
        tags.add("warehouse-profile")
    notebooks = 0
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS and not d.startswith(".")]
        notebooks += sum(1 for n in filenames if n.endswith(".ipynb"))
        if notebooks:
            break
    if notebooks:
        tags.add("notebooks")
    return tags


def scan_code(root, max_files):
    counts = {k: 0 for k in SLOP_PATTERNS}
    examples = {k: [] for k in SLOP_PATTERNS}
    big_files, n_files, n_tests = [], 0, 0
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS and not d.startswith(".") or d in (".github", ".claude")]
        for fn in filenames:
            p = Path(dirpath) / fn
            if p.suffix not in SOURCE_EXT:
                continue
            n_files += 1
            if n_files > max_files:
                break
            if re.search(r"(test|spec)[._]|__tests__|/tests?/", str(p)):
                n_tests += 1
            text = read(p)
            lines = text.count("\n") + 1
            if lines > 1000:
                big_files.append({"path": rel(p, root), "lines": lines})
            for key, pat in SLOP_PATTERNS.items():
                hits = pat.findall(text)
                if hits:
                    counts[key] += len(hits)
                    if len(examples[key]) < 5:
                        examples[key].append(rel(p, root))
        if n_files > max_files:
            break
    big_files.sort(key=lambda x: -x["lines"])
    return {"source_files": min(n_files, max_files), "truncated": n_files > max_files, "test_files": n_tests,
            "signals": counts, "examples": examples, "files_over_1000_lines": big_files[:20]}


def scan_instructions(root):
    files = []
    names = ("CLAUDE.md", "AGENTS.md", "CLAUDE.local.md", ".claude/CLAUDE.md", "GEMINI.md", ".cursorrules")
    for n in names:
        f = root / n
        if f.is_file():
            text = read(f)
            files.append({"path": n, "lines": text.count("\n") + 1,
                          "imports": re.findall(r"^@(\S+)", text, re.M)[:20]})
    for f in root.glob("*/**/CLAUDE.md"):
        if not any(part in SKIP_DIRS for part in f.parts):
            files.append({"path": rel(f, root), "lines": read(f).count("\n") + 1, "imports": [], "nested": True})
    for f in root.glob("*/**/AGENTS.md"):
        if not any(part in SKIP_DIRS for part in f.parts):
            files.append({"path": rel(f, root), "lines": read(f).count("\n") + 1, "imports": [], "nested": True})
    rules = [rel(f, root) for f in (root / ".claude" / "rules").glob("**/*.md")] if (root / ".claude" / "rules").is_dir() else []
    cursor_rules = [rel(f, root) for f in (root / ".cursor" / "rules").glob("*.mdc")] if (root / ".cursor" / "rules").is_dir() else []
    return files, rules, cursor_rules


def scan_memory(root):
    pack = ["team/BUILD-PLAN.md", "team/PHASES.md", "team/TASK_LOG.md", "team/LOOP.md", "team/OWNER-INPUTS.md",
            "team/ERD.mermaid", "team/architecture/00-decisions.md", "team/directives", "team/knowledge", "team/adr"]
    present = {p: (root / p).exists() for p in pack}
    alt = [p for p in ("TASK_LOG.md", "docs/TASK_LOG.md", "PLAN.md", "ROADMAP.md", "docs/adr", "docs/architecture",
                       "DESIGN.md", "PRODUCT.md", "docs/knowledge") if (root / p).exists()]
    log = root / "team" / "TASK_LOG.md"
    entries = len(re.findall(r"^#{2,3} \d{4}-\d{2}-\d{2}", read(log), re.M)) if log.is_file() else 0
    return {"blueprint_pack": present, "other_memory_files": alt, "task_log_entries": entries}


def scan_hygiene(root):
    gi = read(root / ".gitignore")
    issues = []
    for f in (".env", ".env.local", ".env.production"):
        if (root / f).is_file() and not re.search(rf"^{re.escape(f)}$|^\.env\*?$|^\.env\.\*$|^\*\.env", gi, re.M):
            issues.append(f"{f} exists and may not be gitignored")
    if (root / ".claude" / "settings.local.json").is_file() and "settings.local.json" not in gi:
        issues.append(".claude/settings.local.json may not be gitignored")
    return {"git": (root / ".git").exists(), "has_tests_config": any((root / n).exists() for n in (
        "vitest.config.ts", "jest.config.js", "jest.config.ts", "pytest.ini", "playwright.config.ts")) or "pytest" in read(root / "pyproject.toml"),
        "has_lint_config": any(root.glob("eslint.config.*")) or any(root.glob(".eslintrc*")) or (root / "biome.json").exists() or "ruff" in read(root / "pyproject.toml"),
        "has_ci": (root / ".github" / "workflows").is_dir() or (root / ".gitlab-ci.yml").exists(),
        "issues": issues}


def main():
    args = sys.argv[1:]
    root = Path(next((a for a in args if not a.startswith("--") and not a.endswith(".json") and not a.isdigit()), ".")).resolve()
    include_user = "--user" in args
    json_out = args[args.index("--json") + 1] if "--json" in args else None
    max_files = int(args[args.index("--max-files") + 1]) if "--max-files" in args else 4000

    scopes = [("project", root / ".claude")]
    if include_user:
        scopes.append(("user", Path.home() / ".claude"))
    agents, skills = [], []
    for scope, base in scopes:
        agents += scan_agents(base, root, scope)
        skills += scan_skills(base, root, scope)
    settings = scan_settings(root / ".claude", root, "project")
    if include_user:
        user_settings = scan_settings(Path.home() / ".claude", root, "user")
        settings["hooks"] += [dict(h, file="~/.claude/" + h["file"]) for h in user_settings["hooks"]]
        settings["plugins"] += user_settings["plugins"]
        settings["risky_permissions"] += ["~/.claude/" + r for r in user_settings["risky_permissions"]]
        settings["issues"] += ["~/.claude/" + i for i in user_settings["issues"]]
    instructions, rules, cursor_rules = scan_instructions(root)
    commands = [rel(f, root) for f in (root / ".claude" / "commands").glob("**/*.md")] if (root / ".claude" / "commands").is_dir() else []
    mcp = []
    for f in (root / ".mcp.json",):
        if f.is_file():
            try:
                mcp = sorted((json.loads(read(f)).get("mcpServers") or {}).keys())
            except json.JSONDecodeError:
                mcp = ["(invalid .mcp.json)"]
    stack, manifests = detect_stack(root)
    names = {}
    for item in agents + skills:
        names.setdefault((item["name"] or item["path"]), []).append(item["path"])
    duplicates = {k: v for k, v in names.items() if len(v) > 1}

    result = {
        "project": str(root), "stack": stack, "manifests": manifests,
        "instructions": instructions, "rules": rules, "cursor_rules": cursor_rules, "commands": commands,
        "agents": agents, "skills": skills, "settings": settings, "mcp_servers": mcp,
        "loops": scan_loops(root, settings), "memory": scan_memory(root), "code": scan_code(root, max_files),
        "hygiene": scan_hygiene(root), "duplicate_names": duplicates,
    }
    if json_out:
        Path(json_out).parent.mkdir(parents=True, exist_ok=True)
        Path(json_out).write_text(json.dumps(result, indent=2))

    p = print
    p(f"# Overseer scan: {root.name}\n")
    p(f"**Stack:** {', '.join(stack) or 'unknown'}  ")
    p(f"**Manifests:** {', '.join(manifests) or 'none'}\n")
    p("## Instruction surface")
    for f in instructions:
        flag = " (over 200 lines)" if f["lines"] > 200 else ""
        p(f"- `{f['path']}`: {f['lines']} lines{flag}" + (f", imports {', '.join(f['imports'])}" if f["imports"] else ""))
    if not instructions:
        p("- none: no CLAUDE.md or AGENTS.md")
    p(f"- `.claude/rules/`: {len(rules)} files; `.cursor/rules`: {len(cursor_rules)} (not read by Claude Code)" if cursor_rules else f"- `.claude/rules/`: {len(rules)} files")
    p(f"\n## Agents ({len(agents)})")
    for a in agents:
        missing = [k for k, v in a["sections"].items() if not v]
        p(f"- `{a['name'] or a['path']}` [{a['scope']}] model={a['model']} tools={a['tools'][:40]} lines={a['lines']}"
          + (f"; missing: {', '.join(missing)}" if missing else "")
          + (f"; issues: {'; '.join(a['issues'])}" if a["issues"] else ""))
    p(f"\n## Skills ({len(skills)})")
    for s in skills:
        p(f"- `{s['name'] or s['path']}` [{s['scope']}] lines={s['lines']}" + (" manual-only" if s["manual_only"] else "")
          + (f"; issues: {'; '.join(s['issues'])}" if s["issues"] else ""))
    p(f"\n## Commands ({len(commands)}), MCP servers ({len(mcp)}): {', '.join(mcp) or 'none'}")
    p("\n## Settings and hooks")
    for h in settings["hooks"]:
        p(f"- {h['file']}: {h['event']} [{h['matcher'] or '*'}] {h['command'][:100]}")
    for pl in settings["plugins"]:
        p(f"- plugin {pl['plugin']}: {'on' if pl['enabled'] else 'off'} ({pl['file']})")
    for r in settings["risky_permissions"] + settings["issues"]:
        p(f"- RISK: {r}")
    p("\n## Loops")
    for l in result["loops"]:
        p(f"- {l['kind']} at `{l['where']}`: {l['detail']}")
    if not result["loops"]:
        p("- none found")
    mem = result["memory"]
    have = [k for k, v in mem["blueprint_pack"].items() if v]
    p(f"\n## Project memory\n- blueprint pack: {len(have)}/{len(mem['blueprint_pack'])} present ({', '.join(have) or 'none'})")
    p(f"- other memory files: {', '.join(mem['other_memory_files']) or 'none'}; task log entries: {mem['task_log_entries']}")
    c = result["code"]
    p(f"\n## Code signals ({c['source_files']} source files{', truncated' if c['truncated'] else ''}, {c['test_files']} test files)")
    p("- " + ", ".join(f"{k}={v}" for k, v in c["signals"].items()))
    for b in c["files_over_1000_lines"][:10]:
        p(f"- over 1000 lines: `{b['path']}` ({b['lines']})")
    h = result["hygiene"]
    p(f"\n## Hygiene\n- git={h['git']} tests_config={h['has_tests_config']} lint={h['has_lint_config']} ci={h['has_ci']}")
    for i in h["issues"]:
        p(f"- RISK: {i}")
    if duplicates:
        p("\n## Duplicate names")
        for k, v in duplicates.items():
            p(f"- `{k}`: {', '.join(v)}")


if __name__ == "__main__":
    main()
