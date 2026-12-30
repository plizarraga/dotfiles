<div align="center">

# Dotfiles

[English](README.md) | **Español**

_Una fuente de verdad para la configuración de mis agentes de IA en macOS._

![Platform](https://img.shields.io/badge/platform-macOS-lightgrey?style=flat-square)
![Shell](https://img.shields.io/badge/shell-bash-4EAA25?style=flat-square&logo=gnubash&logoColor=white)
![Agents](https://img.shields.io/badge/agents-Claude%20Code%20%7C%20Codex-8A63D2?style=flat-square)

[Características](#características) • [Estructura](#estructura) • [Skills](#skills-personalizados) • [En proyectos](#usar-los-skills-en-proyectos) • [Crear un skill](#crear-un-skill-nuevo) • [Uso](#uso) • [Problemas](#solución-de-problemas) • [Recuperación](#respaldos-y-recuperación)

</div>

Este repositorio guarda mis **skills personalizados**, mi **configuración de Claude Code y OpenCode** (subagentes, hooks, barra de estado y reglas) y los scripts que los mantienen. Los agentes leen todo mediante enlaces simbólicos, sin duplicar archivos.

## Características

- **Una sola copia por skill:** los agentes la consumen mediante enlaces simbólicos.
- **Auditoría de duplicados:** detecta directorios idénticos o divergentes entre agentes.
- **Sincronización segura:** modo simulación por defecto, respaldos fechados y sin sobrescribir rutas existentes.
- **Subagentes del flujo de trabajo:** un implementador y dos revisores, para Claude Code y OpenCode.
- **Cambio de modelos:** un comando pasa OpenCode de OpenAI a OpenCode Go y de regreso.
- **Skills de estructura de proyectos:** convenciones para Angular, Hono, NestJS y React + Vite + shadcn/ui.

> [!NOTE]
> Este README cubre los skills, la configuración de los agentes y los scripts incluidos. El repositorio no automatiza la instalación del sistema, la terminal ni otras herramientas.

## Estructura

```text
~/dotfiles/
├── .githooks/pre-commit        # Hook pre-commit de Git: corre scripts/check.sh
├── .github/workflows/check.yml # GitHub Action: corre scripts/check.sh en los PRs y en main
├── ai/
│   ├── claude/CLAUDE.md        # Reglas globales de Claude Code (enlazado desde ~/.claude/CLAUDE.md)
│   ├── claude/agents/          # Subagentes de Claude Code (enlazados desde ~/.claude/agents/)
│   ├── claude/hooks/           # Hooks de Claude Code (enlazados desde ~/.claude/hooks/)
│   ├── claude/statusline/      # Barra de estado de Claude Code y sus pruebas (enlazada desde ~/.claude/statusline-command.sh)
│   ├── gentle-shell/AGENTS.md  # Reglas globales de Gentle Shell (enlazado desde ~/.gentle-shell/agent/AGENTS.md)
│   ├── opencode/agents/        # Subagentes de OpenCode (enlazados desde ~/.config/opencode/agents/)
│   ├── opencode/AGENTS.md      # Reglas globales de OpenCode (enlazado desde ~/.config/opencode/AGENTS.md)
│   ├── opencode/opencode.jsonc # Configuración de OpenCode, sin claves (enlazado desde ~/.config/opencode/opencode.jsonc)
│   ├── rules/common.md         # Reglas que comparten Claude Code y OpenCode
│   └── skills/                 # Skills personalizados (versionados)
│       ├── angular-project-structure/
│       ├── astro-project-structure/
│       ├── code-review/
│       ├── competencia-mensual/
│       ├── cuadrar-tarjeta/
│       ├── cv-optimizer/
│       ├── dependabot-setup/
│       ├── hono-project-structure/
│       ├── implement/
│       ├── nestjs-project-structure/
│       ├── new-job-application/
│       ├── nuevo-cliente/
│       ├── offer-quote/
│       ├── para-buscar/
│       ├── para-fotos/
│       ├── para-guardar/
│       ├── para-init/
│       ├── para-proyecto/
│       ├── para-revision/
│       ├── react-vite-shadcn-project-structure/
│       ├── readme/
│       ├── todo-es-un-anuncio/
│       ├── typescript-documentation/
│       └── unit-testing-expert/
├── macos/launchd/              # Tareas de launchd para backup-workspace.sh y clean-dev-temp.sh
├── scripts/
│   ├── audit-skills.sh         # Detecta duplicados y ediciones locales en los skills instalados
│   ├── audit-skills-test.sh    # Pruebas de audit-skills.sh
│   ├── audit_skill_edits.py    # Revisión de ediciones locales que usa audit-skills.sh
│   ├── backup-workspace.sh     # Respalda ~/Documents/workspace en el disco externo
│   ├── backup-workspace-test.sh # Pruebas de backup-workspace.sh
│   ├── install-backup-workspace.sh # Instala el respaldo automático
│   ├── check.sh                # Revisa todo el repo
│   ├── check_repo.py           # Revisiones de archivos que usa check.sh
│   ├── claude-usage.sh         # Mide el arranque de Claude Code y su uso de 30 días
│   ├── claude_usage.py         # Reporte de 30 días que usa claude-usage.sh
│   ├── clean-dev-temp.sh       # Borra las carpetas temporales que dejan las pruebas y herramientas
│   ├── clean-dev-temp-test.sh  # Pruebas de clean-dev-temp.sh
│   ├── opencode-modelos.sh     # Cambia los modelos de OpenCode entre OpenAI y OpenCode Go
│   └── sync-skills.sh          # Deduplica y crea enlaces simbólicos
└── backups/
    └── skills/                 # Respaldos de deduplicación (ignorados por Git)
```

Cada skill vive en su propio directorio con un `SKILL.md` y, según el caso, recursos adicionales:

- `references/`: documentación de apoyo que el agente carga bajo demanda.
- `agents/openai.yaml`: metadatos para Codex.
- `assets/icon.svg`: ícono del skill.

### Cómo se comparten los skills

| Ubicación | Responsabilidad |
| --- | --- |
| `~/dotfiles/ai/skills/` | Fuente de verdad de los skills personalizados. |
| `~/.agents/skills/` | Skills globales administrados por `npx skills` y enlaces a los personalizados. |
| `~/.claude/skills/` | Skills exclusivos de Claude Code y enlaces a skills globales o personalizados. |
| `~/dotfiles/backups/skills/` | Copias creadas durante la deduplicación. |

```mermaid
flowchart LR
  N["npx skills"] -- instala y actualiza --> A["~/.agents/skills/"]
  A -- enlace --> D["~/dotfiles/ai/skills/<br/>(fuente de verdad)"]
  C["~/.claude/skills/"] -- enlace --> D
  C -- enlace relativo --> A
```

Los enlaces simbólicos permiten que todos los agentes usen una única copia:

```text
~/.agents/skills/hono-project-structure  -> ~/dotfiles/ai/skills/hono-project-structure
~/.claude/skills/hono-project-structure  -> ~/dotfiles/ai/skills/hono-project-structure
~/.claude/skills/tdd                     -> ../../.agents/skills/tdd
```

## Skills personalizados

| Skill | Propósito |
| --- | --- |
| [`angular-project-structure`](ai/skills/angular-project-structure/SKILL.md) | Estructura Angular por funcionalidades, con límites `ui`, `data-access` y `utils`. |
| [`astro-project-structure`](ai/skills/astro-project-structure/SKILL.md) | Ubicación de archivos en sitios Astro (landing pages, blogs, sitios de contenido): páginas, layouts, capas de componentes, content collections, `lib`, actions, assets y archivos de SEO. |
| [`code-review`](ai/skills/code-review/SKILL.md) | Revisión de un diff en dos ejes, Standards y Spec, con subagentes en paralelo. Adaptada de [mattpocock/skills](https://github.com/mattpocock/skills). |
| [`competencia-mensual`](ai/skills/competencia-mensual/SKILL.md) | Análisis mensual de la competencia de un cliente con la Biblioteca de anuncios de Meta y Apify: ganadores, anuncios nuevos y apagados, anunciantes nuevos e ideas para copiar como artista, en un reporte con fecha. |
| [`cuadrar-tarjeta`](ai/skills/cuadrar-tarjeta/SKILL.md) | Compara el estado de cuenta de la tarjeta (PDF) cargo por cargo con Finance Tracker: lo renombra, comprueba que se leyó completo, lista las diferencias y cuadra la tarjeta al cerrar el mes. |
| [`cv-optimizer`](ai/skills/cv-optimizer/SKILL.md) | Adapta un CV a una vacante para ATS: match de keywords y puntaje, brechas y reglas de redacción, usando solo lo que respalda el CV fuente. |
| [`dependabot-setup`](ai/skills/dependabot-setup/SKILL.md) | Instala, audita y repara Dependabot en un repo: `dependabot.yml`, agrupación, cooldown, conflictos de lockfile y orden de merge de PRs. |
| [`hono-project-structure`](ai/skills/hono-project-structure/SKILL.md) | Ubicación de archivos en apps Hono para Workers, Node.js, Bun y Deno. |
| [`implement`](ai/skills/implement/SKILL.md) | Implementa un spec o tickets con pruebas primero, hasta un PR con los checks en verde. Adaptada de [mattpocock/skills](https://github.com/mattpocock/skills). |
| [`nestjs-project-structure`](ai/skills/nestjs-project-structure/SKILL.md) | Organización por funcionalidades de módulos, controladores, servicios y DTOs en NestJS. |
| [`new-job-application`](ai/skills/new-job-application/SKILL.md) | Convierte un job description pegado en una carpeta de aplicación completa del repo career: compatibilidad, CV, introducción, mock interview y mensaje para el reclutador, siguiendo el workflow de ese repo. |
| [`nuevo-cliente`](ai/skills/nuevo-cliente/SKILL.md) | Arranca el repo de un cliente en el Workspace desde la plantilla: la copia, pregunta la relación con el cliente una pregunta a la vez, marca lo que no se sabe como PENDIENTE y registra la carpeta de artifacts de claude.ai. |
| [`offer-quote`](ai/skills/offer-quote/SKILL.md) | Escribe la cotización de una app o automatización con *$100M Offers* de Hormozi: el diagnóstico antes de la reunión o la oferta para el cliente, con estructura fija, precio por regla verificado con un script probado, garantía, bonos con fecha y marca de borrador hasta aprobarla. |
| [`para-buscar`](ai/skills/para-buscar/SKILL.md) | Encuentra un documento personal en las carpetas PARA, del índice al archivo, y agrega lo que le faltaba al índice. |
| [`para-fotos`](ai/skills/para-fotos/SKILL.md) | Clasifica por tema las fotos y videos nuevos de iCloud, propone qué borrar y copia lo nuevo al disco externo. |
| [`para-guardar`](ai/skills/para-guardar/SKILL.md) | Guarda un documento, o todo lo que hay en el inbox de Drive, en las carpetas PARA: lo lee, le pone nombre, lo mueve a su lugar y actualiza el índice. |
| [`para-init`](ai/skills/para-init/SKILL.md) | Prepara las carpetas PARA en una Mac nueva, con otro proveedor de nube o desde cero. Solo corre al escribirlo. |
| [`para-proyecto`](ai/skills/para-proyecto/SKILL.md) | Abre, cambia, pausa o cierra un proyecto del tablero PARA en Notion, y distingue un proyecto de un área. |
| [`para-revision`](ai/skills/para-revision/SKILL.md) | Revisión semanal de PARA: vacía Descargas, el Escritorio y el inbox de Drive, actualiza los proyectos activos, archiva lo terminado y revisa los índices. Una vez al mes, analiza todos los proyectos juntos y clasifica las fotos nuevas. |
| [`react-vite-shadcn-project-structure`](ai/skills/react-vite-shadcn-project-structure/SKILL.md) | Organización de apps React + Vite + TypeScript con shadcn/ui. |
| [`readme`](ai/skills/readme/SKILL.md) | Crea, actualiza o audita el README de un proyecto: secciones elegidas según lo que hay en el repo, cada comando y variable verificados, y la prueba de Quick Start en diez minutos. |
| [`todo-es-un-anuncio`](ai/skills/todo-es-un-anuncio/SKILL.md) | Convierte una carpeta de material suelto en anuncios de Meta para el laboratorio mixto: inventario, un propósito por pieza, ideas con gancho, cuerpo y CTA, y armado con ffmpeg, subidos en pausa. |
| [`typescript-documentation`](ai/skills/typescript-documentation/SKILL.md) | Comentarios TSDoc/JSDoc concisos y precisos, en inglés, para funciones, clases, tipos y APIs públicas de TypeScript. |
| [`unit-testing-expert`](ai/skills/unit-testing-expert/SKILL.md) | Tests con Vitest/Jest + Testing Library bajo reglas estrictas: AAA, aserciones mínimas y comportamiento visible al usuario. |

## Usar los skills en proyectos

Después de sincronizar, los skills están disponibles en **todos tus proyectos** sin configuración adicional: Claude Code los lee de `~/.claude/skills/` y Codex de `~/.agents/skills/`.

### Activación automática

El agente carga un skill cuando tu petición coincide con su `description`. Basta con trabajar con normalidad dentro del proyecto:

```text
> Crea la feature de facturación con su listado y formulario        # React + Vite + shadcn
> ¿Dónde pongo el middleware de autenticación de esta app Hono?     # Hono
> Agrega un módulo de usuarios con controlador, servicio y DTOs     # NestJS
> Abre localhost:5173 y prueba el flujo de login                    # Playwright CLI
```

### Invocación explícita

Para forzar un skill concreto:

| Agente | Sintaxis |
| --- | --- |
| Claude Code | `/react-vite-shadcn-project-structure` |
| Codex | `$react-vite-shadcn-project-structure` (usa `/skills` para listarlos) |

Puedes añadir instrucciones después del nombre, por ejemplo: `/angular-project-structure revisa la carpeta src/app/orders`.

### Skills solo para un proyecto

Para que un skill aplique únicamente a un repositorio, o para compartirlo con tu equipo, cópialo dentro del proyecto:

```bash
# Claude Code
mkdir -p .claude/skills
cp -R ~/dotfiles/ai/skills/hono-project-structure .claude/skills/

# Codex
mkdir -p .agents/skills
cp -R ~/dotfiles/ai/skills/hono-project-structure .agents/skills/
```

> [!TIP]
> Copia en lugar de enlazar cuando el repositorio se comparte: un enlace a `~/dotfiles` solo funciona en tu equipo. A cambio, la copia no recibe las actualizaciones de `ai/skills/`.

## Crear un skill nuevo

Un skill creado en `ai/skills/` llega a Claude Code, Codex y OpenCode con solo enlazarlo en dos carpetas:

| Agente | Carpetas globales que lee |
| --- | --- |
| Claude Code | `~/.claude/skills/` |
| Codex | `~/.agents/skills/` (y la obsoleta `~/.codex/skills/`) |
| OpenCode | `~/.config/opencode/skills/`, `~/.claude/skills/` y `~/.agents/skills/` |

1. Crea el directorio y su `SKILL.md`:

   ```bash
   mkdir -p ~/dotfiles/ai/skills/mi-skill
   ```

   ```markdown
   ---
   name: mi-skill
   description: Qué hace y cuándo usarlo. De esto depende la activación automática.
   ---

   # Mi skill

   Instrucciones para el agente...
   ```

   El `name` debe coincidir con el nombre del directorio.

2. Crea los enlaces en `~/.agents/skills/` y `~/.claude/skills/`:

   ```bash
   bash ~/dotfiles/scripts/sync-skills.sh --dry-run
   bash ~/dotfiles/scripts/sync-skills.sh --apply
   ```

3. Úsalo:

   | Agente | Invocación |
   | --- | --- |
   | Claude Code | `/mi-skill` o automática por `description` |
   | Codex | `$mi-skill` o automática por `description` |
   | OpenCode | Automática mediante su herramienta `skill` |

Las ediciones posteriores en `ai/skills/mi-skill/` se reflejan en todos los agentes sin volver a sincronizar.

> [!NOTE]
> OpenCode descubre el skill en `~/.claude/skills/` y en `~/.agents/skills/`. Ambas rutas apuntan a la misma copia; si aparece duplicado, revisa cómo resuelve los nombres repetidos.

## Uso

### Auditar skills

```bash
bash ~/dotfiles/scripts/audit-skills.sh
```

Compara los directorios reales (no enlaces) que existen con el mismo nombre en `~/.agents/skills/` y `~/.claude/skills/`:

- `IDENTICAL`: el contenido coincide y puede deduplicarse.
- `DIFFERENT`: el contenido difiere y requiere revisión manual.
- `ERROR`: `diff` no pudo compararlos (por ejemplo, un archivo sin permiso de lectura); su mensaje se muestra arriba.

También compara cada directorio real de `~/.codex/skills/` (la carpeta obsoleta que Codex aún lee) con el mismo skill en `~/.agents/skills/` o, si no existe, en `~/.claude/skills/`. Esos resultados llevan el prefijo `codex/`. `sync-skills.sh` no gestiona esta carpeta: sustituye la copia duplicada por un enlace a mano. Mueve antes la copia; si no, `ln -s` crea el enlace dentro del directorio existente:

```bash
mkdir -p ~/dotfiles/backups/skills/codex-manual
mv ~/.codex/skills/<nombre-skill> ~/dotfiles/backups/skills/codex-manual/
ln -s ../../.claude/skills/<nombre-skill> ~/.codex/skills/<nombre-skill>
```

> [!NOTE]
> `_shared` y `codex/_shared` aparecen como `DIFFERENT` de forma esperada: su contenido difiere entre agentes. `sync-skills.sh` ignora cualquier directorio que empiece con `_`.

La sección `Plugin Skills Audit` revisa los plugins de Claude Code habilitados en `~/.claude/settings.json`. Si un skill del plugin tiene el mismo nombre que una entrada de `~/.claude/skills/` (enlace o directorio), lo reporta como `PLUGIN-DUP`: Claude lo cargaría dos veces (por ejemplo, `wrangler` y `cloudflare:wrangler`). `~/.agents/skills/` no cuenta, porque Claude Code no lo lee.

Para resolverlo, borra el enlace de `~/.claude/skills/` y conserva el plugin; Codex y OpenCode siguen leyendo `~/.agents/skills/`:

```bash
rm ~/.claude/skills/<nombre-skill>
rm ~/.codex/skills/<nombre-skill>   # si apuntaba a ~/.claude/skills y quedó roto
```

La sección `Local Edits Audit` compara cada skill instalado por `npx skills` con el hash de `~/.agents/.skill-lock.json`:

- `EDITED`: cambió después de instalarse, y `npx skills update` borraría ese cambio. Para conservarlo, mueve el skill a `ai/skills/`.
- `UNKNOWN`: no se pudo decidir; el motivo va entre paréntesis. Compáralo con su repo de origen si importa.

> [!TIP]
> Un paquete de skills debe tener una sola fuente por agente. Si trae MCP, hooks o comandos, instala el plugin en Claude. Si solo trae skills y varios agentes los usan, instálalos con `npx skills` en `~/.agents/skills/`. Los skills propios van en `ai/skills/`.

### Sincronizar

Simular primero (es el modo por defecto si no se pasa argumento):

```bash
bash ~/dotfiles/scripts/sync-skills.sh --dry-run
```

Aplicar los cambios:

```bash
bash ~/dotfiles/scripts/sync-skills.sh --apply
```

El script:

1. Detecta directorios idénticos entre `~/.agents/skills/` y `~/.claude/skills/`.
2. Mueve la copia de Claude a `~/dotfiles/backups/skills/<fecha-hora>/claude/`.
3. La reemplaza por un enlace relativo al directorio global.
4. Crea los enlaces que falten desde `~/.agents/skills/` y `~/.claude/skills/` hacia `~/dotfiles/ai/skills/`.
5. Omite directorios con contenido distinto y rutas que ya existen, incluidos enlaces rotos.

> [!IMPORTANT]
> Revisa siempre la salida de `--dry-run` antes de `--apply`. El script no descarga skills ni resuelve conflictos de contenido.

> [!WARNING]
> Los enlaces a skills personalizados son absolutos (`$HOME/dotfiles/...`). Si restauras los dotfiles en otra ruta, tendrás que recrearlos.

### Enlazar la configuración de Claude Code

En una computadora nueva, enlaza las reglas, los subagentes, el hook y la barra de estado. Si un archivo ya existe, `ln` se detiene sin reemplazarlo: muévelo antes.

```bash
mkdir -p ~/.claude/agents ~/.claude/hooks
ln -s ~/dotfiles/ai/claude/CLAUDE.md ~/.claude/CLAUDE.md
ln -s ~/dotfiles/ai/claude/agents/*.md ~/.claude/agents/
ln -s ~/dotfiles/ai/claude/hooks/engram-session.sh ~/.claude/hooks/
ln -s ~/dotfiles/ai/claude/statusline/statusline.sh ~/.claude/statusline-command.sh
```

Después agrega esto a `~/.claude/settings.json`, que no se versiona aquí:

```json
{
  "statusLine": { "type": "command", "command": "bash ~/.claude/statusline-command.sh" },
  "hooks": {
    "SessionStart": [
      {
        "matcher": "^(startup|resume|clear|compact|fork)$",
        "hooks": [{ "type": "command", "command": "~/.claude/hooks/engram-session.sh start", "timeout": 10 }]
      }
    ],
    "SessionEnd": [
      { "hooks": [{ "type": "command", "command": "~/.claude/hooks/engram-session.sh end", "timeout": 5 }] }
    ]
  },
  "autoMode": {
    "allow": [
      "$defaults",
      "Own PR Merge: Merging, with `gh pr merge <n> --squash` or the method the repo documents, a PR that Claude opened or worked on in this session, in a repo under github.com/plizarraga, when the user asked for the change, every check has finished green (or the repo has no CI and its local checks passed), and the merge does not deploy to production, run a data migration or delete data. The user gave standing approval for these merges in their global rules (~/dotfiles/ai/rules/common.md), and it counts as the human approval that Merge Without Review asks for. Does NOT cover `--admin`, `--auto`, pending or failing checks, PRs opened by other people or bots, a merge into a branch that deploys to production, or repos of other owners.",
      "Own Branch Cleanup: Once that PR is `MERGED`, deleting its own `type/description` branch, local and remote, and removing its worktree. Does NOT cover `main`, `master`, `develop`, or a branch or worktree with commits or changes that are not in the merged PR."
    ]
  }
}
```

Las entradas de `autoMode.allow` respaldan las reglas de Delivery de `ai/rules/common.md`: permiten que el modo automático fusione los PR del propio Claude y limpie sus ramas sin preguntar. `autoMode` solo cuenta en la configuración de usuario o administrada (managed), o con `--settings`; Claude Code [lo ignora en el `.claude/` de un proyecto](https://code.claude.com/docs/en/auto-mode-config#where-the-classifier-reads-configuration).

### Enlazar la configuración de OpenCode

En una computadora nueva, enlaza los subagentes, la configuración y las reglas, y guarda la clave de Context7 fuera del repo (copia antes la clave):

```bash
mkdir -p ~/.config/opencode/agents
mkdir -p -m 700 ~/.config/opencode/secrets
ln -s ~/dotfiles/ai/opencode/agents/*.md ~/.config/opencode/agents/
ln -s ~/dotfiles/ai/opencode/opencode.jsonc ~/.config/opencode/opencode.jsonc
ln -s ~/dotfiles/ai/opencode/AGENTS.md ~/.config/opencode/AGENTS.md
(umask 077; pbpaste > ~/.config/opencode/secrets/context7-key)   # la clave copiada
```

> [!WARNING]
> Este repo es público. Nunca escribas una clave en `opencode.jsonc`: guárdala en `~/.config/opencode/secrets/` y referénciala como `{file:~/.config/opencode/secrets/<nombre>}`.

Las reglas compartidas viven solo en `ai/rules/common.md`: Claude Code las importa desde `ai/claude/CLAUDE.md` y OpenCode las carga con `instructions` en `opencode.jsonc`. Lo que cambia entre los dos (subagentes, el hook de Engram) se queda en `CLAUDE.md` y en el bloque `pedro:rules` de `AGENTS.md`. `gentle-ai sync` escribe el bloque `gentle-ai:codegraph-guidance` en los dos archivos.

Gentle Shell no carga `common.md`, porque sus reglas de entrega y de Engram pueden chocar con las propias. Lee `ai/gentle-shell/AGENTS.md`, que repite solo la regla de los scripts de Bash: cámbiala en los dos archivos.

```bash
ln -s ~/dotfiles/ai/gentle-shell/AGENTS.md ~/.gentle-shell/agent/AGENTS.md
```

### Cambiar los modelos de OpenCode

OpenCode usa la suscripción de OpenAI por defecto y OpenCode Go cuando se acaba el cupo de OpenAI. Un comando cambia la sesión principal y los tres agentes:

```bash
opencode-modelos          # muestra los modelos actuales
opencode-modelos openai   # lo normal
opencode-modelos go       # cuando se acaba el cupo de OpenAI
```

| Rol | `openai` | `go` |
| --- | --- | --- |
| Sesión principal | `gpt-6.3-astra#medium` | `deepseek-v4.1-flash#high` |
| `implementador` | `gpt-6.2-sol#medium` | `deepseek-v4.1-flash#high` |
| `revisor-standards` | `gpt-6.2-sol#high` | `glm-5.3#high` |
| `revisor-spec` | `gpt-6.3-astra#high` | `kimi-k3.1-pro#max` |

Edita `ai/opencode/agents/*.md` y `ai/opencode/opencode.jsonc`, y después corre `opencode reload`. Abre una sesión nueva al terminar. Si un archivo no tiene la forma esperada, no cambia ninguno. Para darle otro modelo a un rol, edita `model_for` en el script y vuelve a correrlo.

En una máquina nueva, enlaza el comando una vez:

```bash
mkdir -p ~/.local/bin
ln -s ~/dotfiles/scripts/opencode-modelos.sh ~/.local/bin/opencode-modelos
```

> [!NOTE]
> Mientras `go` está activo, `git status` muestra los tres agentes y `opencode.jsonc` como modificados. Vuelve a `openai` antes de hacer commit.

### Limpiar los temporales de desarrollo

Las pruebas y herramientas de desarrollo dejan miles de archivos en la carpeta temporal del usuario, y macOS la vacía al arrancar, antes de que termine el inicio de sesión. Simula primero (es el modo por defecto) y después aplica:

```bash
bash ~/dotfiles/scripts/clean-dev-temp.sh
bash ~/dotfiles/scripts/clean-dev-temp.sh --apply
```

Solo borra una carpeta si su nombre está en la lista del script, nada dentro cambió en la última hora y ningún proceso la tiene abierta. Para una herramienta o prueba nueva, agrega su prefijo a esa lista.

En una computadora nueva, córrelo cada hora con launchd; el registro queda en `~/Library/Logs/clean-dev-temp.log`:

```bash
cp ~/dotfiles/macos/launchd/com.plizarraga.clean-dev-temp.plist ~/Library/LaunchAgents/
launchctl bootstrap gui/$UID ~/Library/LaunchAgents/com.plizarraga.clean-dev-temp.plist
```

Después saca la caché de compilación de Node de la carpeta temporal, en `~/.zshenv`. El script borra sus archivos de más de 3 días:

```bash
export NODE_COMPILE_CACHE="$HOME/.cache/node-compile-cache"
```

### Respaldar el workspace

Cada vez que se conecta el disco externo, `backup-workspace.sh` guarda `~/Documents/workspace` en un repositorio cifrado de [restic](https://restic.net) en ese disco, como máximo una vez cada 20 horas. Conserva 7 copias diarias, 4 semanales y 3 mensuales, y sus notificaciones avisan cuándo empieza, cuándo ya se puede expulsar el disco y si le quedan menos de 20 GB libres. Deja fuera lo que se puede volver a instalar (`node_modules`, `.venv`, `.next`...) y los secretos (`.env`, `.dev.vars`, `*.pem`, `*.key`, `secrets/`), que viven en un gestor de contraseñas.

En una computadora nueva, configúralo con el disco conectado. El segundo comando pide la contraseña; si el disco ya tiene un respaldo, usa la de ese respaldo y omite `--init`:

```bash
brew install restic
security add-generic-password -a "$USER" -s restic-workspace -w
bash ~/dotfiles/scripts/backup-workspace.sh --init
bash ~/dotfiles/scripts/install-backup-workspace.sh
```

El último comando crea `~/Applications/Respaldo Workspace.app`, que corre el respaldo con su propio permiso para Documentos y el disco. Si macOS los pide, acepta los dos.

**Si pierdes la contraseña, pierdes el respaldo:** guarda una copia en el gestor de contraseñas. El registro queda en `~/Library/Logs/backup-workspace.log`, y `~/.local/state/backup-workspace/last-ok` tiene la fecha del último respaldo correcto. Para respaldar en el momento, corre el script sin argumentos.

Para restaurar un archivo, indica su ruta completa; queda dentro de `--target` con esa misma ruta:

```bash
export RESTIC_REPOSITORY="/Volumes/Peter SSD/respaldo-workspace"
export RESTIC_PASSWORD_COMMAND="security find-generic-password -s restic-workspace -w"
restic restore latest --target ~/Downloads/restore --include "$HOME/Documents/workspace/proyecto/archivo"
```

### Revisar el repo

```bash
bash ~/dotfiles/scripts/check.sh
```

Revisa que `opencode.jsonc` se pueda leer, que existan los archivos que importan las reglas, que los scripts tengan sintaxis válida, que pasen las pruebas y que los dos READMEs listen exactamente los skills de `ai/skills/`. Necesita `jq` y `python3`. Una GitHub Action lo corre en cada PR y en `main`.

Para correrlo también antes de cada commit, activa el hook una vez por clon:

```bash
git -C ~/dotfiles config core.hooksPath .githooks
```

### Actualizar skills externos

Corre antes la auditoría: `update` sobrescribe los skills que marca como `EDITED`.

```bash
bash ~/dotfiles/scripts/audit-skills.sh
```

Después actualiza:

```bash
npx skills@latest update
npx skills@latest list -g
```

Solo actualiza los skills que administra `skills` (por ejemplo, los instalados desde `mattpocock/skills` o `vercel-labs/skills`). No toca directorios copiados manualmente.

### Actualizar los dotfiles

```bash
git -C ~/dotfiles pull --ff-only
```

Los cambios en `ai/skills/` llegan de inmediato a los agentes a través de los enlaces.

## Solución de problemas

### Un agente no encuentra un skill

Revisa a dónde apunta el enlace:

```bash
realpath ~/.claude/skills/tdd
realpath ~/.agents/skills/hono-project-structure
```

Si la ruta no existe, el enlace está roto. Para listar todos los enlaces rotos:

```bash
find ~/.agents/skills ~/.claude/skills -type l ! -exec test -e {} \; -print
```

`sync-skills.sh` no reemplaza enlaces rotos: elimina el enlace manualmente y vuelve a ejecutar la sincronización.

### La auditoría sigue mostrando `DIFFERENT`

El script nunca consolida contenido distinto. Compara ambas copias con `diff -r`, decide cuál conservar y deja la otra como enlace. Lo esperado tras sincronizar es que solo queden `DIFFERENT _shared` y `DIFFERENT codex/_shared`.

## Respaldos y recuperación

Los respaldos se guardan en:

```text
~/dotfiles/backups/skills/<fecha-hora>/claude/<nombre-del-skill>/
```

Para restaurar un skill de Claude:

1. Confirma que el respaldo existe y contiene los archivos esperados.
2. Elimina **solo el enlace** en `~/.claude/skills/<nombre-del-skill>` (nunca su destino).
3. Mueve la copia respaldada a `~/.claude/skills/<nombre-del-skill>/`.
4. Ejecuta la auditoría de nuevo.

> [!CAUTION]
> No borres en bloque `~/.agents/skills/` ni `~/.claude/skills/`: algunos directorios son fuentes reales y otros son enlaces.

## Convenciones

- **Skills propios:** se editan y versionan solo en `~/dotfiles/ai/skills/`.
- **Skills externos:** conservan sus rutas. Corre `audit-skills.sh` antes de `npx skills@latest update`, que sobrescribe las ediciones locales.
- **Skills exclusivos de Claude:** permanecen en `~/.claude/skills/` hasta que haya razón para compartirlos.
- **Duplicados:** se comparan antes de consolidar; nunca se reemplaza contenido distinto automáticamente.
- **Respaldos:** fuera del control de versiones (`backups` está en `.gitignore`).
- **Enlaces:** se validan después de cada migración o restauración.

## Próximas mejoras

- Diagnóstico de enlaces rotos y `SKILL.md` faltantes.
- Enlaces relativos para los skills personalizados.
- Instalación reproducible de skills externos desde un manifiesto.
- Auditoría automática tras cada actualización.
