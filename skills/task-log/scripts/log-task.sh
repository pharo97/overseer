#!/usr/bin/env bash
# Append one entry to team/TASK_LOG.md.
# Usage: log-task.sh <agent> <card> <done|partial|blocked> <directive> <changed> <verified> <decisions> <next>
set -euo pipefail

if [ "$#" -ne 8 ]; then
	printf 'usage: log-task.sh <agent> <card> <done|partial|blocked> <directive> <changed> <verified> <decisions> <next>\n' >&2
	exit 1
fi

case "$3" in done|partial|blocked) ;; *) printf 'status must be done, partial or blocked\n' >&2; exit 1 ;; esac

log="${TASK_LOG:-team/TASK_LOG.md}"
mkdir -p "$(dirname "$log")"

if [ ! -f "$log" ]; then
	cat > "$log" <<'HEADER'
# Task log

**The record of what's actually done.** Read the end of this file to answer "where are we". One run, one entry, appended before finishing, never edited afterwards. `done` needs its verification command and result.

---
HEADER
fi

one_line() { printf '%s' "$1" | tr '\n\r' '  '; }

{
	printf '\n## %s · %s · %s · %s\n' "$(date '+%Y-%m-%d %H:%M %Z')" "$(one_line "$1")" "$(one_line "$2")" "$3"
	printf -- '- Directive: %s\n' "$(one_line "$4")"
	printf -- '- Changed: %s\n' "$(one_line "$5")"
	printf -- '- Verified: %s\n' "$(one_line "$6")"
	printf -- '- Decisions: %s\n' "$(one_line "$7")"
	printf -- '- Blocking / next: %s\n' "$(one_line "$8")"
} >> "$log"

printf 'logged to %s\n' "$log"
