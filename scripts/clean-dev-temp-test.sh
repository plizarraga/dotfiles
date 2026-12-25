#!/usr/bin/env bash
# Runs clean-dev-temp.sh on a fake temp folder, with a fake lsof. Usage: bash scripts/clean-dev-temp-test.sh

script="$(cd "$(dirname "$0")" && pwd)/clean-dev-temp.sh"
tmp=$(cd "$(mktemp -d)" && pwd -P)
trap 'rm -rf "$tmp"' EXIT
export CLEAN_TEMP_DIR="$tmp/T" CLEAN_NODE_CACHE="$tmp/cache" PATH="$tmp/bin:$PATH"
mkdir -p "$tmp/bin" "$CLEAN_TEMP_DIR" "$CLEAN_NODE_CACHE/v1"
printf '#!/bin/sh\ncat "%s"\n' "$tmp/open" >"$tmp/bin/lsof"
chmod 755 "$tmp/bin/lsof"
echo "n/dev/null" >"$tmp/open"
fails=0

# old <path>: dates it and everything inside in 2026-01-01
old() { find "$1" -exec touch -h -t 202601010000 {} +; }

# folder <name>: a temp folder with one nested file, idle since January
folder() {
  mkdir -p "$CLEAN_TEMP_DIR/$1/sub"
  echo x >"$CLEAN_TEMP_DIR/$1/sub/file"
  old "$CLEAN_TEMP_DIR/$1"
}

# check <gone|kept> <path> <what>
check() {
  local state=gone
  [ -e "$2" ] && state=kept
  if [ "$state" = "$1" ]; then echo "ok    $3"; else echo "FAIL  $3: $state"; fails=$((fails + 1)); fi
}

hex=0143422e073229bddd3ebe768c0ff91d
uuid=9c65e021-7310-47f7-a3f1-d58ac5cd766e
known="ci-scope-40OcLC ci-scope-out-3hW0di pre-push-1Pc1TV pre-push-repo-03utaL new-worktree-4Bo4EX issue-4UxO2s
miniflare-$hex e2e-$uuid playwright_chromiumdev_profile-aQnWkD tsx-$UID node-compile-cache"
unknown="com.apple.homed issue-tracker my-ci-scope-40OcLC miniflare-notes tmp.R9T3WF8w2m e2e-report"

for name in $known $unknown ci-wait-active ci-wait-opened; do folder "$name"; done
touch "$CLEAN_TEMP_DIR/ci-wait-active/sub/file" # its folders stay old
echo "n$CLEAN_TEMP_DIR/ci-wait-opened/sub/file" >>"$tmp/open"
folder outside && mv "$CLEAN_TEMP_DIR/outside" "$tmp/outside"
ln -s "$tmp/outside" "$CLEAN_TEMP_DIR/ci-wait-linked"
echo x >"$CLEAN_NODE_CACHE/v1/old" && old "$CLEAN_NODE_CACHE/v1/old"
echo x >"$CLEAN_NODE_CACHE/v1/new"

bash "$script" >/dev/null
check kept "$CLEAN_TEMP_DIR/ci-scope-40OcLC" "the preview deletes no folder"
check kept "$CLEAN_NODE_CACHE/v1/old" "the preview deletes no cache file"

mv "$tmp/open" "$tmp/open.saved" && : >"$tmp/open"
bash "$script" --apply >/dev/null 2>&1 && { echo "FAIL  exits 1 without lsof output"; fails=$((fails + 1)); }
check kept "$CLEAN_TEMP_DIR/ci-scope-40OcLC" "nothing goes when lsof lists nothing"
mv "$tmp/open.saved" "$tmp/open"

bash "$script" --apply >"$tmp/out"
for name in $known; do check gone "$CLEAN_TEMP_DIR/$name" "deletes $name"; done
for name in $unknown; do check kept "$CLEAN_TEMP_DIR/$name" "keeps $name"; done
check kept "$CLEAN_TEMP_DIR/ci-wait-active" "keeps a folder with a recent file"
check kept "$CLEAN_TEMP_DIR/ci-wait-opened" "keeps a folder that a process has open"
check kept "$tmp/outside/sub/file" "does not follow links"
check gone "$CLEAN_NODE_CACHE/v1/old" "drops an old Node cache file"
check kept "$CLEAN_NODE_CACHE/v1/new" "keeps a recent Node cache file"
if grep -q 'deleted: 11 temp folders (11 files), 1 old Node cache files$' "$tmp/out"; then
  echo "ok    reports what it deleted"
else
  echo "FAIL  reports what it deleted: $(cat "$tmp/out")"
  fails=$((fails + 1))
fi

[ "$fails" -eq 0 ] || { echo "$fails failed"; exit 1; }
