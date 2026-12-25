#!/usr/bin/env bash
# Deletes the folders that test runs and dev tools leave in the macOS user temp folder. macOS empties that
# folder while it boots, before the login finishes, so tens of thousands of leftover files delay the login.
#   clean-dev-temp.sh            preview: lists what it would delete
#   clean-dev-temp.sh --apply    deletes it
# A folder goes only if its name is in `known`, nothing inside changed in the last hour and no process has it open.
# It also drops the entries older than 3 days from ~/.cache/node-compile-cache (NODE_COMPILE_CACHE), which Node
# never prunes. CLEAN_TEMP_DIR and CLEAN_NODE_CACHE change both folders; the tests use them.
set -uo pipefail

mode="${1:---dry-run}"
if [[ "$mode" != "--dry-run" && "$mode" != "--apply" ]]; then
  echo "Usage: $0 [--dry-run|--apply]" >&2
  exit 1
fi

idle_minutes=60
cache_days=3

# The suffixes are exact: 6 characters from mkdtemp, 32 hex from miniflare, a UUID or the user id.
tests='ci-[a-z]+(-[a-z]+)*|pre-push(-[a-z]+)?|new-worktree|merged-worktrees|issue|exclusive|drizzle-sync|booking-evals|agent-harness|release-flow|wa-e2e'
browsers='playwright-artifacts|playwright_[a-z]+dev_profile'
known="^((${tests}|${browsers})-[A-Za-z0-9]{6}|miniflare-[0-9a-f]{32}|e2e-[0-9a-f]{8}(-[0-9a-f]{4}){3}-[0-9a-f]{12}|(tsx|playwright-transform-cache)-${UID}|node-compile-cache)\$"

temp="${CLEAN_TEMP_DIR:-$(getconf DARWIN_USER_TEMP_DIR)}"
# Resolved, because lsof prints /private/var and not /var
temp="$(cd "${temp:-/nonexistent}" 2>/dev/null && pwd -P)" || { echo "ERROR: no temp folder" >&2; exit 1; }

# Without the list of open files nothing is safe to delete. lsof exits 1 on harmless warnings, so only its output counts.
open_files="$(lsof -nP -u "$UID" -Fn 2>/dev/null | sed -n 's/^n//p')"
[[ -n "$open_files" ]] || { echo "ERROR: lsof listed no open files; nothing deleted" >&2; exit 1; }
open_files="$(grep -F -- "$temp/" <<<"$open_files")"

folders=0
files=0
for dir in "$temp"/*; do
  [[ -d "$dir" && ! -L "$dir" && -O "$dir" && "${dir##*/}" =~ $known ]] || continue
  [[ -z "$(find "$dir" -mmin "-$idle_minutes" -print 2>/dev/null | head -n 1)" ]] || continue
  [[ "$open_files" != *"$dir"* ]] || continue

  count=$(find "$dir" -type f 2>/dev/null | wc -l)
  if [[ "$mode" == "--apply" ]]; then
    rm -rf -- "$dir" || continue
  else
    echo "DELETE: ${dir##*/} ($((count)) files)"
  fi
  folders=$((folders + 1))
  files=$((files + count))
done

cache="${CLEAN_NODE_CACHE:-$HOME/.cache/node-compile-cache}"
stale=0
if [[ -d "$cache" ]]; then
  stale=$(find "$cache" -type f -mtime "+$cache_days" | wc -l)
  [[ "$mode" == "--apply" ]] && find "$cache" -type f -mtime "+$cache_days" -delete
fi

verb="to delete"
[[ "$mode" == "--apply" ]] && verb="deleted"
echo "$(date '+%Y-%m-%d %H:%M') $verb: $folders temp folders ($files files), $((stale)) old Node cache files"
