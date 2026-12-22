---
name: implement
description: "Implement a piece of work based on a spec or set of tickets."
disable-model-invocation: true
effort: medium
---

Implement the work described by the user in the spec or tickets.

If the user passes a ticket reference, fetch it from the issue tracker and state its title before starting. If the reference is ambiguous, ask.

`git fetch`, then resolve the **base**: the branch the repo's docs name for new work; without one, `origin/develop` if it exists (`git ls-remote --heads origin develop` prints it), otherwise the remote's default branch (`gh repo view --json defaultBranchRef -q .defaultBranchRef.name`), as `origin/<name>`. Cut `type/description` from the base, and open the PR against it (`gh pr create --base <name>`). A branch already open when the session starts may be stale (its PR merged), so check with `gh pr list` before building on it. When `git status` shows changes that are not yours, work in a worktree (`git worktree add -b type/description <path> <base>`, then install dependencies there) so those changes stay untouched.

Read the repo's coding standards file before writing code, so the review has nothing left to teach you.

Before writing production code, call the Skill tool with "tdd" and write the failing tests first, at pre-agreed seams. With a ticket, its acceptance criteria are that agreement: name the seams you pick from them and proceed without asking. Without a ticket, ask. Production code starts once those tests are red.

A refactor of UI or behavior starts with characterization tests written against the old code and green; rewrite only after they pass.

Run typechecking regularly, single test files regularly together with the repo's fast rule checks (architecture tests), and the full test suite once at the end. A new or changed screen is seen in the browser (the repo documents how) before you commit; a mock or preview that shows API data changes with the API.

Once done, commit your work, staging by explicit path (`git add <files>`, never `-a` or `-A`: the working tree may hold changes that are not yours). Then call the Skill tool with "code-review" using the branch the work was cut from as the fixed point (the review reads committed changes). Pass the reviewer the evidence you gathered (eval and test output, reproductions, screenshots) so it does not report as missing what you already verified. In that brief, list as user decisions only what the user said in the chat; mark your own choices as yours, so the reviewer judges them. Apply the review's fixes in a follow-up commit or an amend.

A PR is done when its checks are green: after opening it, run `gh pr checks <number> --watch` and report the result; when it answers "no checks reported", the workflows have not started: wait ~30 s and repeat. Pending or red checks mean not done; the PR body claims "green" only for runs you saw finish. A push is confirmed by `git ls-remote --heads origin <branch>` returning the branch, never by the exit code of a command with a pipe (`| tail` hides the failure of what came before it). Once the PR is merged, remove its worktree (`git worktree remove <path>`).

With several tickets, give each its own worktree cut from the base (`git fetch` first) and its own branch, except a ticket blocked by another open one: its branch is cut from the blocker's branch and its PR stacks on the blocker's; hand each agent the ticket, the standards files, and a distinct dev-server port. Close any server you start.
