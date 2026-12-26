---
name: para-revision
description: "Weekly PARA review of `~/Drive` with Pedro: empty Downloads, update the active projects, archive what ended. Triggers: \"revisión semanal\", \"revisa mis proyectos\", \"ordena mis descargas\". For one file use para-guardar; for one project use para-proyecto."
---

# PARA weekly review

A short conversation, about 15 minutes for Pedro. Read `~/Drive/AGENTS.md` first: its rules decide every name, place and approval. Talk in Spanish, one question at a time.

## 1. Downloads

List `~/Downloads`. Open what the name does not explain. Propose one table, «archivo → carpeta y nombre nuevo, o Papelera», and wait for approval. Done when each file has been moved, trashed or left there because Pedro said so.

## 2. Projects

Read `~/Drive/1-proyectos/README.md`. Before asking, look for progress on your own: `git log --since` in the project's repo, new files in its folder. Then go one project at a time, the nearest deadline first: say what you found and ask what is missing. Each project ends in one of these states:

- **Sigue:** its next step is one concrete action Pedro can do this week.
- **Terminó o se canceló:** close it with `para-proyecto`.
- **Atorado:** two reviews with the same next step. Make the step smaller, move the date or pause it; Pedro picks.

Then ask whether something new started. A yes goes through `para-proyecto`.

## 3. Areas

Ask one question: which area needs attention this week? Turn the answer into a project only if it has a result and a date.

## 4. Indexes

Check that every path named in `~/Drive/AGENTS.md` and in the `README.md` files of the four folders exists, and that each folder inside `3-recursos` and `4-archivo` is in its index. Fix the text; moving files needs approval.

## 5. Close

Write the date in the line «Última revisión: aaaa-mm-dd» at the top of `1-proyectos/README.md`. Report the three things to do this week, in order, and what is still pending. If `~/.local/state/backup-workspace/last-ok` is missing or older than 7 days, tell Pedro to plug in the external disk.
