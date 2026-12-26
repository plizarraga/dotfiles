#!/usr/bin/env bash
# Backs up ~/Documents/workspace to an encrypted restic repo on the external disk, with history.
#   backup-workspace.sh          backs up now
#   backup-workspace.sh --auto   what launchd runs: does nothing without the disk or if the last success is recent
#   backup-workspace.sh --init   creates the repo, once
# The password lives in the Keychain, and losing it loses the backup. last-ok changes only when every step passed.
# The BACKUP_* variables below change the paths and the password command; the tests use them.
set -uo pipefail

mode="${1:-now}"
if [[ $# -gt 1 || ! "$mode" =~ ^(now|--auto|--init)$ ]]; then
  echo "Usage: $0 [--auto|--init]" >&2
  exit 1
fi

source_dir="${BACKUP_SOURCE:-$HOME/Documents/workspace}"
disk="${BACKUP_DISK:-/Volumes/Peter SSD}"
repo="${BACKUP_REPO:-$disk/respaldo-workspace}"
state="${BACKUP_STATE:-$HOME/.local/state/backup-workspace/last-ok}"
recent_minutes=1200 # 20 hours
low_space_kb=19531250 # 20 GB, as Finder counts them
tag=workspace

# launchd lacks Homebrew's folder
export PATH="$PATH:/opt/homebrew/bin"
export RESTIC_REPOSITORY="$repo"
export RESTIC_PASSWORD_COMMAND="${BACKUP_PASSWORD_COMMAND:-security find-generic-password -s restic-workspace -w}"
unset RESTIC_REPOSITORY_FILE RESTIC_PASSWORD RESTIC_PASSWORD_FILE

# The secrets live in a password manager; the rest can be installed or built again.
excludes=(
  node_modules .venv venv .next .turbo .codegraph __pycache__ .DS_Store
  .env '.env.*' '*.env' '.dev.vars*' '*.pem' '*.key' 'secrets/*'
)

die() {
  echo "ERROR: $1" >&2
  exit 1
}

low_space() {
  local free
  free="$(df -Pk "$disk" 2>/dev/null | awk 'NR == 2 { print $4 }')"
  [[ "$free" =~ ^[0-9]+$ && "$free" -lt "$low_space_kb" ]]
}

# show <title> <details>
show() {
  osascript -e "display notification \"$2\" with title \"$1\"" >/dev/null 2>&1
}

# notify <title> [details]: how the backup ended, with a warning about low space. Only launchd runs write to the log
notify() {
  local title="$1" details="Detalles en la terminal"
  if low_space; then
    title="$1: queda poco espacio en el disco"
    echo "WARNING: less than 20 GB free on $disk" >&2
  fi
  [[ "$mode" == "--auto" ]] && details="Detalles en ~/Library/Logs/backup-workspace.log"
  show "$title" "${2:-$details}"
}

fail() {
  notify "Falló el respaldo"
  die "$1"
}

# A folder can stay in /Volumes after its disk is gone, so ask mount
if [[ "$(mount)" != *" on $disk ("* ]]; then
  [[ "$mode" == "--auto" ]] && exit 0
  die "the disk is not mounted: $disk"
fi

if [[ "$mode" == "--init" ]]; then
  [[ ! -e "$repo/config" ]] || die "the repo already exists: $repo"
  command -v restic >/dev/null || die "restic is not installed"
  restic init || die "restic init failed"
  exit 0
fi

if [[ "$mode" == "--auto" && -n "$(find "$state" -mmin "-$recent_minutes" 2>/dev/null)" ]]; then
  exit 0
fi

# Resolved, because restic saves a link as a link. Finder leaves a .DS_Store in empty folders.
source_dir="$(cd "$source_dir" 2>/dev/null && pwd -P)" || fail "the source is missing or macOS denies access to it"
[[ -n "$(ls -A "$source_dir" 2>/dev/null | grep -vx '.DS_Store')" ]] ||
  fail "the source is empty or macOS denies access to it: $source_dir"
[[ -e "$repo/config" ]] || fail "no repo in $repo; create it with --init"
command -v restic >/dev/null || fail "restic is not installed"

echo "$(date '+%Y-%m-%d %H:%M') backing up $source_dir"
show "Respaldando" "No desconectes el disco"
# Keeps the Mac awake until this script ends
caffeinate -i -w $$ >/dev/null 2>&1 &

# A disk unplugged halfway leaves a lock; unlock removes only the stale ones
restic unlock || fail "restic unlock failed"

# Grouped by path and not by host, because macOS can change the host name with the network
args=()
for pattern in "${excludes[@]}"; do args+=(--exclude "$pattern"); done
restic backup --tag "$tag" --group-by paths "${args[@]}" "$source_dir"
code=$?
if [[ $code -eq 3 ]]; then
  notify "Respaldo incompleto"
  die "incomplete backup: restic could not read some files, listed above"
fi
[[ $code -eq 0 ]] || fail "restic backup failed (exit $code)"

restic forget --tag "$tag" --group-by paths --keep-daily 7 --keep-weekly 4 --keep-monthly 3 --prune ||
  fail "restic forget failed"
restic check || fail "restic check failed"

{ mkdir -p "$(dirname "$state")" && date '+%Y-%m-%dT%H:%M:%S%z' >"$state"; } || fail "cannot write $state"
echo "$(date '+%Y-%m-%d %H:%M') backup finished"
notify "Respaldo listo" "Ya puedes expulsar el disco"
exit 0
