@~/dotfiles/ai/rules/common.md

## Agents

- Implementation work runs in `implementador`, in its own worktree, by default; an edit of a few lines stays in the main session. The `code-review` axes run as `revisor-standards` and `revisor-spec`. Leave the `model` parameter out: the agent files set it. `smoke-test` stays on `general-purpose`, because it needs Chrome.
- Screens: `implementador` opens, tests and captures them with `playwright-cli`; the main session reads the final captures. Chrome is for what needs my logged-in session (WhatsApp Web, staging, Meta).

## Engram

A hook already registers the session and loads the project's recent notes; the MCP server's instructions cover the rest, except:

- Before the first `mem_search`, `mem_context` or `mem_review`, call `mem_current_project` and pass on the exact `project` it returns. If it fails, comes back empty or answers for another `cwd`, skip those reads and say so. Search other projects only when I ask.
- When a project is ambiguous, ask me to pick one of `available_projects`. For reads, resolve again with that repo's directory as `cwd`; for writes, retry with `project`, `project_choice_reason=user_selected_after_ambiguous_project` and the returned `recovery_token`; for `mem_session_start`, retry with only that repo's root as `directory`.
- Save when a decision or a task closes, one note per topic. Automated artifacts use `capture_prompt: false`.
- `topic_key` overwrites the latest note with that key: pass it only to update a note that `mem_search` just showed you.
