@~/dotfiles/ai/rules/common.md

## Agents

- Implementation work runs in `implementador`, in its own worktree, by default; an edit of a few lines stays in the main session. The `code-review` axes run as `revisor-standards` and `revisor-spec`. Leave the `model` parameter out: the agent files set it. `smoke-test` stays on `general-purpose`, because it needs Chrome.
- Screens: `implementador` opens, tests and captures them with `playwright-cli`; the main session reads the final captures. Chrome is for what needs my logged-in session (WhatsApp Web, staging, Meta).

## Examples

- Never use the names «Ana» or «Laura» in an example, in any project: copy, mock data, screenshots, tests, docs or chat. Pick another one.

## Engram

A hook already registers the session and loads the project's recent notes.
