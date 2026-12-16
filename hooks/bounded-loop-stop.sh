#!/usr/bin/env bash
# Overseer bounded-loop Stop hook. Mechanism adapted from poteto/plugins ralph-loop (MIT).
# Fails open: any problem (no jq, no state, corrupt state, another session's loop) lets the session stop.
set -u
command -v jq >/dev/null 2>&1 || exit 0

INPUT="$(cat)"
CWD="$(printf '%s' "$INPUT" | jq -r '.cwd // empty' 2>/dev/null)"
ROOT="${CLAUDE_PROJECT_DIR:-${CWD:-$PWD}}"
DIR="$ROOT/.claude/overseer"
STATE="$DIR/loop.md"
[ -f "$STATE" ] || exit 0

SESSION="$(printf '%s' "$INPUT" | jq -r '.session_id // empty' 2>/dev/null)"
TRANSCRIPT="$(printf '%s' "$INPUT" | jq -r '.transcript_path // empty' 2>/dev/null)"

end_loop() {
  mv -f "$STATE" "$DIR/loop.ended.md" 2>/dev/null
  printf 'Overseer loop ended: %s\n' "$1" >&2
  exit 0
}

field() {
  awk -v k="$1" '
    NR == 1 { if ($0 != "---") exit; next }
    $0 == "---" { exit }
    index($0, k ":") == 1 { sub("^" k ":[ \t]*", ""); gsub(/^["\047]|["\047]$/, ""); print; exit }
  ' "$STATE"
}

ITER="$(field iteration)"
MAX="$(field max_iterations)"
PROMISE="$(field completion_promise)"
OWNER="$(field session_id)"

case "$ITER" in ''|*[!0-9]*) end_loop "corrupt state: iteration";; esac
case "$MAX" in ''|*[!0-9]*) end_loop "corrupt state: max_iterations";; esac
{ [ "$MAX" -ge 1 ] && [ "$MAX" -le 50 ]; } || end_loop "max_iterations must be between 1 and 50"
[ -n "$PROMISE" ] || PROMISE="DONE"

# The loop belongs to the first session that stops with it active. Other sessions stop normally.
if [ -n "$OWNER" ] && [ -n "$SESSION" ] && [ "$OWNER" != "$SESSION" ]; then
  exit 0
fi

LAST="$(printf '%s' "$INPUT" | jq -r '.last_assistant_message // empty' 2>/dev/null)"
if [ -z "$LAST" ] && [ -n "$TRANSCRIPT" ] && [ -f "$TRANSCRIPT" ]; then
  LAST="$(tail -n 500 "$TRANSCRIPT" | jq -rRs '
    split("\n") | map(fromjson? // empty)
    | map(select(.type == "assistant") | .message.content
          | if type == "array" then (map(select(.type == "text") | .text) | join("\n")) else (. // "") end
          | select(type == "string" and length > 0))
    | last // ""' 2>/dev/null)"
fi

if printf '%s' "$LAST" | grep -qF "<promise>$PROMISE</promise>"; then
  end_loop "promise met at iteration $ITER"
fi
if [ "$ITER" -ge "$MAX" ]; then
  end_loop "cap of $MAX iterations reached without the promise"
fi

NEXT=$((ITER + 1))
TMP="$STATE.tmp.$$"
awk -v n="$NEXT" -v s="$SESSION" '
  $0 == "---" && c < 2 { c++; print; next }
  c == 1 && /^iteration:/ { print "iteration: " n; next }
  c == 1 && /^session_id:/ { print "session_id: " s; next }
  { print }
' "$STATE" > "$TMP" && mv -f "$TMP" "$STATE" || end_loop "could not update state"

PROMPT="$(awk '$0 == "---" && c < 2 { c++; next } c >= 2' "$STATE")"
[ -n "$(printf '%s' "$PROMPT" | tr -d '[:space:]')" ] || end_loop "state has no task prompt"

HEADER="[Overseer loop iteration $NEXT/$MAX] Continue the task below. Run the completion check. Output <promise>$PROMISE</promise> only if it exited 0 in this iteration. Cancel: delete .claude/overseer/loop.md."
jq -n --arg reason "$HEADER

$PROMPT" '{decision: "block", reason: $reason}'
