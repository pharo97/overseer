#!/usr/bin/env bash
# Overseer manual installer. The plugin install is the recommended path:
#   /plugin marketplace add pharo97/overseer
#   /plugin install overseer@overseer
# Use this script only without the plugin system, or to drop the starter kit into a project.
#
#   ./install.sh --user              copy skills and agents into ~/.claude (no Stop hook)
#   ./install.sh --project <dir>     add the starter kit (CLAUDE.md, AGENTS.md, rules, gitignore lines)
#   ./install.sh --codex             install the skills for OpenAI Codex, for you (~/.agents/skills)
#   ./install.sh --codex-project <dir>  install the skills for Codex in one repo (<dir>/.agents/skills)
#   add --force to overwrite existing files, --dry-run to only print what would happen
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
MODE="" TARGET="" FORCE=0 DRY=0
while [ $# -gt 0 ]; do
  case "$1" in
    --user) MODE=user ;;
    --project) MODE=project; TARGET="${2:-}"; shift ;;
    --codex) MODE=codex ;;
    --codex-project) MODE=codex; TARGET="${2:-}"; shift ;;
    --force) FORCE=1 ;;
    --dry-run) DRY=1 ;;
    -h|--help) sed -n '2,12p' "$0"; exit 0 ;;
    *) echo "unknown option: $1" >&2; exit 2 ;;
  esac
  shift
done
[ -n "$MODE" ] || { sed -n '2,12p' "$0"; exit 2; }

copied=0 skipped=0
place() { # src dest
  if [ -e "$2" ] && [ "$FORCE" -eq 0 ]; then
    echo "skip   $2 (exists; --force to overwrite)"; skipped=$((skipped + 1)); return
  fi
  echo "copy   $2"
  if [ "$DRY" -eq 0 ]; then mkdir -p "$(dirname "$2")"; cp -R "$1" "$2"; fi
  copied=$((copied + 1))
}

install_codex() { # skills dir
  for d in "$HERE"/skills/*/; do
    name="$(basename "$d")"
    [ "$name" = seer-loop ] && continue   # needs Claude Code's Stop hook
    place "${d%/}" "$1/$name"
  done
  # Codex has no agent files: the Overseer plays these roles itself, one at a time.
  for f in "$HERE"/agents/*.md; do
    place "$f" "$1/overseer/roles/$(basename "$f")"
  done
}

if [ "$MODE" = codex ]; then
  if [ -n "$TARGET" ]; then
    [ -d "$TARGET" ] || { echo "--codex-project needs an existing directory" >&2; exit 2; }
    install_codex "$(cd "$TARGET" && pwd)/.agents/skills"
  else
    install_codex "$HOME/.agents/skills"
  fi
  echo
  echo "In Codex, run \$overseer to start Overseer Mode (or /skills to browse)."
  echo "Codex reads AGENTS.md natively; add the starter kit with: ./install.sh --project <dir>"
elif [ "$MODE" = user ]; then
  DEST="$HOME/.claude"
  for d in "$HERE"/skills/*/; do
    name="$(basename "$d")"
    place "${d%/}" "$DEST/skills/$name"
  done
  for f in "$HERE"/agents/*.md; do
    place "$f" "$DEST/agents/$(basename "$f")"
  done
  echo
  echo "Note: hooks (Overseer Mode resume, the guard, the seer-loop) are only wired up by the plugin install."
  echo "Skills that run scripts look for them beside their SKILL.md, so they work from ~/.claude/skills too."
else
  [ -n "$TARGET" ] && [ -d "$TARGET" ] || { echo "--project needs an existing directory" >&2; exit 2; }
  TARGET="$(cd "$TARGET" && pwd)"
  place "$HERE/starter/CLAUDE.md" "$TARGET/CLAUDE.md"
  place "$HERE/starter/AGENTS.md" "$TARGET/AGENTS.md"
  for f in "$HERE"/starter/.claude/rules/*.md; do
    place "$f" "$TARGET/.claude/rules/$(basename "$f")"
  done
  GI="$TARGET/.gitignore"
  while IFS= read -r line; do
    case "$line" in ''|'#'*) continue ;; esac
    if [ -f "$GI" ] && grep -qxF "$line" "$GI"; then continue; fi
    echo "ignore $line"
    [ "$DRY" -eq 1 ] || printf '%s\n' "$line" >> "$GI"
  done < "$HERE/starter/gitignore-additions.txt"
  echo
  echo "Next: open the project in Claude Code and run /overseer to get blessed."
fi
echo "done: $copied copied, $skipped skipped$([ "$DRY" -eq 1 ] && echo ' (dry run)')"
