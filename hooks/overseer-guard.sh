#!/usr/bin/env bash
# Overseer guard (PreToolUse). While Overseer Mode is active, risky actions always reach the owner:
# it can only escalate a tool call to "ask", never allow or deny it. Silent otherwise.
#   OVERSEER_GUARD=off  disable    OVERSEER_GUARD=on  enforce even outside Overseer Mode
set -u
[ "${OVERSEER_GUARD:-}" = "off" ] && { cat >/dev/null 2>&1; exit 0; }
ROOT="${CLAUDE_PROJECT_DIR:-$PWD}"
if [ "${OVERSEER_GUARD:-}" != "on" ]; then
  STATE="$ROOT/team/OVERSEER.md"
  [ -f "$STATE" ] || { cat >/dev/null 2>&1; exit 0; }
  mode=$(awk 'NR==1{if($0!="---")exit;next} $0=="---"{exit} /^mode:/{sub(/^mode:[ \t]*/,"");sub(/[ \t]+#.*$/,"");print;exit}' "$STATE")
  [ "$mode" = "active" ] || { cat >/dev/null 2>&1; exit 0; }
fi
command -v python3 >/dev/null 2>&1 || { cat >/dev/null 2>&1; exit 0; }
exec python3 -I "$(dirname "$0")/overseer_guard.py"
