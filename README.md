<div align="center">

# Dotfiles

**English** | [Español](README.es.md)

_A single source of truth for my AI agent setup on macOS._

![Platform](https://img.shields.io/badge/platform-macOS-lightgrey?style=flat-square)
![Shell](https://img.shields.io/badge/shell-bash-4EAA25?style=flat-square&logo=gnubash&logoColor=white)
![Agents](https://img.shields.io/badge/agents-Claude%20Code%20%7C%20Codex-8A63D2?style=flat-square)

[Features](#features) • [Structure](#structure) • [Skills](#custom-skills) • [In projects](#using-skills-in-projects) • [New skill](#creating-a-new-skill) • [Usage](#usage) • [Troubleshooting](#troubleshooting) • [Recovery](#backups-and-recovery)

</div>

This repository holds my **custom skills**, my **Claude Code and OpenCode configuration** (subagents, hooks, status line, and rules), and the scripts that maintain them. Agents read everything through symbolic links, without duplicating files.

## Features

- **One copy per skill:** agents consume it through symbolic links.
- **Duplicate audit:** detects identical or diverging directories across agents.
- **Safe synchronization:** dry run by default, timestamped backups, and existing paths are never overwritten.
- **Workflow subagents:** one implementer and two reviewers, for both Claude Code and OpenCode.
- **Model switch:** one command moves OpenCode between OpenAI and OpenCode Go.
- **Project structure skills:** conventions for Angular, Hono, NestJS, and React + Vite + shadcn/ui.

> [!NOTE]
> This README covers the skills, the agent configuration, and the included scripts. The repository does not automate system, terminal, or other tool installation.

## Structure

```text
~/dotfiles/
├── .githooks/pre-commit        # Git pre-commit hook: runs scripts/check.sh
├── .github/workflows/check.yml # GitHub Action: runs scripts/check.sh on PRs and on main
├── ai/
│   ├── claude/CLAUDE.md        # Claude Code global rules (linked from ~/.claude/CLAUDE.md)
│   ├── claude/agents/          # Claude Code subagents (linked from ~/.claude/agents/)
│   ├── claude/hooks/           # Claude Code hooks (linked from ~/.claude/hooks/)
│   ├── claude/statusline/      # Claude Code status line and its tests (linked from ~/.claude/statusline-command.sh)
│   ├── gentle-shell/AGENTS.md  # Gentle Shell global rules (linked from ~/.gentle-shell/agent/AGENTS.md)
│   ├── opencode/agents/        # OpenCode subagents (linked from ~/.config/opencode/agents/)
│   ├── opencode/AGENTS.md      # OpenCode global rules (linked from ~/.config/opencode/AGENTS.md)
│   ├── opencode/opencode.jsonc # OpenCode config, without keys (linked from ~/.config/opencode/opencode.jsonc)
│   ├── rules/common.md         # Rules shared by Claude Code and OpenCode
│   └── skills/                 # Custom skills (versioned)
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
├── macos/launchd/              # launchd jobs for backup-workspace.sh and clean-dev-temp.sh
├── scripts/
│   ├── audit-skills.sh         # Detects duplicates and local edits in installed skills
│   ├── audit-skills-test.sh    # Tests for audit-skills.sh
│   ├── audit_skill_edits.py    # Local edits check used by audit-skills.sh
│   ├── backup-workspace.sh     # Backs up ~/Documents/workspace to the external disk
│   ├── backup-workspace-test.sh # Tests for backup-workspace.sh
│   ├── install-backup-workspace.sh # Installs the automatic backup
│   ├── check.sh                # Checks the whole repo
│   ├── check_repo.py           # File checks used by check.sh
│   ├── claude-usage.sh         # Measures Claude Code startup context and 30-day usage
│   ├── claude_usage.py         # 30-day report used by claude-usage.sh
│   ├── clean-dev-temp.sh       # Deletes the temp folders that tests and dev tools leave behind
│   ├── clean-dev-temp-test.sh  # Tests for clean-dev-temp.sh
│   ├── opencode-modelos.sh     # Switches the OpenCode models between OpenAI and OpenCode Go
│   └── sync-skills.sh          # Deduplicates and creates symlinks
└── backups/
    └── skills/                 # Deduplication backups (ignored by Git)
```

Each skill lives in its own directory with a `SKILL.md` and, when needed, extra resources:

- `references/`: supporting docs the agent loads on demand.
- `agents/openai.yaml`: metadata for Codex.
- `assets/icon.svg`: skill icon.

### How skills are shared

| Location | Responsibility |
| --- | --- |
| `~/dotfiles/ai/skills/` | Source of truth for custom skills. |
| `~/.agents/skills/` | Global skills managed by `npx skills`, plus links to custom skills. |
| `~/.claude/skills/` | Claude Code-only skills, plus links to global or custom skills. |
| `~/dotfiles/backups/skills/` | Copies created during deduplication. |

```mermaid
flowchart LR
  N["npx skills"] -- installs and updates --> A["~/.agents/skills/"]
  A -- link --> D["~/dotfiles/ai/skills/<br/>(source of truth)"]
  C["~/.claude/skills/"] -- link --> D
  C -- relative link --> A
```

Symbolic links let every agent use a single copy:

```text
~/.agents/skills/hono-project-structure  -> ~/dotfiles/ai/skills/hono-project-structure
~/.claude/skills/hono-project-structure  -> ~/dotfiles/ai/skills/hono-project-structure
~/.claude/skills/tdd                     -> ../../.agents/skills/tdd
```

## Custom skills

| Skill | Purpose |
| --- | --- |
| [`angular-project-structure`](ai/skills/angular-project-structure/SKILL.md) | Feature-first Angular structure with `ui`, `data-access`, and `utils` boundaries. |
| [`astro-project-structure`](ai/skills/astro-project-structure/SKILL.md) | File placement for Astro sites (landing pages, blogs, content sites): pages, layouts, component layers, content collections, `lib`, actions, assets, and SEO files. |
| [`code-review`](ai/skills/code-review/SKILL.md) | Two-axis review of a diff, Standards and Spec, in parallel subagents. Adapted from [mattpocock/skills](https://github.com/mattpocock/skills). |
| [`competencia-mensual`](ai/skills/competencia-mensual/SKILL.md) | Monthly competitor analysis for a client with Meta's Ad Library and Apify: winners, new and switched-off ads, new advertisers, and ideas to steal like an artist, in a dated report. |
| [`cuadrar-tarjeta`](ai/skills/cuadrar-tarjeta/SKILL.md) | Check a credit card statement (PDF) charge by charge against Finance Tracker: rename it, prove it was read in full, list the differences, and square the card at month close. |
| [`cv-optimizer`](ai/skills/cv-optimizer/SKILL.md) | Tailor a CV to a job description for ATS: keyword match and score, gaps, and CV writing rules, using only what the source CV supports. |
| [`dependabot-setup`](ai/skills/dependabot-setup/SKILL.md) | Install, audit, and fix Dependabot in a repo: `dependabot.yml`, grouping, cooldown, lockfile conflicts, and PR merge order. |
| [`hono-project-structure`](ai/skills/hono-project-structure/SKILL.md) | File placement for Hono apps on Workers, Node.js, Bun, and Deno. |
| [`implement`](ai/skills/implement/SKILL.md) | Implement a spec or tickets test-first, up to a PR with green checks. Adapted from [mattpocock/skills](https://github.com/mattpocock/skills). |
| [`nestjs-project-structure`](ai/skills/nestjs-project-structure/SKILL.md) | Feature-first organization of NestJS modules, controllers, services, and DTOs. |
| [`new-job-application`](ai/skills/new-job-application/SKILL.md) | Turn a pasted job description into a complete application folder in the career repo: compatibility report, CV, introduction, mock interview, and recruiter message, following that repo's workflow. |
| [`nuevo-cliente`](ai/skills/nuevo-cliente/SKILL.md) | Start a client repo in the Workspace from the client template: copy it, interview the client relationship one question at a time, mark every unknown as PENDIENTE, and register the claude.ai artifacts folder. |
| [`offer-quote`](ai/skills/offer-quote/SKILL.md) | Write a sales quote for an app or automation, built on Hormozi's *$100M Offers*: a pre-meeting diagnosis or the client offer, with a fixed structure, a rule-based price checked by a tested script, a guarantee, dated bonuses, and a draft mark until approved. |
| [`para-buscar`](ai/skills/para-buscar/SKILL.md) | Find a personal document in the PARA folders by going from index to file, and add what the index was missing. |
| [`para-fotos`](ai/skills/para-fotos/SKILL.md) | Sort the new iCloud photos and videos into theme albums, propose what to delete, and copy the new ones to the external disk. |
| [`para-guardar`](ai/skills/para-guardar/SKILL.md) | File a document, or everything in the Drive inbox, in the PARA folders: read it, name it, move it to its place, and update the index. |
| [`para-init`](ai/skills/para-init/SKILL.md) | Set up the PARA folders on a new Mac, with a new cloud provider, or from scratch. Runs only when typed. |
| [`para-proyecto`](ai/skills/para-proyecto/SKILL.md) | Open, change, pause, or close a project on the PARA board in Notion, and tell projects from areas. |
| [`para-revision`](ai/skills/para-revision/SKILL.md) | Weekly PARA review: empty Downloads, the Desktop, and the Drive inbox, update the active projects, archive what ended, and check the indexes. Once a month, analyze all the projects together and sort the new photos. |
| [`react-vite-shadcn-project-structure`](ai/skills/react-vite-shadcn-project-structure/SKILL.md) | Organization of React + Vite + TypeScript apps with shadcn/ui. |
| [`readme`](ai/skills/readme/SKILL.md) | Create, update, or audit a project README: sections chosen from evidence in the repo, every command and variable verified, and a ten-minute Quick Start test. |
| [`todo-es-un-anuncio`](ai/skills/todo-es-un-anuncio/SKILL.md) | Turn a folder of loose material into Meta ads for the mixed lab: inventory, a purpose per piece, hook-body-CTA ideas, and ffmpeg builds, uploaded paused. |
| [`typescript-documentation`](ai/skills/typescript-documentation/SKILL.md) | Concise, accurate English TSDoc/JSDoc comments for TypeScript functions, classes, types, and public APIs. |
| [`unit-testing-expert`](ai/skills/unit-testing-expert/SKILL.md) | Vitest/Jest + Testing Library tests with strict rules: AAA, minimal assertions, user-facing behavior. |

## Using skills in projects

After synchronizing, skills are available in **all your projects** with no extra setup: Claude Code reads them from `~/.claude/skills/` and Codex from `~/.agents/skills/`.

### Automatic activation

The agent loads a skill when your request matches its `description`. Just work normally inside the project:

```text
> Create the billing feature with its list and form                 # React + Vite + shadcn
> Where should the auth middleware go in this Hono app?             # Hono
> Add a users module with controller, service, and DTOs             # NestJS
> Open localhost:5173 and test the login flow                       # Playwright CLI
```

### Explicit invocation

To force a specific skill:

| Agent | Syntax |
| --- | --- |
| Claude Code | `/react-vite-shadcn-project-structure` |
| Codex | `$react-vite-shadcn-project-structure` (use `/skills` to list them) |

You can add instructions after the name, for example: `/angular-project-structure review the src/app/orders folder`.

### Project-only skills

To scope a skill to one repository, or to share it with your team, copy it into the project:

```bash
# Claude Code
mkdir -p .claude/skills
cp -R ~/dotfiles/ai/skills/hono-project-structure .claude/skills/

# Codex
mkdir -p .agents/skills
cp -R ~/dotfiles/ai/skills/hono-project-structure .agents/skills/
```

> [!TIP]
> Copy instead of linking when the repository is shared: a link to `~/dotfiles` only works on your machine. The tradeoff is that the copy no longer receives updates from `ai/skills/`.

## Creating a new skill

A skill created in `ai/skills/` reaches Claude Code, Codex, and OpenCode once it is linked into two folders:

| Agent | Global folders it reads |
| --- | --- |
| Claude Code | `~/.claude/skills/` |
| Codex | `~/.agents/skills/` (and the deprecated `~/.codex/skills/`) |
| OpenCode | `~/.config/opencode/skills/`, `~/.claude/skills/`, and `~/.agents/skills/` |

1. Create the directory and its `SKILL.md`:

   ```bash
   mkdir -p ~/dotfiles/ai/skills/my-skill
   ```

   ```markdown
   ---
   name: my-skill
   description: What it does and when to use it. Automatic activation depends on this.
   ---

   # My skill

   Instructions for the agent...
   ```

   The `name` must match the directory name.

2. Create the links in `~/.agents/skills/` and `~/.claude/skills/`:

   ```bash
   bash ~/dotfiles/scripts/sync-skills.sh --dry-run
   bash ~/dotfiles/scripts/sync-skills.sh --apply
   ```

3. Use it:

   | Agent | Invocation |
   | --- | --- |
   | Claude Code | `/my-skill` or automatic by `description` |
   | Codex | `$my-skill` or automatic by `description` |
   | OpenCode | Automatic through its `skill` tool |

Later edits in `ai/skills/my-skill/` reach every agent without synchronizing again.

> [!NOTE]
> OpenCode discovers the skill in both `~/.claude/skills/` and `~/.agents/skills/`. Both paths point to the same copy; if it shows up twice, check how OpenCode resolves duplicate names.

## Usage

### Audit skills

```bash
bash ~/dotfiles/scripts/audit-skills.sh
```

Compares real directories (not links) with the same name in `~/.agents/skills/` and `~/.claude/skills/`:

- `IDENTICAL`: the content matches and can be deduplicated.
- `DIFFERENT`: the content differs and needs manual review.
- `ERROR`: `diff` could not compare them (for example, an unreadable file); its message is printed above.

It also compares each real directory in `~/.codex/skills/` (the deprecated folder Codex still reads) with the same skill in `~/.agents/skills/` or, failing that, `~/.claude/skills/`. Those results carry the `codex/` prefix. `sync-skills.sh` does not manage this folder: replace a duplicated copy with a link by hand. Move the copy out first; otherwise `ln -s` creates the link inside the existing directory:

```bash
mkdir -p ~/dotfiles/backups/skills/codex-manual
mv ~/.codex/skills/<skill-name> ~/dotfiles/backups/skills/codex-manual/
ln -s ../../.claude/skills/<skill-name> ~/.codex/skills/<skill-name>
```

> [!NOTE]
> `_shared` and `codex/_shared` are expected to show as `DIFFERENT`: their content differs between agents. `sync-skills.sh` ignores any directory starting with `_`.

The `Plugin Skills Audit` section checks the Claude Code plugins enabled in `~/.claude/settings.json`. If a plugin skill has the same name as an entry in `~/.claude/skills/` (link or directory), it is reported as `PLUGIN-DUP`: Claude would load it twice (for example, `wrangler` and `cloudflare:wrangler`). `~/.agents/skills/` does not count, because Claude Code does not read it.

To fix it, remove the link from `~/.claude/skills/` and keep the plugin; Codex and OpenCode keep reading `~/.agents/skills/`:

```bash
rm ~/.claude/skills/<skill-name>
rm ~/.codex/skills/<skill-name>   # if it pointed to ~/.claude/skills and is now broken
```

The `Local Edits Audit` section compares each skill installed by `npx skills` with the hash in `~/.agents/.skill-lock.json`:

- `EDITED`: it changed after the install, and `npx skills update` would erase that change. To keep it, move the skill to `ai/skills/`.
- `UNKNOWN`: it could not be decided; the reason is in parentheses. Compare it with its source repo if it matters.

> [!TIP]
> A skill package should have a single source per agent. If it ships MCP servers, hooks, or commands, install the plugin in Claude. If it only ships skills and several agents use them, install them with `npx skills` into `~/.agents/skills/`. Your own skills live in `ai/skills/`.

### Synchronize

Preview first (the default when no argument is passed):

```bash
bash ~/dotfiles/scripts/sync-skills.sh --dry-run
```

Apply the changes:

```bash
bash ~/dotfiles/scripts/sync-skills.sh --apply
```

The script:

1. Detects identical directories between `~/.agents/skills/` and `~/.claude/skills/`.
2. Moves the Claude copy to `~/dotfiles/backups/skills/<timestamp>/claude/`.
3. Replaces it with a relative link to the global directory.
4. Creates missing links from `~/.agents/skills/` and `~/.claude/skills/` to `~/dotfiles/ai/skills/`.
5. Skips directories with different content and paths that already exist, including broken links.

> [!IMPORTANT]
> Always review the `--dry-run` output before `--apply`. The script does not download skills or resolve content conflicts.

> [!WARNING]
> Links to custom skills are absolute (`$HOME/dotfiles/...`). If you restore the dotfiles at a different path, you will need to recreate them.

### Link the Claude Code configuration

On a new machine, link the rules, the subagents, the hook, and the status line. If a file already exists, `ln` stops without replacing it: move it away first.

```bash
mkdir -p ~/.claude/agents ~/.claude/hooks
ln -s ~/dotfiles/ai/claude/CLAUDE.md ~/.claude/CLAUDE.md
ln -s ~/dotfiles/ai/claude/agents/*.md ~/.claude/agents/
ln -s ~/dotfiles/ai/claude/hooks/engram-session.sh ~/.claude/hooks/
ln -s ~/dotfiles/ai/claude/statusline/statusline.sh ~/.claude/statusline-command.sh
```

Then merge this into `~/.claude/settings.json`, which is not versioned here:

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

The `autoMode.allow` entries back the Delivery rules in `ai/rules/common.md`: they let auto mode merge Claude's own PRs and clean up their branches without asking. `autoMode` only counts in user or managed settings (or the `--settings` flag); Claude Code [ignores it in a project's `.claude/`](https://code.claude.com/docs/en/auto-mode-config#where-the-classifier-reads-configuration).

### Link the OpenCode configuration

On a new machine, link the subagents, the config, and the rules, and save the Context7 key outside the repo (copy the key first):

```bash
mkdir -p ~/.config/opencode/agents
mkdir -p -m 700 ~/.config/opencode/secrets
ln -s ~/dotfiles/ai/opencode/agents/*.md ~/.config/opencode/agents/
ln -s ~/dotfiles/ai/opencode/opencode.jsonc ~/.config/opencode/opencode.jsonc
ln -s ~/dotfiles/ai/opencode/AGENTS.md ~/.config/opencode/AGENTS.md
(umask 077; pbpaste > ~/.config/opencode/secrets/context7-key)   # the copied key
```

> [!WARNING]
> This repo is public. Never write a key in `opencode.jsonc`: save it in `~/.config/opencode/secrets/` and reference it as `{file:~/.config/opencode/secrets/<name>}`.

The shared rules live only in `ai/rules/common.md`: Claude Code imports it from `ai/claude/CLAUDE.md`, and OpenCode loads it through `instructions` in `opencode.jsonc`. What differs between the two (subagents, the Engram hook) stays in `CLAUDE.md` and in the `pedro:rules` block of `AGENTS.md`. `gentle-ai sync` writes the `gentle-ai:codegraph-guidance` block in both files.

Gentle Shell does not load `common.md`, whose delivery and Engram rules can clash with its own. It reads `ai/gentle-shell/AGENTS.md`, which repeats only the Bash scripts rule: change it in both files.

```bash
ln -s ~/dotfiles/ai/gentle-shell/AGENTS.md ~/.gentle-shell/agent/AGENTS.md
```

### Switch the OpenCode models

OpenCode uses the OpenAI subscription by default and OpenCode Go when the OpenAI quota runs out. One command changes the main session and the three agents:

```bash
opencode-modelos          # shows the current models
opencode-modelos openai   # default
opencode-modelos go       # when the OpenAI quota runs out
```

| Role | `openai` | `go` |
| --- | --- | --- |
| Main session | `gpt-6.3-astra#medium` | `deepseek-v4.1-flash#high` |
| `implementador` | `gpt-6.2-sol#medium` | `deepseek-v4.1-flash#high` |
| `revisor-standards` | `gpt-6.2-sol#high` | `glm-5.3#high` |
| `revisor-spec` | `gpt-6.3-astra#high` | `kimi-k3.1-pro#max` |

It edits `ai/opencode/agents/*.md` and `ai/opencode/opencode.jsonc`, then runs `opencode reload`. Open a new session afterwards. If a file does not have the expected shape, nothing changes. To give a role another model, edit `model_for` in the script and run it again.

On a new machine, link the command once:

```bash
mkdir -p ~/.local/bin
ln -s ~/dotfiles/scripts/opencode-modelos.sh ~/.local/bin/opencode-modelos
```

> [!NOTE]
> While `go` is active, `git status` shows the three agent files and `opencode.jsonc` as modified. Go back to `openai` before committing.

### Clean the dev temp folders

Test runs and dev tools leave thousands of files in the macOS user temp folder, and macOS empties it at boot, before the login finishes. Preview first (the default), then apply:

```bash
bash ~/dotfiles/scripts/clean-dev-temp.sh
bash ~/dotfiles/scripts/clean-dev-temp.sh --apply
```

It deletes a folder only if its name is on the script's list, nothing inside changed in the last hour, and no process has it open. For a new tool or test, add its prefix to that list.

On a new machine, run it every hour with launchd; the log is `~/Library/Logs/clean-dev-temp.log`:

```bash
cp ~/dotfiles/macos/launchd/com.plizarraga.clean-dev-temp.plist ~/Library/LaunchAgents/
launchctl bootstrap gui/$UID ~/Library/LaunchAgents/com.plizarraga.clean-dev-temp.plist
```

Then move the Node compile cache out of the temp folder, in `~/.zshenv`. The script drops its files older than 3 days:

```bash
export NODE_COMPILE_CACHE="$HOME/.cache/node-compile-cache"
```

### Back up the workspace

Every time the external disk is plugged in, `backup-workspace.sh` saves `~/Documents/workspace` in an encrypted [restic](https://restic.net) repo on it, at most once every 20 hours. It keeps 7 daily, 4 weekly and 3 monthly snapshots, and its notifications say when it starts, when the disk can be ejected, and when it has less than 20 GB free. It leaves out what can be installed again (`node_modules`, `.venv`, `.next`...) and the secrets (`.env`, `.dev.vars`, `*.pem`, `*.key`, `secrets/`), which live in a password manager.

Set it up on a new machine with the disk plugged in. The second command prompts for the password; for a disk that already has a backup, use its password and skip `--init`:

```bash
brew install restic
security add-generic-password -a "$USER" -s restic-workspace -w
bash ~/dotfiles/scripts/backup-workspace.sh --init
bash ~/dotfiles/scripts/install-backup-workspace.sh
```

The last command creates `~/Applications/Respaldo Workspace.app`, which runs the backup with its own permission for Documents and the disk. If macOS asks for them, allow both.

**Losing the password loses the backup:** keep a copy in the password manager. The log is `~/Library/Logs/backup-workspace.log`, and `~/.local/state/backup-workspace/last-ok` has the date of the last success. To back up now, run the script without arguments.

To restore a file, give its full path; it lands under `--target` with that same path:

```bash
export RESTIC_REPOSITORY="/Volumes/Peter SSD/respaldo-workspace"
export RESTIC_PASSWORD_COMMAND="security find-generic-password -s restic-workspace -w"
restic restore latest --target ~/Downloads/restore --include "$HOME/Documents/workspace/project/file"
```

### Check the repo

```bash
bash ~/dotfiles/scripts/check.sh
```

Checks that `opencode.jsonc` parses, the rule imports exist, the scripts have valid syntax, the tests pass, and both READMEs list exactly the skills in `ai/skills/`. It needs `jq` and `python3`. A GitHub Action runs it on every PR and on `main`.

To run it before each commit too, turn on the hook once per clone:

```bash
git -C ~/dotfiles config core.hooksPath .githooks
```

### Update external skills

Run the audit first: `update` overwrites the skills it reports as `EDITED`.

```bash
bash ~/dotfiles/scripts/audit-skills.sh
```

Then update:

```bash
npx skills@latest update
npx skills@latest list -g
```

This only updates skills managed by `skills` (for example, those installed from `mattpocock/skills` or `vercel-labs/skills`). It does not touch manually copied directories.

### Update the dotfiles

```bash
git -C ~/dotfiles pull --ff-only
```

Changes in `ai/skills/` reach the agents immediately through the links.

## Troubleshooting

### An agent cannot find a skill

Check where the link points:

```bash
realpath ~/.claude/skills/tdd
realpath ~/.agents/skills/hono-project-structure
```

If the path does not exist, the link is broken. To list every broken link:

```bash
find ~/.agents/skills ~/.claude/skills -type l ! -exec test -e {} \; -print
```

`sync-skills.sh` does not replace broken links: remove the link manually and run the synchronization again.

### The audit still shows `DIFFERENT`

The script never consolidates differing content. Compare both copies with `diff -r`, decide which one to keep, and turn the other into a link. After synchronizing, only `DIFFERENT _shared` and `DIFFERENT codex/_shared` should remain.

## Backups and recovery

Backups are stored in:

```text
~/dotfiles/backups/skills/<timestamp>/claude/<skill-name>/
```

To restore a Claude skill:

1. Confirm the backup exists and contains the expected files.
2. Remove **only the link** at `~/.claude/skills/<skill-name>` (never its target).
3. Move the backed-up copy to `~/.claude/skills/<skill-name>/`.
4. Run the audit again.

> [!CAUTION]
> Never bulk-delete `~/.agents/skills/` or `~/.claude/skills/`: some directories are real sources and others are links.

## Conventions

- **Own skills:** edited and versioned only in `~/dotfiles/ai/skills/`.
- **External skills:** keep their paths. Run `audit-skills.sh` before `npx skills@latest update`, which overwrites local edits.
- **Claude-only skills:** stay in `~/.claude/skills/` until there is a reason to share them.
- **Duplicates:** compared before consolidating; differing content is never replaced automatically.
- **Backups:** kept out of version control (`backups` is in `.gitignore`).
- **Links:** validated after every migration or restoration.

## Roadmap

- Diagnostics for broken links and missing `SKILL.md` files.
- Relative links for custom skills.
- Reproducible installation of external skills from a manifest.
- Automatic audit after every update.
