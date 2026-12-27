---
name: para-init
description: "Set up Pedro's PARA folders on a new Mac, a new cloud provider, or from scratch"
disable-model-invocation: true
---

# PARA init

Ends with a working `~/Drive`: `0-inbox`, the four PARA folders, their indexes and `AGENTS.md`, synced with the cloud.

`~/Drive` is the fixed address. Every skill, repo and document points to it, so a new provider or a new Mac changes what is behind `~/Drive`, never the address.

`~/Drive/AGENTS.md` is the single source of the rules (classification, names, changes). [`references/agents-template.md`](references/agents-template.md) is its generic version, for when there is no copy to bring over. This repo is public: personal facts go only in `~/Drive`.

Talk to Pedro in Spanish, one question at a time.

## 1. Find the case

Look before asking: does `~/Drive` exist, is it a folder or a symlink, does it hold `AGENTS.md`, `0-inbox` and the four folders, and what is in `~/Library/CloudStorage/`? Then confirm the case with Pedro:

- **New Mac, same provider** → step 2A.
- **New provider** → step 2B.
- **From scratch** → step 2C.

If `~/Drive` already works and he wants none of these, say so and point him to `para-revision`.

## 2A. New Mac, same provider

1. Pedro installs the provider's app and signs in himself.
2. Make `~/Drive` lead to the synced root: set it as the app's folder if it allows that; otherwise symlink it. If something is already at `~/Drive`, stop and show it.
3. Wait for the sync. Compare the file count per top-level folder with the cloud.

## 2B. New provider

The old provider stays untouched until Pedro has checked the new one.

1. List what a plain copy loses: `.gdoc`, `.gsheet` and `.gslides` are shortcuts with no content (export each to `.docx`, `.xlsx` or `.pdf`), folders shared by other people, and files that are online only. Agree with Pedro on each group.
2. Check the free space on the new plan and on the Mac.
3. Show the plan and wait for his approval. Then copy, never move, and compare both sides: file count, total size and checksums.
4. Rename the old folder to `~/Drive-anterior` and make `~/Drive` lead to the new one. Update the provider's name in `AGENTS.md`.
5. Tell Pedro the old copy is still there, and that cancelling or deleting it is his decision.

## 2C. From scratch

1. Create `0-inbox`, `1-proyectos`, `2-areas`, `3-recursos` and `4-archivo`.
2. Write `AGENTS.md` from the template and fill every `{{…}}` with Pedro.
3. Put the link to his Notion projects board in `AGENTS.md`, and write `1-proyectos/README.md` with the review dates and the details that stay off the board. If there is no board, agree with Pedro on where the list will live before writing it. Create an area only when there is something to put in it, with its `README.md`.
4. Existing loose files are sorted with `para-guardar`, in batches he approves.

## 3. Workspace

Code lives outside the cloud, in `~/Documents/workspace`, on GitHub. On a new Mac, clone the repos into the folders that `workspace/AGENTS.md` describes. List what Git ignores and therefore did not arrive (`.env`, videos, client documents) and ask Pedro where its backup is.

## 4. Check

- `~/Drive/AGENTS.md` opens, and every path it names exists.
- Every area has a `README.md`, and every path in it exists.
- A test file created in `~/Drive` shows up on the provider's website; then delete that file.
- The `para-*` skills are linked: `bash ~/dotfiles/scripts/sync-skills.sh --dry-run` lists none of them.

Report in Spanish what works, what is missing and the next step.
