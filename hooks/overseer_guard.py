"""Decide whether a tool call must go to the owner. Reads the PreToolUse payload on stdin.

Only ever answers "ask" (with a plain-language reason) or nothing. Fails open on any error, so a bug
here can never block work, and logs each escalation to .overseer/guard.jsonl as an audit trail.
Ideas from ECC's config-protection and block-no-verify hooks (agents weaken checks instead of fixing
code) and from Overseer's own hard stops.
"""
import json
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

MAX_INPUT = 1_000_000

COMMAND_RULES = [
    (r"\bgit\s+push\b", "pushes to a remote"),
    (r"--no-verify\b|\bgit\s+commit\b.*\s-n\b", "skips git hooks (--no-verify)"),
    (r"\bgit\s+(reset\s+--hard|clean\s+-[a-zA-Z]*f|checkout\s+--\s+\.|restore\s+\.|branch\s+-D|stash\s+(drop|clear))", "throws away work in git"),
    (r"\brm\s+(-[a-zA-Z]*[rR][a-zA-Z]*|--recursive)\b", "deletes files recursively"),
    (r"(?i)\b(drop\s+(table|database|schema)|truncate\s+(table\s+)?\w)", "destroys database data"),
    (r"(?i)\bdelete\s+from\s+\w+\s*(;|$|\"|')", "deletes every row of a table"),
    (r"\b(vercel\s+(deploy|--prod)|vercel\s*$|netlify\s+deploy|fly\s+deploy|flyctl\s+deploy|firebase\s+deploy|wrangler\s+(deploy|publish)|railway\s+up|serverless\s+deploy|sls\s+deploy|cdk\s+deploy|amplify\s+publish|heroku\s+)", "deploys"),
    (r"\bsupabase\s+(db\s+(push|reset)|functions\s+deploy|secrets\s+set)", "changes a live Supabase project"),
    (r"\bterraform\s+(apply|destroy)|\bpulumi\s+(up|destroy)|\bkubectl\s+(apply|delete|scale|rollout)|\bhelm\s+(install|upgrade|uninstall)", "changes infrastructure"),
    (r"\b(npm|pnpm|yarn|bun)\s+publish\b|\bcargo\s+publish\b|\btwine\s+upload\b|\bgem\s+push\b|\bdocker\s+push\b", "publishes a package or image"),
    (r"\bgh\s+(pr\s+(merge|create)|release\s+create|repo\s+(delete|edit)|secret\s+set)", "acts on GitHub"),
    (r"\b(curl|wget)\b[^|]*\|\s*(sudo\s+)?(ba|z)?sh\b", "runs a script straight from the internet"),
    (r"\bsudo\b", "uses sudo"),
    (r"\bstripe\s+\w+.*--live\b|\bsk_live_", "touches live payments"),
    (r"\bdbt\s+(run|build|seed|snapshot|run-operation)\b[^\n]*(--target|-t)\s*[=\s]\s*['\"]?(prod|production|prd|live)\b", "writes to the production warehouse with dbt"),
    (r"\bdbt\s+(run|build|seed)\b[^\n]*--full-refresh\b", "rebuilds tables from scratch (dbt --full-refresh)"),
    (r"\bbq\s+(rm|cp\s+-f|load\s+--replace)\b|\bbq\s+query\b[^\n]*--replace\b", "deletes or overwrites BigQuery data"),
    (r"\b(gsutil|gcloud\s+storage)\s+(-m\s+)?rm\b|\baws\s+s3\s+(rm|rb)\b|\baz\s+storage\s+(blob|container)\s+delete", "deletes files in cloud storage"),
    (r"\bairflow\s+(dags\s+(trigger|backfill|delete)|db\s+(reset|clean)|tasks\s+clear)\b", "runs or resets live Airflow work"),
    (r"(?i)\b(update\s+\w[\w.]*\s+set\b(?![^;]*\bwhere\b)|merge\s+into\b|create\s+or\s+replace\s+table\b|insert\s+overwrite\b)", "changes table data in place"),
]
READERS = re.compile(r"(?:^|[\s;&|(])(?:cat|less|more|head|tail|bat|grep|source|\.)\s+([^|;&]*)")
TEMPLATE_SUFFIXES = (".example", ".sample", ".template")

CONFIG_FILES = re.compile(
    r"(^|/)(\.eslintrc(\.\w+)?|eslint\.config\.\w+|\.prettierrc(\.\w+)?|prettier\.config\.\w+|biome\.jsonc?|"
    r"\.stylelintrc(\.\w+)?|tsconfig(\.[\w-]+)?\.json|ruff\.toml|\.ruff\.toml|\.flake8|mypy\.ini|\.pylintrc|"
    r"\.golangci\.ya?ml|\.rubocop\.yml|\.swiftlint\.yml|\.editorconfig|\.pre-commit-config\.yaml|"
    r"(vitest|jest|playwright|cypress)\.config\.\w+|pytest\.ini|\.coveragerc|\.lintstagedrc(\.\w+)?|\.husky/[^/]+)$")
CI_FILES = re.compile(r"(^|/)\.github/workflows/[^/]+\.ya?ml$|(^|/)\.gitlab-ci\.yml$")
MEASURING_STICKS = re.compile(r"(^|/)team/(evals|workflows|runs|directives)/")
SECRET_FILES = re.compile(r"(^|/)\.env(\.[\w-]+)?$")


def decide(payload, root):
    tool = payload.get("tool_name", "")
    data = payload.get("tool_input") or {}
    if tool == "Bash":
        command = str(data.get("command", ""))
        reasons = [why for pattern, why in COMMAND_RULES if re.search(pattern, command, re.M)]
        for args in READERS.findall(command):
            for token in args.split():
                name = token.strip("'\"").rsplit("/", 1)[-1]
                if SECRET_FILES.search(name) and not name.endswith(TEMPLATE_SUFFIXES):
                    reasons.append("reads a secrets file into the conversation")
        return list(dict.fromkeys(reasons))
    if tool in ("Write", "Edit", "MultiEdit", "NotebookEdit"):
        raw = str(data.get("file_path") or data.get("notebook_path") or "")
        if not raw:
            return []
        path = Path(raw)
        full = path if path.is_absolute() else Path(root) / path
        try:
            rel = full.resolve().relative_to(Path(root).resolve()).as_posix()
        except ValueError:
            return ["writes outside the project folder"]
        exists = full.exists()
        if SECRET_FILES.search(rel) and not rel.endswith((".example", ".sample", ".template")):
            return ["writes a secrets file (the owner adds keys themselves)"]
        if exists and CONFIG_FILES.search(rel):
            return ["edits an existing lint, format, type or test config (fix the code, not the check)"]
        if exists and CI_FILES.search(rel):
            return ["edits an existing CI workflow"]
        if exists and MEASURING_STICKS.search(rel):
            return ["edits an existing directive, eval case, workflow or run record (the measuring stick)"]
    return []


def log(root, payload, reasons):
    try:
        out = Path(root) / ".overseer" / "guard.jsonl"
        out.parent.mkdir(parents=True, exist_ok=True)
        data = payload.get("tool_input") or {}
        target = data.get("command") or data.get("file_path") or data.get("notebook_path") or ""
        row = {"ts": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "tool": payload.get("tool_name"),
               "target": str(target)[:200], "reasons": reasons, "session": payload.get("session_id", "")[:40],
               "agent": payload.get("agent_type", "")}
        with out.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(row) + "\n")
    except OSError:
        pass


def main():
    try:
        raw = sys.stdin.read(MAX_INPUT + 1)
        if len(raw) > MAX_INPUT:
            return
        payload = json.loads(raw)
        root = os.environ.get("CLAUDE_PROJECT_DIR") or payload.get("cwd") or os.getcwd()
        reasons = decide(payload, root)
    except Exception:
        return
    if not reasons:
        return
    log(root, payload, reasons)
    reason = "Overseer guard: this " + " and ".join(dict.fromkeys(reasons)) + ". Overseer Mode always asks the owner first."
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "ask",
                                             "permissionDecisionReason": reason}}))


if __name__ == "__main__":
    main()
