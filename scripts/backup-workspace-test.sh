#!/usr/bin/env bash
# Runs backup-workspace.sh with real restic on a temp folder, with a fake mount, df and osascript. Without restic
# (the CI) it runs only the cases that must stop before restic. Usage: bash scripts/backup-workspace-test.sh

script="$(cd "$(dirname "$0")" && pwd)/backup-workspace.sh"
tmp=$(cd "$(mktemp -d)" && pwd -P)
trap 'chmod -R u+rw "$tmp"; rm -rf "$tmp"' EXIT
# HOME too, so a default can never reach the real folder, state file or log
export HOME="$tmp/home" PATH="$tmp/bin:$PATH:/opt/homebrew/bin" RESTIC_CACHE_DIR="$tmp/cache"
export BACKUP_SOURCE="$tmp/workspace" BACKUP_DISK="$tmp/Test Disk" BACKUP_REPO="$tmp/Test Disk/repo"
export BACKUP_STATE="$tmp/state/last-ok" BACKUP_PASSWORD_COMMAND="echo throwaway"
mkdir -p "$tmp/bin" "$HOME" "$BACKUP_SOURCE" "$BACKUP_DISK" "$tmp/state"
printf '#!/bin/sh\ncat "%s"\n' "$tmp/mounts" >"$tmp/bin/mount"
printf '#!/bin/sh\necho "$@" >>"%s"\n' "$tmp/notes" >"$tmp/bin/osascript"
printf '#!/bin/sh\necho "$@" >>"%s"\nexit 1\n' "$tmp/restic-calls" >"$tmp/bin/restic"
printf '#!/bin/sh\necho header\necho "/dev/disk9s1 1 1 $(cat "%s") 1%%%% /disk"\n' "$tmp/free" >"$tmp/bin/df"
chmod 755 "$tmp/bin/"*
echo 19531250 >"$tmp/free" # exactly 20 GB, still enough
fails=0

plug() { echo "/dev/disk9s1 on $BACKUP_DISK (apfs, local)" >"$tmp/mounts"; }
unplug() { echo "/dev/disk1s1 on / (apfs, local)" >"$tmp/mounts"; }

# backup [mode]: runs the script; leaves its exit code in $code, its output in $tmp/out, its notifications in $tmp/notes
backup() {
  : >"$tmp/notes"
  bash "$script" "$@" >"$tmp/out" 2>&1
  code=$?
}

# check <what> <command...>: passes when the command does
check() {
  local what=$1
  shift
  if "$@"; then
    echo "ok    $what"
  else
    echo "FAIL  $what (exit $code)"
    sed 's/^/      /' "$tmp/out" "$tmp/notes"
    fails=$((fails + 1))
  fi
}

failed() { [ "$code" -ne 0 ]; }
passed() { [ "$code" -eq 0 ]; }
says() { failed && grep -q -- "$1" "$tmp/out"; }
notified() { grep -q -- "$1" "$tmp/notes"; }
not_notified() { ! notified "$1"; }
silent() { passed && [ ! -s "$tmp/out" ] && [ ! -s "$tmp/notes" ]; }
missing() { [ ! -e "$1" ]; }
state_is() { [ "$(cat "$BACKUP_STATE")" = "$1" ]; }
finish() {
  [ "$fails" -eq 0 ] || { echo "$fails failed"; exit 1; }
  exit 0
}

# --- Cases that must stop before restic: the fake one records any call ---

unplug
backup --other
check "an unknown mode prints the usage" says "Usage:"
backup --auto
check "--auto skips in silence without the disk" silent
backup
check "a manual run without the disk is an error" says "not mounted"
backup --init
check "--init refuses without the disk" says "not mounted"

plug
backup
check "an empty source is an error" says "empty"
check "a backup that cannot start gives no start notice" not_notified "Respaldando"
check "an empty source notifies the failure" notified "Falló el respaldo"
touch "$BACKUP_SOURCE/.DS_Store"
backup
check "a source with only .DS_Store counts as empty" says "empty"
BACKUP_SOURCE="$tmp/nowhere" backup
check "a missing source is an error" says "missing"

mkdir -p "$BACKUP_SOURCE/app/src"
echo code >"$BACKUP_SOURCE/app/src/main.ts"
backup
check "a missing repo points to --init" says "--init"
check "a missing repo is not created" missing "$BACKUP_REPO"
echo recent >"$BACKUP_STATE"
backup --auto
check "--auto skips in silence after a recent success" silent
rm "$BACKUP_STATE"
check "none of these cases ran restic" missing "$tmp/restic-calls"

rm "$tmp/bin/restic"
hash -r
if ! command -v restic >/dev/null; then
  echo "skip  restic is not installed: the backup cases did not run"
  finish
fi

# --- Cases with real restic ---

# repo <args...>: restic on the test repo
repo() { RESTIC_PASSWORD=throwaway restic -r "$BACKUP_REPO" -q "$@"; }
snapshots() { repo snapshots --tag "$1" --json | jq length; }
count_is() { [ "$(snapshots "$1")" = "$2" ]; }

backup --init
check "--init creates the repo" test -f "$BACKUP_REPO/config"
backup --init
check "--init refuses an existing repo" says "already exists"

# What must be in the backup
mkdir -p "$BACKUP_SOURCE/app/"{dist,build,.wrangler}
echo built | tee "$BACKUP_SOURCE/app/"{dist,build,.wrangler}/file >/dev/null
echo "con espacios" >"$BACKUP_SOURCE/app/año nuevo.txt"
echo notes >"$BACKUP_SOURCE/app/environment.md"
ln -s src/main.ts "$BACKUP_SOURCE/app/link"
git init -q "$BACKUP_SOURCE/app"
rm "$BACKUP_SOURCE/.DS_Store"
cp -R "$BACKUP_SOURCE" "$tmp/expected"
mkdir "$tmp/expected/app/secrets"

# What must not
for dir in node_modules .venv venv .next .turbo .codegraph __pycache__ secrets secrets/deep; do
  mkdir -p "$BACKUP_SOURCE/app/$dir"
  echo unwanted >"$BACKUP_SOURCE/app/$dir/file"
done
for file in .DS_Store .env .env.local prod.env .dev.vars .dev.vars.local cert.pem server.key; do echo unwanted >"$BACKUP_SOURCE/app/$file"; done

backup
check "a backup passes" passed
check "a backup writes the ISO date in last-ok" grep -Eq '^20[0-9]{2}-[0-9]{2}-[0-9]{2}T[0-9:]{8}[+-][0-9]{4}$' "$BACKUP_STATE"
check "a backup first says to keep the disk plugged in" grep -q "No desconectes el disco.*Respaldando" <(head -1 "$tmp/notes")
check "a backup ends by saying the disk can go" grep -q "Ya puedes expulsar el disco.*Respaldo listo" <(tail -1 "$tmp/notes")
check "20 GB free gives no warning" not_notified "poco espacio"
repo restore latest --target "$tmp/restored" >/dev/null
check ".git is in the backup" test -f "$tmp/restored$BACKUP_SOURCE/app/.git/HEAD"
diff -r "$tmp/expected" "$tmp/restored$BACKUP_SOURCE" >"$tmp/out" 2>&1
code=$?
check "the restore equals the source without the excludes and secrets" passed

# Three snapshots of today for each tag. Restic keeps the first and the last of the day, so one is left over
for tag in workspace workspace other other other; do repo backup --tag "$tag" "$BACKUP_SOURCE"; done
echo old >"$BACKUP_STATE" && touch -t 202601010000 "$BACKUP_STATE"
echo changed >"$BACKUP_SOURCE/app/src/main.ts"
backup --auto
check "--auto runs after an old success" passed
check "--auto renews last-ok" grep -q '^20' "$BACKUP_STATE"
repo restore latest --tag workspace --path "$BACKUP_SOURCE" --target "$tmp/second" >/dev/null
check "the new snapshot has the change" grep -q changed "$tmp/second$BACKUP_SOURCE/app/src/main.ts"
check "prunes the old snapshots of this backup" count_is workspace 2
check "leaves the snapshots of other backups" count_is other 3

echo 19531249 >"$tmp/free"
backup
check "low space does not stop the backup" passed
check "low space is in the notification" notified "Respaldo listo: queda poco espacio en el disco"
check "low space is in the output" grep -q "WARNING: less than 20 GB" "$tmp/out"
echo 19531250 >"$tmp/free"

echo before >"$BACKUP_STATE"
chmod 000 "$BACKUP_SOURCE/app/environment.md"
backup
chmod 644 "$BACKUP_SOURCE/app/environment.md"
check "an unreadable file is an error" says "incomplete"
check "an unreadable file notifies as incomplete" notified "Respaldo incompleto"
check "an unreadable file leaves last-ok unchanged" state_is before
check "an incomplete backup prunes nothing" count_is workspace 3

BACKUP_PASSWORD_COMMAND="echo wrong" backup
check "a wrong password is an error" says "ERROR"
check "a wrong password notifies the failure" notified "Falló el respaldo"
check "a wrong password leaves last-ok unchanged" state_is before

finish
