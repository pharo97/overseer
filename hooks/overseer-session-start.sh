#!/usr/bin/env bash
# Overseer Mode resume hook (SessionStart). Silent unless team/OVERSEER.md says mode: active.
# Plain stdout from a SessionStart hook is added to the session's context.
set -u
cat >/dev/null 2>&1 || true
ROOT="${CLAUDE_PROJECT_DIR:-$PWD}"
STATE="$ROOT/team/OVERSEER.md"
[ -f "$STATE" ] || exit 0

field() {
  awk -v k="$1" '
    NR == 1 { if ($0 != "---") exit; next }
    $0 == "---" { exit }
    index($0, k ":") == 1 { sub("^" k ":[ \t]*", ""); sub(/[ \t]+#.*$/, ""); print; exit }
  ' "$STATE"
}

[ "$(field mode)" = "active" ] || exit 0

section() {
  awk -v h="## $1" '$0 == h { on = 1; next } /^## / { on = 0 } on && NF' "$STATE" | head -n 6
}

RUNNOTE=""
if [ -d "$ROOT/team/runs" ]; then
  open_runs=""
  blocked_runs=""
  for f in "$ROOT"/team/runs/*.json; do
    [ -f "$f" ] || continue
    name=$(basename "$f" .json)
    if grep -q '"status": "blocked"' "$f"; then
      blocked_runs="$blocked_runs$name "
    elif grep -Eq '"status": "(pending|running|awaiting_approval)"' "$f"; then
      open_runs="$open_runs$name "
    fi
  done
  [ -n "$open_runs" ] && RUNNOTE="Open workflow runs: $open_runs(resume with flow.py status, then next)."
  [ -n "$blocked_runs" ] && RUNNOTE="$RUNNOTE Blocked runs needing the owner: $blocked_runs"
fi

MAPNOTE=""
if [ -f "$ROOT/team/PROJECT-MAP.md" ]; then
  MAPNOTE="Project map: team/PROJECT-MAP.md (refresh with project_map.py --if-stale before relying on it)."
fi

cat <<MSG
Overseer Mode is active in this project (stage: $(field stage), phase: $(field phase), card: $(field card), autonomy: $(field autonomy)).
Now: $(section "Now" | tr '\n' ' ')
Waiting on the owner: $(section "Waiting on the owner" | tr '\n' ' ')
$MAPNOTE $RUNNOTE
If the user's first message is about something else, help with that first. Otherwise, or when they say continue, use the overseer skill to resume Overseer Mode: read team/OVERSEER.md and the end of team/TASK_LOG.md, then carry on from the current stage. /overseer pause turns this off.
MSG
