#!/usr/bin/env bash
# Mide Claude Code.
#   claude-usage.sh start <carpeta>...   contexto de la primera llamada de `claude -p` (gasta una llamada por carpeta)
#   claude-usage.sh month                uso de los últimos 30 días, desde los transcripts
set -uo pipefail
case "${1:-}" in
  month) exec python3 "$(cd "$(dirname "$0")" && pwd)/claude_usage.py" ;;
  start) shift ;;
  *) sed -n '2,4p' "$0"; exit 1 ;;
esac
one() { cd "$1" && claude -p 'Responde solo: ok' --output-format stream-json --verbose --no-session-persistence </dev/null 2>/dev/null \
 | jq -rs --arg d "${1##*/}" '(map(select(.type=="system" and .subtype=="init"))[0]) as $i | (map(select(.type=="assistant"))[0].message.usage) as $u
 | "\($d)\t\($u.input_tokens+$u.cache_read_input_tokens+$u.cache_creation_input_tokens) tokens\ttools=\($i.tools|length)\tskills=\($i.skills|length)\tagentes=\($i.agents|join(","))\tmcp=\([$i.mcp_servers[]|"\(.name):\(.status)"]|join(","))\tplugins=\([$i.plugins[]?.name]|join(","))"'; }
for d in "$@"; do one "$d" & done; wait
