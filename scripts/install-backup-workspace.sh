#!/usr/bin/env bash
# Installs the launchd job that runs backup-workspace.sh --auto, and the small app it opens.
# macOS denies ~/Documents to a script that launchd runs directly. The app has its own permission for
# Documents and the external disk, so bash does not need Full Disk Access. macOS may ask for them on the first run.
# An app that exists is kept: a rebuilt one loses its permissions. Usage: bash scripts/install-backup-workspace.sh
set -euo pipefail

label=com.plizarraga.backup-workspace
app="$HOME/Applications/Respaldo Workspace.app" # the plist opens this path
info="$app/Contents/Info.plist"
agent="$HOME/Library/LaunchAgents/$label.plist"

if [[ ! -d "$app" ]]; then
  mkdir -p "$HOME/Applications"
  osacompile -o "$app" -e 'do shell script "exec /bin/bash \"$HOME/dotfiles/scripts/backup-workspace.sh\" --auto >>\"$HOME/Library/Logs/backup-workspace.log\" 2>&1"'
  plutil -replace CFBundleIdentifier -string "$label" "$info"
  plutil -replace LSUIElement -bool true "$info" # no Dock icon
  plutil -replace NSDocumentsFolderUsageDescription -string "Para copiar tu Workspace al disco externo." "$info"
  plutil -replace NSRemovableVolumesUsageDescription -string "Para guardar el respaldo en tu disco externo." "$info"
  codesign --force -s - --identifier "$label" "$app"
fi
codesign --verify "$app"

mkdir -p "$(dirname "$agent")"
cp "$(dirname "${BASH_SOURCE[0]}")/../macos/launchd/$label.plist" "$agent"
if launchctl print "gui/$UID/$label" >/dev/null 2>&1; then
  launchctl bootout "gui/$UID/$label"
  sleep 1
fi
launchctl bootstrap "gui/$UID" "$agent"
echo "installed: $label"
