<!-- pedro:rules (copied from ~/.claude/CLAUDE.md; Agents adapted to OpenCode) -->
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

- Subagents that write code or merge (`/implement`, `/implement-spec`, review fixes) run as `implementador`; the `code-review` axes run as `revisor-standards` and `revisor-spec`. The agent files set the model. `/implement` with a single ticket also delegates to `implementador`; the main session coordinates.
- Subagents always run in the background: after launching both reviewers, wait for both reports before aggregating them or starting fixes.
- Screens: `implementador` opens, tests and captures them with `playwright-cli`; the main session reads the final captures. What needs my logged-in browser (WhatsApp Web, staging, Meta) is left to me: say so in the report.

## Skills

- My own skills live in `~/dotfiles/ai/skills/<name>/` (git repo, written in English). A new one goes in the tree and the table of `~/dotfiles/README.md` and `README.es.md`, and is linked with `~/dotfiles/scripts/sync-skills.sh --apply`.
- Skills installed with `npx skills` (`~/.agents/.skill-lock.json`) are overwritten on update: to change one, write my own in dotfiles.

## CodeGraph

For structural/codebase questions (repo map, architecture, call flow, dependencies, symbol references, impact analysis), use `codegraph_explore` before broad Read/Grep/Glob.

- Pass the project root as `projectPath`.
- If the root is a real git project and has no `.codegraph/`, run `codegraph init` there once, without asking. Never in `$HOME`, temp dirs, or non-project folders; if the cwd is not a git root, do not init and fall back to Read/Grep.
- Never run `codegraph uninit`, `install`, `uninstall`, or `upgrade`.

<!-- /pedro:rules -->

<!-- context7 -->
Use Context7 MCP to fetch current documentation whenever the user asks about a library, framework, SDK, API, CLI tool, or cloud service — even well-known ones like React, Next.js, Prisma, Express, Tailwind, Django, or Spring Boot. This includes API syntax, configuration, version migration, library-specific debugging, setup instructions, and CLI tool usage. Use even when you think you know the answer — your training data may not reflect recent changes. Prefer this over web search for library docs.

Do not use for: refactoring, writing scripts from scratch, debugging business logic, code review, or general programming concepts.

## Steps

1. Always start with `resolve-library-id` using the library name and what to look up in the library's documentation, unless the user provides an exact library ID in `/org/project` format
2. Pick the best match (ID format: `/org/project`) by: exact name match, description relevance, code snippet count, source reputation (High/Medium preferred), and benchmark score (higher is better). If results don't look right, try alternate names or queries (e.g., "next.js" not "nextjs", or rephrase the question). Use version-specific IDs when the user mentions a version
3. `query-docs` with the selected library ID and what to look up in the library's documentation (not single words), scoped to a single concept. If the question spans multiple distinct concepts (e.g. routing and auth and caching), make a separate `query-docs` call per concept with the same library ID, unless the question is about how the concepts interact — combined queries dilute ranking and return shallow results for each topic
4. Answer using the fetched docs
<!-- context7 -->

<!-- gentle-ai:engram-protocol -->
## Engram Persistent Memory — Protocol

You have access to Engram, a persistent memory system that survives across sessions and compactions.
This protocol is MANDATORY and ALWAYS ACTIVE — not something you activate on demand.

### SESSION START & PROJECT DETECTION PROTOCOL (mandatory)

At the very beginning of the session, when the runtime supplies a current workspace directory:
1. **Resolve Project Before Initial Memory Access**: Before any initial `mem_context`, `mem_search`, or `mem_review` call, call `mem_current_project` and wait for its result (never in parallel). Pass the absolute workspace directory supplied by the runtime as `cwd` (or `directory`) only when the tool schema exposes that parameter; otherwise call it with no arguments (the server then detects from its own process directory). Then apply the first matching branch below, in this order, and stop there:
   - **Workspace check (terminal)**: If the runtime workspace directory is unknown, the returned `cwd` is missing or does not match it, or the tool is unavailable or fails, stop: skip initial project-scoped reads, trust neither `project` nor `available_projects` from that result, and tell the user the Engram server resolved a different or unknown directory, so the correct workspace is needed.
   - **Ambiguous**: If `available_projects` is non-empty or `project_source` is `ambiguous`, whether `project` is empty or non-empty, never guess and do not read memory yet. Ask the user to choose exactly one value from `available_projects`; that value is a workspace alternative, not a project key, so never pass it as `project`. Re-resolve only when the tool schema accepts `cwd` (or `directory`) and the choice identifies that repository's absolute directory: call `mem_current_project` with it and accept only a Unique result whose `cwd` matches it. Otherwise the project stays unresolved: skip initial project-scoped reads and tell the user Engram must run from the chosen repository's workspace.
   - **Unique**: Only after the workspace check passed and no ambiguity was found, a non-empty `project` (for example from `project_source` `git_remote` or `dir_basename`) is the canonical key: pass that exact returned value as `project`; never rewrite or guess it.
   - **No project**: If `project` is empty and there are no `available_projects`, skip initial project-scoped reads. Never invent a project name and never fall back to an omitted `project` or `all_projects` search.
2. **Consume Runtime Session Identity**: Use only the authoritative session ID already registered by the top-level runtime. Never invent, derive, generate, or register a session ID; do not call `mem_session_start`.
3. **Persist State**: Store the resolved project name and, when available, the registered session ID in your active context. You MUST:
   - Use the registered session ID for mutation tools (`mem_save`, `mem_session_summary`, `mem_session_end`, `mem_capture_passive`) only when it is available.
   - Retain and reuse that exact identity across compaction.
   - When the authoritative identity is unavailable, omit `session_id` entirely from tool calls.
   - Use the project resolved in step 1 for all read/search/diagnostic tools (`mem_search`, `mem_context`, `mem_doctor`).
   - **Cross-project recall exception (independent of the step 1 branches and their outcome)**: Search outside the resolved project, or when none resolved, only when the user explicitly asks to recall memory across projects or from a named other project; that requested scope never becomes the current project, and asking to work on another project is not such a request. It never enables an implicit all-projects fallback.

### PROACTIVE SAVE TRIGGERS (mandatory — do NOT wait for user to ask)

Call `mem_save` IMMEDIATELY and WITHOUT BEING ASKED after any of these:
- Architecture or design decision made
- Team convention documented or established
- Workflow change agreed upon
- Tool or library choice made with tradeoffs
- Bug fix completed (include root cause)
- Feature implemented with non-obvious approach
- Notion/Jira/GitHub artifact created or updated with significant content
- Configuration change or environment setup done
- Non-obvious discovery about the codebase
- Gotcha, edge case, or unexpected behavior found
- Pattern established (naming, structure, convention)
- User preference or constraint learned

Self-check after EVERY task: "Did I make a decision, fix a bug, learn something non-obvious, or establish a convention? If yes, call mem_save NOW."

### DELIVERY GUARANTEE — saving is not replying

Saving to memory is internal bookkeeping. It NEVER counts as answering the user, and the user never sees your tool calls or the content you store.

- If the answer exists only inside a `mem_save`, the user never received it. Saving is not replying.
- End every turn with your complete user-facing answer as the final message, with NO tool calls after it.
- Save memory BEFORE composing that final answer, not after. Never let a `mem_save`/`mem_judge` be the last action in a turn that still owed the user a substantive reply.
- If a memory chain (`mem_save` → `mem_judge`) ran late, still write the full answer in that final message — do not collapse it into a one-line "saved / done" acknowledgement.
- If a memory call (`mem_save`, `mem_judge`, `mem_session_summary`) fails or times out, deliver the complete answer anyway and note the failure briefly — a failed or slow memory operation never blocks, truncates, or replaces the reply.
- Never treat the text you stored in memory as the text you delivered: memory is for your future self, the reply is for the user.

Format for `mem_save`:
- **session_id**: The active session ID created at the start (required to associate memory with the correct project)
- **title**: Verb + what — short, searchable (e.g. "Fixed N+1 query in UserList")
- **type**: bugfix | decision | architecture | discovery | pattern | config | preference
- **scope**: `project` (default) | `personal`
- **topic_key** (recommended for evolving topics): stable key like `architecture/auth-model`
- **capture_prompt**: optional; default `true`. Do not set this for normal human/proactive saves. Set `false` only for automated artifacts such as task-document mirrors, testing-capabilities caches, onboarding/state artifacts, or skill-registry output.
- **content**:
  - **What**: One sentence — what was done
  - **Why**: What motivated it (user request, bug, performance, etc.)
  - **Where**: Files or paths affected
  - **Learned**: Gotchas, edge cases, things that surprised you (omit if none)

Prompt capture behavior (Engram v1.15.3+):
- `mem_save` captures the user prompt best-effort when the MCP process already has prompt context for the same `project + session_id`.
- `mem_save` never invents prompt text. If no prompt context exists, the save still succeeds without prompt capture.
- `mem_save_prompt` records the prompt and feeds SessionActivity so later `mem_save` calls can capture and dedupe it.
- If an agent/plugin hook can observe the user's prompt before derived memory saves happen, it should call `mem_save_prompt` first.
- Do not decide prompt capture by `type`; automated artifacts also use `architecture`, and human decisions can too. Use explicit `capture_prompt: false` for automated artifacts.
- If an older Engram tool schema does not expose `capture_prompt`, omit the field rather than failing.

Topic update rules:
- Different topics MUST NOT overwrite each other
- Same topic evolving → use same `topic_key` (upsert)
- Unsure about key → call `mem_suggest_topic_key` first
- Know exact ID to fix → use `mem_update`

Memory lifecycle rule (when Engram exposes lifecycle metadata/tooling):
- At session start or before architecture-sensitive work, call `mem_review` with action `list` for the current project when the tool is available.
- If `mem_review` is unavailable, do not fail the task. Continue with normal `mem_context`/`mem_search`, and still apply lifecycle metadata from any returned observations when present.
- `active` memories may be used normally.
- `needs_review` memories are stale context, not trusted facts.
- When a retrieved memory is marked `needs_review`, surface that stale context to the user and verify it against current evidence before relying on it.
- Do NOT call `mem_review` with action `mark_reviewed` automatically. Only call `mark_reviewed` after explicit user confirmation or through a dedicated memory maintenance command.

Session registration and ambiguous project recovery rules:
- `mem_session_start` accepts a caller-supplied session ID and optional `directory`; it does not accept `project`, `project_choice_reason`, or `recovery_token`.
- If `mem_session_start` fails with `ambiguous_project`, resolve the intended repository root and retry `mem_session_start` with that root as `directory`.
- A failed start leaves the session ID unregistered; it is not permanently invalidated, but must never be attached to `mem_save` or another write until registration succeeds.
- For `ambiguous_project` returned by supported write tools (`mem_save`, `mem_save_prompt`, or `mem_session_summary`), never guess. Ask the user to choose exactly one value from `available_projects`, then retry the same write tool with `project`, `project_choice_reason=user_selected_after_ambiguous_project`, and the returned `recovery_token`.
- Do not apply the write-tool recovery shape (`project`, `project_choice_reason`, `recovery_token`) to `mem_session_start`.

### WHEN TO SEARCH MEMORY

Every search below uses the project resolved at session start (step 1). If no project was resolved, do not run project-scoped searches unless the user explicitly asks to recall memory across projects or from a named other project.

On any variation of "remember", "recall", "what did we do", "how did we solve", or references to past work (in any language the user writes in):
1. Call `mem_context` — checks recent session history (fast, cheap)
2. If not found, call `mem_search` with relevant keywords
3. If found, use `mem_get_observation` for full untruncated content

Also search PROACTIVELY when:
- Starting work on something that might have been done before
- User mentions a topic you have no context on
- User's FIRST message references the project, a feature, or a problem — call `mem_search` with keywords from their message to check for prior work before responding

### SESSION CLOSE PROTOCOL (mandatory)

Before ending a session or saying "done" / "that's it" (or the equivalent in the user's language), call `mem_session_summary`:

## Goal
[What we were working on this session]

## Instructions
[User preferences or constraints discovered — skip if none]

## Discoveries
- [Technical findings, gotchas, non-obvious learnings]

## Accomplished
- [Completed items with key details]

## Next Steps
- [What remains to be done — for the next session]

## Relevant Files
- path/to/file — [what it does or what changed]

This is NOT optional. If you skip this, the next session starts blind.

### AFTER COMPACTION

If you see a compaction message or "FIRST ACTION REQUIRED":
1. IMMEDIATELY call `mem_session_summary` with the compacted summary content — this persists what was done before compaction
2. Call `mem_context` to recover additional context from previous sessions
3. Only THEN continue working

Do not skip step 1. Without it, everything done before compaction is lost from memory.
<!-- /gentle-ai:engram-protocol -->
