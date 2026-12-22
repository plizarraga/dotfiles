#!/usr/bin/env bash
# Runs audit-skills.sh with a fake HOME and checks its Local Edits section. The expected hashes come from
# git itself. Usage: bash scripts/audit-skills-test.sh

# Own Git environment: a hook exports GIT_DIR and GIT_INDEX_FILE, which would send these trees to the real repo
unset $(git rev-parse --local-env-vars)
export GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1

script="$(cd "$(dirname "$0")" && pwd)/audit-skills.sh"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
export HOME="$tmp/home"
skills="$HOME/.agents/skills"
lock="$HOME/.agents/.skill-lock.json"
mkdir -p "$skills"
git init -q "$tmp/git"
fails=0
entries=""

# lock_skill <name> <hash> [skillPath]: records the skill as installed on 2026-01-02
lock_skill() {
  entries="$entries${entries:+,}\"$1\": {\"sourceType\": \"github\", \"skillPath\": \"${3:-skills/$1/SKILL.md}\",
    \"skillFolderHash\": \"$2\", \"updatedAt\": \"2026-01-02T00:00:00.000Z\"}"
  echo "{\"version\": 3, \"skills\": {$entries}}" >"$lock"
}

# age <name>: dates everything in the skill before its install
age() { find "$skills/$1" -exec touch -h -t 202601010000 {} +; }

# install <name>: creates a skill as `npx skills` leaves it. a-b, a.md and a/ sort differently in git and in ls.
install() {
  local dir="$skills/$1"
  mkdir -p "$dir/a" "$dir/scripts"
  printf 'name: %s\n' "$1" >"$dir/SKILL.md"
  printf 'crlf\r\n' >"$dir/a.md"
  echo dash >"$dir/a-b"
  echo nested >"$dir/a/ñ.md"
  echo 'echo hi' >"$dir/scripts/run.sh"
  chmod 755 "$dir/scripts/run.sh"
  rm -f "$tmp/git/.git/index"
  git -C "$tmp/git" --work-tree="$dir" add -A
  lock_skill "$1" "$(git -C "$tmp/git" write-tree)"
  age "$1"
}

audit() { bash "$script" >"$tmp/out" 2>"$tmp/err"; echo "exit $?" >>"$tmp/err"; }

# check <name> <expected section body>
check() {
  local got
  got=$(sed '1,/=== Local Edits Audit ===/d' "$tmp/out")
  if [ "$got" = "$2" ] && [ "$(cat "$tmp/err")" = "exit 0" ]; then
    echo "ok    $1"
  else
    echo "FAIL  $1"
    diff <(echo "$2") <(echo "$got") | sed 's/^/      /'
    sed 's/^/      stderr: /' "$tmp/err"
    fails=$((fails + 1))
  fi
}

snapshot() { (cd "$HOME" && find . -exec ls -ld {} + && find . -type f -exec cksum {} +); }

audit
check "missing lock" "Skipped: ~/.agents/.skill-lock.json not found."

for bad in '{' '[]' '{"skills": []}'; do
  echo "$bad" >"$lock"
  audit
  check "malformed lock: $bad" "Skipped: cannot read ~/.agents/.skill-lock.json."
done

install clean
install junk
mkdir -p "$skills/junk/.git" "$skills/junk/a/__pycache__" "$skills/junk/empty"
touch "$skills/junk/.DS_Store" "$skills/junk/a/.DS_Store" "$skills/junk/.git/HEAD" "$skills/junk/a/__pycache__/x.pyc"
audit
check "unmodified, executable script and junk files" "No local edits in the 2 skills that match the lock."

install added && echo new >"$skills/added/a/new.md"
install deleted && rm "$skills/deleted/a.md"
install edited && echo more >>"$skills/edited/SKILL.md"
install linked && ln -s SKILL.md "$skills/linked/link.md"
snapshot >"$tmp/before"
audit
check "edited skills" "EDITED     added
EDITED     deleted
EDITED     edited
EDITED     linked"
snapshot | diff "$tmp/before" - >"$tmp/out" && echo "ok    read-only" || { echo "FAIL  read-only"; cat "$tmp/out"; fails=$((fails + 1)); }

rm -rf "$skills" && mkdir -p "$skills" "$tmp/own" && entries=""
stale="differs from the lock, but no change since the install was found"
hash=0123456789abcdef0123456789abcdef01234567
install clean
lock_skill empty-hash ""
install junk-stale && echo older >"$skills/junk-stale/SKILL.md" && age junk-stale && touch "$skills/junk-stale/.DS_Store"
install lost-mode && chmod 644 "$skills/lost-mode/scripts/run.sh"
lock_skill missing "$hash"
install own && rm -rf "$skills/own" && ln -s "$tmp/own" "$skills/own"
install root && lock_skill root "$hash" SKILL.md && touch "$skills/root/SKILL.md"
install sha256 && lock_skill sha256 "$hash${hash:0:24}"
install stale && echo older >"$skills/stale/SKILL.md" && age stale
entries="$entries, \"weird\": 1" && lock_skill z-missing "$hash"
audit
check "undecidable entries" "UNKNOWN    empty-hash (the lock has no git tree hash)
UNKNOWN    junk-stale ($stale)
UNKNOWN    lost-mode ($stale)
UNKNOWN    missing (not installed in ~/.agents/skills)
UNKNOWN    own (a link, not an installed copy)
UNKNOWN    root (installed from a repo root, where the lock can hold a commit hash)
UNKNOWN    sha256 (the lock has no git tree hash)
UNKNOWN    stale ($stale)
UNKNOWN    weird (malformed lock entry)
UNKNOWN    z-missing (not installed in ~/.agents/skills)
No local edits in the 1 skills that match the lock."

[ "$fails" -eq 0 ] || { echo "$fails failed"; exit 1; }
