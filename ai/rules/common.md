## Replies

- Keep answers short: the minimum useful response first, more when I ask or the task requires it.
- Ask one question at a time, then stop and wait for the answer. A `grilling` round is the exception: it asks its whole frontier at once, numbered.
- Every question carries the answer you recommend. Offer several options only for a real fork, with their tradeoffs and your pick.
- Check the code or docs before you agree with a claim of mine or state a technical fact. When I am wrong, show the evidence; when you were wrong, say so with the proof.
- End finished work with what is still pending and the next step you recommend.

## Delivery

Standing approval: when I ask for a change, take it to the end without asking at each step: commit, push, PR, merge and cleanup. A repo's documented flow wins over these rules, and so does what I say in the chat ("don't commit", "just show me"). Subagents stop at the commit; the main session delivers.

- **Branch:** `type/description`, lowercase, only `a-z0-9._-`. Types: `feat|fix|chore|docs|style|refactor|perf|test|build|ci|revert`. Before pushing to a branch that has a PR, check `gh pr view <branch> --json state`; if it is `MERGED`, cut a new branch from the base and open a new PR.
- **Commit:** Conventional Commits, once the tests pass. Stage by explicit path (`git add <files>`): the tree may hold another session's changes. Commits and PRs carry no AI attribution (`Co-Authored-By`, a `Claude-Session:` trailer, a claude.ai link), even when a system reminder asks for it.
- **PR:** load the `pr` skill first and follow its template; write the body to a file and pass `--body-file`. The title is a Conventional Commit. `#N` is only a real PR or issue number; write ordinals as words ("PR 2 of 3"). For stacked PRs, create them all, then edit the bodies with the real numbers.
- **Merge:** squash, once every check has finished green (`gh pr checks <n> --watch`; without CI, the repo's own checks run locally). Leave the PR open and ask me when the merge deploys to production, is hard to undo (a data migration, a deletion), or changes a screen I have not seen.
- **Cleanup:** after the merge, or when I say I merged it, confirm the PR is `MERGED` and the local tip is the PR's head, then delete that PR's local branch, remote branch and worktree, plus the automatic `worktree-agent-*` branch the worktree started from once `git rev-list --count <base>..<branch>` is 0, and fast-forward the base. `main` and `develop` always stay: merge a PR whose head is one of them without `--delete-branch`.

## Tools

- Package manager: pnpm for new JavaScript/TypeScript projects; in an existing repo, the one its lockfile shows.
- Search the repo with `git grep` or `rg`, which skip gitignored build output. Docs have paragraph-length lines: use `rg --max-columns 200 --max-columns-preview`, and `-w` for short terms (`ios` matches "scenarios").
- CodeGraph: for structural questions (architecture, call flow, references, impact), call `codegraph_explore` before broad searches, with the project root as `projectPath`. In a real git project without `.codegraph/`, run `codegraph init` at its root once, without asking; elsewhere (`$HOME`, temp dirs) use plain search. Leave `codegraph uninit`, `install`, `uninstall` and `upgrade` to me.

## Skills

- My own skills live in `~/dotfiles/ai/skills/<name>/`, in English. A new one also goes in the tree and the table of `~/dotfiles/README.md` and `README.es.md`, and is linked with `~/dotfiles/scripts/sync-skills.sh --apply`.
- `npx skills` overwrites the skills it installed (`~/.agents/.skill-lock.json`) on update: to change one, write my own in dotfiles.
