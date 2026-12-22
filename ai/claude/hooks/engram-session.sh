#!/usr/bin/env bash
# Replaces the Engram plugin's hooks; the MCP server stays as is. It fails open: Engram never blocks a session.
#   engram-session.sh start   registers the session and injects the project's recent notes (SessionStart)
#   engram-session.sh end     closes the session (SessionEnd)
# Registration matters: with several open sessions in a project, mem_save only works when the
# PreToolUse hook (`engram hook claude-pre-tool-use`) passes a registered session_id.
export LC_ALL=en_US.UTF-8
MAX_CHARS=8000
URL="http://127.0.0.1:${ENGRAM_PORT:-7437}"

command -v engram >/dev/null 2>&1 || exit 0
input=$(cat)
field() { printf '%s' "$input" | jq -r ".$1 // empty" 2>/dev/null; }
api() { curl -sf --max-time 2 "$@" 2>/dev/null; }
id=$(field session_id)

if [ "${1:-}" = "end" ]; then
  [ -n "$id" ] && api -X POST -H 'Content-Type: application/json' -d '{}' "$URL/sessions/$id/end" >/dev/null
  exit 0
fi

cwd=$(field cwd)
{ [ -n "$cwd" ] && cd "$cwd" 2>/dev/null; } || exit 0

if ! api "$URL/health" >/dev/null; then
  nohup engram serve >/dev/null 2>>"$HOME/.engram/serve.err.log" </dev/null &
  sleep 0.5
fi
project=$(api -G --data-urlencode "cwd=$cwd" "$URL/project/current" | jq -r 'select(has("error_hint")|not) | .project // empty' 2>/dev/null)
if [ -n "$id" ] && [ -n "$project" ]; then
  jq -n --arg id "$id" --arg project "$project" --arg dir "$cwd" \
    '{id:$id, project:$project, directory:$dir, ownership_mode:"project_owned"}' |
    api -X POST -H 'Content-Type: application/json' -d @- "$URL/sessions" >/dev/null
fi

# User prompts and the session list are left out as noise.
[ -n "$project" ] || exit 0
notes=$(engram context "$project" 2>/dev/null | sed -n '/^### Recent Observations/,$p')
[ -n "$notes" ] || exit 0
echo "## Engram: recent notes for this project"
if [ "${#notes}" -gt "$MAX_CHARS" ]; then
  printf '%s\n... (truncated: use mem_search or mem_get_observation for the rest)\n' "${notes:0:$MAX_CHARS}"
else
  printf '%s\n' "$notes"
fi
if [ "$(field source)" = "compact" ]; then
  echo "The conversation was just compacted: save with mem_save any closed decision from the summary that is not in these notes."
fi
exit 0
