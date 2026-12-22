#!/usr/bin/env bash
# Cambia los modelos de opencode (sesión principal y los tres agentes) entre las dos suscripciones.
#   opencode-modelos            muestra los modelos configurados
#   opencode-modelos openai     suscripción de OpenAI (lo normal)
#   opencode-modelos go         OpenCode Go (cuando se acaba el cupo de OpenAI)
# Para cambiar qué modelo usa cada rol, edita las dos listas de abajo.
set -euo pipefail

AGENTS="${OPENCODE_AGENTS_DIR:-$HOME/dotfiles/ai/opencode/agents}"
CONFIG="${OPENCODE_CONFIG_FILE:-$HOME/.config/opencode/opencode.jsonc}"
ROLES="implementador revisor-standards revisor-spec"

model_for() { # <proveedor> <rol>
  case "$1:$2" in
    openai:principal)         echo "openai/gpt-6.3-astra#medium" ;;
    openai:implementador)     echo "openai/gpt-6.2-sol#medium" ;;
    openai:revisor-standards) echo "openai/gpt-6.2-sol#high" ;;
    openai:revisor-spec)      echo "openai/gpt-6.3-astra#high" ;;

    go:principal)             echo "opencode-go/deepseek-v4.1-flash#high" ;;
    go:implementador)         echo "opencode-go/deepseek-v4.1-flash#high" ;;
    go:revisor-standards)     echo "opencode-go/glm-5.3#high" ;;
    go:revisor-spec)          echo "opencode-go/kimi-k3.1-pro#max" ;;
  esac
}

# En opencode.jsonc hay dos modelos: el de la raíz (sin #variante, opencode la descarta ahí) y el de agents.build.
ROOT_RE='^(  "model": ")([^"]*)(")'
BUILD_RE='("build": \{\s*"model": ")([^"]*)(")'
AGENT_RE='^(model: )(\S+)()$'

get() { RE="$2" perl -0777 -ne 'my @m; push @m, $2 while /$ENV{RE}/mg; exit 1 if @m != 1; print $m[0]' "$1"; }
put() { RE="$2" NEW="$3" perl -0777 -pe 's/$ENV{RE}/$1$ENV{NEW}$3/m' "$1"; }

# Todo se comprueba antes de escribir: si un archivo no tiene la forma esperada, no cambia ninguno.
check() {
  local role
  for role in $ROLES; do
    get "$AGENTS/$role.md" "$AGENT_RE" >/dev/null || { echo "ERROR: $AGENTS/$role.md no existe o no tiene una sola línea «model:»" >&2; exit 1; }
  done
  get "$CONFIG" "$ROOT_RE" >/dev/null && get "$CONFIG" "$BUILD_RE" >/dev/null ||
    { echo "ERROR: $CONFIG no tiene «model» en la raíz y en agents.build" >&2; exit 1; }
}

show() {
  local role
  printf '%-18s %s\n' principal "$(get "$CONFIG" "$BUILD_RE")"
  for role in $ROLES; do printf '%-18s %s\n' "$role" "$(get "$AGENTS/$role.md" "$AGENT_RE")"; done
}

write() { # <archivo> <contenido>; conserva permisos y enlaces
  printf '%s\n' "$2" > "$1"
}

case "${1:-}" in
  "") check; show; exit 0 ;;
  openai|go) provider="$1" ;;
  *) sed -n '2,5p' "$0"; exit 1 ;;
esac

check
for role in $ROLES; do
  write "$AGENTS/$role.md" "$(put "$AGENTS/$role.md" "$AGENT_RE" "$(model_for "$provider" "$role")")"
done
main="$(model_for "$provider" principal)"
write "$CONFIG" "$(put "$CONFIG" "$ROOT_RE" "${main%%#*}")"
write "$CONFIG" "$(put "$CONFIG" "$BUILD_RE" "$main")"
show

if [[ -z "${OPENCODE_CONFIG_FILE:-}" ]]; then
  opencode reload || echo "AVISO: corre «opencode reload» o reinicia opencode para aplicar el cambio." >&2
fi
echo "Abre una sesión nueva: las que ya estaban abiertas pueden seguir con su modelo anterior."
