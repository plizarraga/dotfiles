#!/bin/bash
# Claude Code statusline:
#   git branch(*) | model | effort | context | cost | 5h, 7d and Fable weekly rate limits, each with a pace bar (marker = expected usage for the time elapsed)
# Every percentage is "used", so a fuller bar always means a higher number.
# The last JSON Claude Code sent is kept in ~/.claude/cache/statusline-input.json: read it to see the real fields.
# Tests: statusline-test.sh, next to this file. Linked from ~/.claude/statusline-command.sh.

input=$(cat)
echo "$input" > "${STATUSLINE_DUMP:-$HOME/.claude/cache/statusline-input.json}"

# One jq call for every field; \x1f keeps empty fields (a tab IFS would collapse them)
IFS=$'\x1f' read -r model effort cwd ctx_pct ctx_tokens cost h5_used h5_resets d7_used d7_resets < <(
  echo "$input" | jq -r '[
    .model.display_name // "",
    .effort.level // "",
    .workspace.current_dir // "",
    .context_window.used_percentage // "",
    .context_window.total_input_tokens // "",
    .cost.total_cost_usd // "",
    .rate_limits.five_hour.used_percentage // "",
    .rate_limits.five_hour.resets_at // "",
    .rate_limits.seven_day.used_percentage // "",
    .rate_limits.seven_day.resets_at // ""
  ] | map(tostring) | join("\u001f")'
)

RESET=$'\033[0m'
CYAN=$'\033[2;36m'
MAGENTA=$'\033[2;35m'
YELLOW=$'\033[33m'
GREEN=$'\033[32m'
RED=$'\033[31m'
WHITE=$'\033[1;37m'
DIM=$'\033[2m'

# Git branch, with * when there are uncommitted changes: one git call (skip optional locks so we never block/wait on git)
branch=""
dirty=""
if [ -n "$cwd" ] && git_status=$(git -C "$cwd" --no-optional-locks status --porcelain=v2 --branch 2>/dev/null); then
  branch=$(echo "$git_status" | sed -n 's/^# branch.head //p')
  [ "$branch" = "(detached)" ] && branch="detached"
  echo "$git_status" | grep -qv '^#' && dirty="*"
fi

# Context: green up to 40%, yellow up to 70%, red above
context_info=""
if [ -n "$ctx_pct" ]; then
  ctx_int=$(printf "%.0f" "$ctx_pct")
  if [ "$ctx_int" -le 40 ]; then ctx_color=$GREEN; elif [ "$ctx_int" -le 70 ]; then ctx_color=$YELLOW; else ctx_color=$RED; fi
  context_info="${ctx_color}${ctx_int}% ctx${RESET}"
elif [ -n "$ctx_tokens" ]; then
  context_info="${DIM}${ctx_tokens} tok${RESET}"
fi

segments=()
[ -n "$branch" ] && segments+=("${CYAN}\xe2\x8e\x87 ${branch}${dirty}${RESET}")
segments+=("${MAGENTA}${model}${RESET}")
[ -n "$effort" ] && segments+=("${DIM}${effort}${RESET}")
[ -n "$context_info" ] && segments+=("$context_info")
[ -n "$cost" ] && segments+=("${GREEN}$(printf '$%.2f' "$cost")${RESET}")

# Human-readable time until reset: 4d 4h, 2h 15m, 20m
fmt_remaining() {
  local s=$1
  [ "$s" -lt 0 ] && s=0
  local d=$((s / 86400)) h=$((s % 86400 / 3600)) m=$((s % 3600 / 60))
  if [ "$d" -gt 0 ]; then
    echo "${d}d ${h}h"
  elif [ "$h" -gt 0 ]; then
    echo "${h}h ${m}m"
  else
    echo "${m}m"
  fi
}

now=$(date +%s)

# limit_segment <label> <used_percentage> <resets_at epoch> <window seconds>
limit_segment() {
  local label=$1 used=$2 resets_at=$3 window=$4
  local width=10 remaining elapsed pace filled marker color bar="" i over=""
  used=$(printf "%.0f" "$used")
  remaining=$((resets_at - now))
  elapsed=$((window - remaining))
  [ "$elapsed" -lt 0 ] && elapsed=0
  [ "$elapsed" -gt "$window" ] && elapsed=$window
  pace=$((elapsed * 100 / window))

  filled=$(((used * width + 50) / 100))
  marker=$((pace * width / 100))
  [ "$marker" -ge "$width" ] && marker=$((width - 1))

  # Bar color by usage: green below 50%, yellow from 50%, red from 75% (25% left)
  if [ "$used" -ge 75 ]; then color=$RED; elif [ "$used" -ge 50 ]; then color=$YELLOW; else color=$GREEN; fi

  for ((i = 0; i < width; i++)); do
    if [ "$i" -eq "$marker" ]; then
      bar+="${WHITE}┃${RESET}"
    elif [ "$i" -lt "$filled" ]; then
      bar+="${color}━${RESET}"
    else
      bar+="${DIM}─${RESET}"
    fi
  done

  [ "$used" -gt "$pace" ] && over=" ${RED}+$((used - pace))%${RESET}${DIM}"

  printf "%s %b %s%d%%%b %s%s" "$label" "$bar" "$DIM" "$used" "$over" "$(fmt_remaining "$remaining")" "$RESET"
}

[ -n "$h5_used" ] && [ -n "$h5_resets" ] && segments+=("$(limit_segment 5h "$h5_used" "$h5_resets" 18000)")
[ -n "$d7_used" ] && [ -n "$d7_resets" ] && segments+=("$(limit_segment 7d "$d7_used" "$d7_resets" 604800)")

# Fable weekly limit: not in Claude Code's JSON, so it comes from the account usage endpoint
# (the limits[] row of kind weekly_scoped for Fable). Cached as "<used %> <resets_at epoch>" and
# refreshed in the background every 5 minutes, so the status line never waits on the network.
fable_cache="${STATUSLINE_FABLE_CACHE:-$HOME/.claude/cache/statusline-fable.txt}"
refresh_fable() {
  local tok
  tok=$(security find-generic-password -s "Claude Code-credentials" -w 2>/dev/null | jq -r '.claudeAiOauth.accessToken // empty') || return
  [ -n "$tok" ] || return
  curl -sf --max-time 5 https://api.anthropic.com/api/oauth/usage \
    -H "Authorization: Bearer $tok" -H "anthropic-beta: oauth-2025-04-20" |
    jq -r '.limits[]? | select(.kind == "weekly_scoped" and .scope.model.display_name == "Fable")
      | "\(.percent) \(.resets_at | sub("\\.[0-9]+"; "") | sub("\\+00:00$"; "Z") | fromdateiso8601)"' \
      >"$fable_cache.tmp" && [ -s "$fable_cache.tmp" ] && mv "$fable_cache.tmp" "$fable_cache"
}
if [ -z "$STATUSLINE_FABLE_CACHE" ]; then
  fable_age=$((now - $(stat -f %m "$fable_cache" 2>/dev/null || echo 0)))
  [ "$fable_age" -gt 300 ] && { touch "$fable_cache"; refresh_fable >/dev/null 2>&1 & }
fi
if [ -r "$fable_cache" ] && read -r fable_used fable_resets <"$fable_cache" && [ -n "$fable_resets" ] && [ "$fable_resets" -gt "$now" ]; then
  segments+=("$(limit_segment Fable "$fable_used" "$fable_resets" 604800)")
fi

output="${segments[0]}"
for ((i = 1; i < ${#segments[@]}; i++)); do
  output+=" ${DIM}|${RESET} ${segments[$i]}"
done

printf "%b\n" "$output"
