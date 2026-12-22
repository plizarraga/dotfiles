#!/bin/bash
# Runs statusline.sh against fixed cases and compares each output, without colors, to the expected line.
# Fails on any mismatch or on anything written to stderr. Usage: bash statusline-test.sh

# Own Git environment: a hook exports GIT_DIR and GIT_INDEX_FILE, which would send these commits to the
# real repo, and a clean machine has no identity to commit with
unset $(git rev-parse --local-env-vars)
export GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1
export GIT_AUTHOR_NAME=test GIT_AUTHOR_EMAIL=test@example.com GIT_COMMITTER_NAME=test GIT_COMMITTER_EMAIL=test@example.com

dir=$(cd "$(dirname "$0")" && pwd)
script="$dir/statusline.sh"
now=$(date +%s)
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
fails=0

# A clean repo and a dirty one, so the branch and its * do not depend on where this runs
git -C "$tmp" init -q -b main clean && git -C "$tmp/clean" commit -q --allow-empty -m init
git -C "$tmp" init -q -b feat/x dirty && touch "$tmp/dirty/new-file"

# Fable weekly limit from a fixed cache (the test never calls the usage endpoint)
echo "12 $((now + 400030))" >"$tmp/fable"

# check <name> <expected line> <json> [fable cache]
check() {
  local out err
  out=$(echo "$3" | STATUSLINE_DUMP=/dev/null STATUSLINE_FABLE_CACHE="${4:-$tmp/fable}" bash "$script" 2>"$tmp/err" | perl -pe 's/\e\[[0-9;]*m//g')
  err=$(cat "$tmp/err")
  if [ "$out" = "$2" ] && [ -z "$err" ]; then
    echo "ok    $1"
  else
    echo "FAIL  $1"
    echo "      expected: $2"
    echo "      got:      $out"
    [ -n "$err" ] && echo "      stderr:   $err"
    fails=$((fails + 1))
  fi
}

# json <cwd> <ctx %> <5h used %> <5h seconds to reset> <7d used %> <7d seconds to reset>
# Resets carry 30 extra seconds so a second ticking between test and script never changes the minutes shown.
json() {
  jq -n --arg cwd "$1" --argjson ctx "$2" --argjson h5 "$3" --argjson h5r "$((now + $4 + 30))" \
    --argjson d7 "$5" --argjson d7r "$((now + $6 + 30))" '{
      model: {display_name: "Opus 5.5"}, effort: {level: "medium"},
      workspace: {current_dir: $cwd}, context_window: {used_percentage: $ctx},
      cost: {total_cost_usd: 1.17},
      rate_limits: {five_hour: {used_percentage: $h5, resets_at: $h5r},
                    seven_day: {used_percentage: $d7, resets_at: $d7r}}}'
}

fable="Fable ━──┃────── 12% 4d 15h"

check "holgado" \
  "⎇ main | Opus 5.5 | medium | 9% ctx | \$1.17 | 5h ━━━━━────┃ 54% 18m | 7d ━━━━┃───── 38% 4d 4h | $fable" \
  "$(json "$tmp/clean" 9 54 1080 38 360000)"
check "sobre ritmo, ctx75" \
  "⎇ main | Opus 5.5 | medium | 75% ctx | \$1.17 | 5h ━━━┃━━━━── 80% +41% 3h 0m | 7d ━━┃━━━━─── 70% +42% 5d 0h | $fable" \
  "$(json "$tmp/clean" 75 80 10800 70 432000)"
check "repo con cambios" \
  "⎇ feat/x* | Opus 5.5 | medium | 50% ctx | \$1.17 | 5h ━───┃───── 10% 2h 30m | 7d ━┃──────── 5% 5d 18h | $fable" \
  "$(json "$tmp/dirty" 50 10 9000 5 500000)"
check "fuera de git" \
  "Opus 5.5 | medium | 9% ctx | \$1.17 | 5h ━━━━━────┃ 54% 18m | 7d ━━━━┃───── 38% 4d 4h | $fable" \
  "$(json "$tmp" 9 54 1080 38 360000)"
check "solo modelo, sin Fable" "Opus 5.5" '{"model":{"display_name":"Opus 5.5"}}' "$tmp/no-such-cache"

echo "$(( $(grep -c '^check ' "$0") - fails )) ok, $fails failed"
[ "$fails" -eq 0 ]
