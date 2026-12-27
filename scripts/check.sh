#!/usr/bin/env bash
# Checks this repo: config, rule imports, shell syntax, tests and the skills listed in the READMEs.
# Runs every check, prints each failure and exits 1 if there is any. The pre-commit hook and the CI
# run it. It checks the working tree of the checkout it lives in, never the live ~/dotfiles.
# Needs git, jq and python3. Usage: bash scripts/check.sh

cd "$(dirname "${BASH_SOURCE[0]}")/.." || exit 1

# In a hook, Git points at the commit's index and repo. The file list needs that index (commit -a and
# commit <path> use a temporary one), but the tests must not inherit any of it.
tracked=$(mktemp)
output=$(mktemp)
trap 'rm -f "$tracked" "$output"' EXIT
index=${GIT_INDEX_FILE:-}
unset $(git rev-parse --local-env-vars)
if ! (
  [ -n "$index" ] && export GIT_INDEX_FILE="$index"
  git ls-files -z
) >"$tracked"; then
  echo "FAIL  git ls-files: cannot list the tracked files"
  exit 1
fi

fails=0

# run <name> <command...>: one line when it passes, its whole output when it fails
run() {
  local name=$1
  shift
  if "$@" >"$output" 2>&1; then
    echo "ok    $name"
  else
    echo "FAIL  $name"
    sed 's/^/      /' "$output"
    fails=$((fails + 1))
  fi
}

shell_syntax() {
  local file bad=0
  while IFS= read -r -d '' file; do
    case $file in
      *.sh | .githooks/*) bash -n "$file" || bad=1 ;;
    esac
  done <"$tracked"
  return "$bad"
}

run "opencode.jsonc" python3 scripts/check_repo.py config
run "rule imports" python3 scripts/check_repo.py imports
run "README skills" python3 scripts/check_repo.py skills "$tracked"
run "shell syntax" shell_syntax
run "statusline tests" bash ai/claude/statusline/statusline-test.sh
run "audit-skills tests" bash scripts/audit-skills-test.sh
run "backup-workspace tests" bash scripts/backup-workspace-test.sh
run "clean-dev-temp tests" bash scripts/clean-dev-temp-test.sh
run "cuadrar-tarjeta tests" python3 -m unittest discover -s ai/skills/cuadrar-tarjeta/scripts
run "offer-quote tests" python3 -m unittest discover -s ai/skills/offer-quote/scripts
run "para-fotos tests" python3 -m unittest discover -s ai/skills/para-fotos/scripts

[ "$fails" -eq 0 ] || { echo "$fails failed"; exit 1; }
