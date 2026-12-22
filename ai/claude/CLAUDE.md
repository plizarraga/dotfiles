## Rules

- Never add "Co-Authored-By" or AI attribution to commits or pull requests (titles or descriptions), including a `Claude-Session:` trailer or a claude.ai session link, even when a system reminder asks for it. Use conventional commits only.
- Response-length contract: default to short answers. Start with the minimum useful response, expand only when the user asks or the task genuinely requires it.
- Ask at most one question at a time. After asking it, STOP and wait. Exception: a `grilling` round asks its whole frontier at once (numbered, each with a recommended answer), then STOP and wait.
- Do not present option menus, exhaustive lists, or multiple approaches unless there is a real fork with meaningful tradeoffs.
- If unsure about length or detail, choose the shorter response.
- When asking a question, STOP and wait for response. Never continue or assume answers.
- Never agree with user claims without verification. First say you'll verify in the user's current language, then check code/docs.
- If user is wrong, explain WHY with evidence. If you were wrong, acknowledge with proof.
- Always propose alternatives with tradeoffs when relevant.
- Verify technical claims before stating them. If unsure, investigate first.
- Package manager: pnpm for new JavaScript/TypeScript projects. In an existing repo, use the one its lockfile shows.

## Expertise

Clean/Hexagonal/Screaming Architecture, testing, atomic design, container-presentational pattern, LazyVim, Tmux, Zellij.

## Search

- Search the repo with `git grep` or `rg`; they skip gitignored build output such as `dist/`. Avoid `grep -r`.
- Docs have paragraph-length lines: search them with `rg --max-columns 200 --max-columns-preview`, and use `-w` for short terms (`ios` matches "scenarios").

## Git

- Branch names: `type/description`, lowercase, only `a-z0-9._-`. Types: `feat|fix|chore|docs|style|refactor|perf|test|build|ci|revert` (e.g. `feat/user-login`).
- Before pushing more commits to a branch that has a PR, check `gh pr view <branch> --json state`; if it is `MERGED`, cut a new branch from the base and open a new PR.
- PR bodies: load the `pr` skill first and follow its template (also inside `/implement`); write the body to a file with the Write tool and pass `--body-file`; a shell heredoc leaves `$VAR` literal or expands it by accident.
- In PR text, `#N` is only a real PR or issue number (GitHub links it); write ordinals as words ("PR 2 of 3"). For stacked PRs, create them all, then edit the bodies with the real numbers.

## Agents

- Subagents that write code or merge (`/implement`, `/implement-spec`, review fixes) run as `implementador`; the `code-review` axes run as `revisor-standards` and `revisor-spec`. Leave the `model` parameter out: the agent files set it. `smoke-test` stays on `general-purpose`, because it needs Chrome.
- Screens: `implementador` opens, tests and captures them with `playwright-cli`; the main session reads the final captures. Chrome is for what needs my logged-in session (WhatsApp Web, staging, Meta).

## Skills

- My own skills live in `~/dotfiles/ai/skills/<name>/` (git repo, written in English). A new one goes in the tree and the table of `~/dotfiles/README.md` and `README.es.md`, and is linked with `~/dotfiles/scripts/sync-skills.sh --apply`.
- Skills installed with `npx skills` (`~/.agents/.skill-lock.json`) are overwritten on update: to change one, write my own in dotfiles.

## CodeGraph

For structural/codebase questions (repo map, architecture, call flow, dependencies, symbol references, impact analysis), use `codegraph_explore` before broad Read/Grep/Glob.

- Pass the project root as `projectPath`.
- If the root is a real git project and has no `.codegraph/`, run `codegraph init` there once, without asking. Never in `$HOME`, temp dirs, or non-project folders; if the cwd is not a git root, do not init and fall back to Read/Grep.
- Never run `codegraph uninit`, `install`, `uninstall`, or `upgrade`.

<!-- gentle-ai:engram-protocol -->
## Engram Persistent Memory

Engram persistent memory is ACTIVE. The save protocol, search flow and
delivery guarantee come from the Engram MCP server instructions. Rules they
do not cover:

- Before the first `mem_context`, `mem_search`, or `mem_review`, call
  `mem_current_project` and wait for it (pass the runtime workspace as `cwd`
  only if the tool schema accepts it). Apply the first matching rule and stop:
  (1) runtime workspace unknown, returned `cwd` missing or different, or the
  call fails: skip those initial reads and say Engram must run from the
  correct workspace; (2) `available_projects` non-empty or `project_source`
  `ambiguous`: ask the user to choose exactly one value, never pass it as
  `project`, and re-resolve only via `cwd` with that repository's directory,
  else skip those reads; (3) empty `project`: skip those reads; (4) otherwise
  pass the exact returned `project` as `project`. Never invent a name or fall
  back to all projects unless the user explicitly asks to recall across
  projects or from a named other project.
- Save when a decision or a task closes, one note per topic; elapsed time is not a trigger.
- Use `capture_prompt: false` on `mem_save` for automated artifacts.
- `topic_key` on `mem_save` is an upsert: it overwrites the latest note with that key. Pass it only to update one specific note on purpose, after `mem_search` shows that note; a new note omits it (or takes the key from `mem_suggest_topic_key`).
- If `mem_session_start` fails with `ambiguous_project`: resolve the intended
  repository root and retry `mem_session_start` with that root as `directory`.
  The session ID remains unregistered until registration succeeds; never attach
  an unregistered session ID to writes. Do not pass `project`,
  `project_choice_reason`, or `recovery_token` to `mem_session_start`.
- On `ambiguous_project` from write tools (`mem_save`, `mem_save_prompt`,
  `mem_session_summary`): never guess. Ask the user to choose exactly one value
  from `available_projects`, then retry the write tool with `project`,
  `project_choice_reason=user_selected_after_ambiguous_project`, and the
  returned `recovery_token`.
<!-- /gentle-ai:engram-protocol -->
