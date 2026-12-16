#!/usr/bin/env python3
"""Validate the Overseer bundle: manifests, skill and agent frontmatter, links, scripts.
Usage: python3 -I scripts/validate_bundle.py [ROOT]. Exits 1 on any error."""
import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent)
COLORS = {"red", "blue", "green", "yellow", "purple", "orange", "pink", "cyan"}
MODELS = {"sonnet", "opus", "haiku", "inherit"}
errors, warnings = [], []


def fm(path):
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---\n"):
        return None, text
    end = text.find("\n---", 4)
    data = {}
    for line in text[4:end].splitlines():
        m = re.match(r"^([A-Za-z-]+):\s*(.*)$", line)
        if m:
            data[m.group(1)] = m.group(2).strip().strip('"')
    return data, text[end + 4:]


def links(path, body):
    body = re.sub(r"```.*?```", "", body, flags=re.S)
    for link in re.findall(r"\]\((?!https?:|#|mailto:)([^)\s]+)\)", body):
        target = link.split("#")[0]
        if target and not (path.parent / target).exists():
            errors.append(f"{path.relative_to(ROOT)}: broken link {link}")


for name in ("plugin.json", "marketplace.json"):
    p = ROOT / ".claude-plugin" / name
    try:
        json.loads(p.read_text())
    except Exception as exc:
        errors.append(f"{p.relative_to(ROOT)}: {exc}")
try:
    json.loads((ROOT / "hooks" / "hooks.json").read_text())
except Exception as exc:
    errors.append(f"hooks/hooks.json: {exc}")

skill_names = set()
for p in sorted((ROOT / "skills").glob("*/SKILL.md")):
    data, body = fm(p)
    rel = p.relative_to(ROOT)
    if data is None:
        errors.append(f"{rel}: no frontmatter"); continue
    if data.get("name") != p.parent.name:
        errors.append(f"{rel}: name '{data.get('name')}' != folder")
    # Agent Skills spec (agentskills.io), so the skill also loads in Codex and other hosts.
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", data.get("name", "")) or len(data.get("name", "")) > 64:
        errors.append(f"{rel}: name breaks the Agent Skills spec (lowercase, hyphens, max 64)")
    desc = data.get("description", "")
    if len(desc) > 1024:
        errors.append(f"{rel}: description over 1024 characters (Agent Skills spec)")
    if len(desc) < 80:
        errors.append(f"{rel}: description too short")
    if not re.search(r"\bUse (when|whenever|for|before|after|to|on|at)\b", desc):
        warnings.append(f"{rel}: description has no 'Use when'")
    if body.count("\n") > 500:
        warnings.append(f"{rel}: over 500 lines")
    skill_names.add(data.get("name"))
    links(p, body)
for p in sorted((ROOT / "skills").rglob("*.md")):
    if p.name != "SKILL.md" and "templates" not in p.parts:
        links(p, p.read_text(encoding="utf-8"))


def check_agent(p, template):
    data, body = fm(p)
    rel = p.relative_to(ROOT)
    if data is None:
        errors.append(f"{rel}: no frontmatter"); return None
    if data.get("name") != p.stem:
        errors.append(f"{rel}: name != filename")
    if data.get("color") not in COLORS:
        errors.append(f"{rel}: invalid color {data.get('color')}")
    if data.get("model") not in MODELS:
        errors.append(f"{rel}: invalid model {data.get('model')}")
    if len(data.get("description", "")) < 60:
        errors.append(f"{rel}: description too short")
    if not template and "{{" in body:
        errors.append(f"{rel}: unfilled placeholder")
    if template:
        for sec in ("## 1. Read first", "## 2. Project context", "## 3. Decision framework", "## 4. Response skeleton",
                    "## 5. Relevant skills", "## 6. Logging requirement", "## 7. What you must NOT do"):
            if sec not in body:
                errors.append(f"{rel}: missing section {sec}")
    return data.get("name")


agent_names = {check_agent(p, False) for p in sorted((ROOT / "agents").glob("*.md"))}
templates = {check_agent(p, True) for p in sorted((ROOT / "skills/overseer/templates/agents").glob("*.md"))}

# Skills named in agent and template "Relevant skills" sections must exist in the bundle or be known externals.
EXTERNAL = {"claude-api"}
for p in list((ROOT / "agents").glob("*.md")) + list((ROOT / "skills/overseer/templates/agents").glob("*.md")):
    text = p.read_text(encoding="utf-8")
    m = re.search(r"## 5\. Relevant skills\n\n?(.+?)\n\n## ", text, re.S)
    if not m:
        continue
    for name in re.findall(r"`([a-z][a-z0-9-]+)`", m.group(1)):
        if name not in skill_names and name not in EXTERNAL and name not in agent_names and not (ROOT / "skills/principles/references" / f"{name}.md").exists():
            errors.append(f"{p.relative_to(ROOT)}: unknown skill `{name}`")

for script in list(ROOT.glob("hooks/*.sh")) + list(ROOT.glob("skills/*/scripts/*.sh")) + [ROOT / "install.sh"]:
    if not os.access(script, os.X_OK):
        errors.append(f"{script.relative_to(ROOT)}: not executable")

# Repository hygiene, after ECC's CI validators: no personal paths, no hidden Unicode.
HIDDEN = re.compile("[\u200b-\u200f\u202a-\u202e\u2060-\u2064\ufeff]")
PERSONAL = re.compile(r"/(Users|home)/(?!runner\b|<|\$|\{)[A-Za-z0-9._-]+/|C:\\Users\\[A-Za-z0-9._-]+")
TEXT_SUFFIXES = {".md", ".json", ".sh", ".py", ".yml", ".yaml", ".txt", ".mermaid"}
for p in ROOT.rglob("*"):
    if not p.is_file() or p.suffix not in TEXT_SUFFIXES or ".git" in p.parts or "__pycache__" in p.parts:
        continue
    rel = p.relative_to(ROOT)
    text = p.read_text(encoding="utf-8", errors="ignore")
    if chr(0x2014) in text:
        warnings.append(f"{rel}: contains an em dash")
    if HIDDEN.search(text) and not rel.parts[0] == "tests":
        errors.append(f"{rel}: hidden Unicode characters")
    if PERSONAL.search(text) and not rel.parts[0] == "tests":
        errors.append(f"{rel}: personal path ({PERSONAL.search(text).group(0)})")

print(f"skills={len(skill_names)} agents={len(agent_names)} templates={len(templates)}")
for w in warnings:
    print("WARN ", w)
for e in errors:
    print("ERROR", e)
print("OK" if not errors else f"{len(errors)} errors")
sys.exit(1 if errors else 0)
