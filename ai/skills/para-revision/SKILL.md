---
name: para-revision
description: "Weekly PARA review of `~/Drive` with Pedro: empty Downloads, the Desktop and `0-inbox`, update the active projects, archive what ended, and once a month analyze all the projects together and sort the new photos. Triggers: \"revisión semanal\", \"revisa mis proyectos\", \"analiza todos mis proyectos\", \"ordena mis descargas\". For one file use para-guardar; for one project use para-proyecto; for photos alone use para-fotos."
---

# PARA weekly review

A short conversation, about 15 minutes for Pedro. If he asks only for the analysis of all his projects, do step 4 alone. Read `~/Drive/AGENTS.md` first: its rules decide every name, place and approval. Talk in Spanish, one question at a time.

## 1. The three entrances

List `~/Downloads`, `~/Desktop` and `~/Drive/0-inbox`. Open what the name does not explain; a shortcut to someone else's Drive file is read with the Google Drive connector. Propose one table, «archivo → carpeta y nombre nuevo, o Papelera», and wait for approval. Done when each file has been moved, trashed or left there because Pedro said so.

## 2. Projects

Read the active projects and their tasks on the Notion board linked in `~/Drive/AGENTS.md`, and their details in `~/Drive/1-proyectos/README.md`. The next step is the unchecked task with the lowest «Orden». Before asking, look for progress on your own: `git log --since` in the project's repo, new files in its folder. Then go one project at a time, the nearest deadline first: say what you found and ask what is missing. Each project ends in one of these states:

- **Sigue:** its next step is one concrete action Pedro can do this week.
- **Terminó o se canceló:** close it with `para-proyecto`.
- **Atorado:** two reviews with the same next step. Make the step smaller, move the date or pause it; Pedro picks.

Then ask whether something new started. A yes goes through `para-proyecto`.

## 3. Areas

Ask one question: which area needs attention this week? Turn the answer into a project only if it has a result and a date.

## Monthly steps

Steps 4 and 5 fall on the last Sunday of the month, like the event in Pedro's calendar. Each has a date line in `1-proyectos/README.md`. Take the latest last Sunday up to today: the step is due when its line is missing, says «pendiente», or is more than 7 days older than that Sunday. So a missed month comes up in the next weekly review, and the first weeks of a month stay free.

## 4. All the projects together, once a month

Do it when «Último análisis de todos los proyectos» is due. Read every active project and its area as `~/Drive/AGENTS.md` § Antes de trabajar en un proyecto says. Then give Pedro one table with each project in one of three groups, the evidence, and your recommendation:

- **Va bien:** the next steps moved since the last analysis and the date is realistic.
- **En riesgo:** name what threatens it: a near date, a person who has not answered, a goal nobody confirmed.
- **Conviene cambiarlo:** reduce it, pause it or cancel it.

Close with whether all of them fit in his time at once, which ones compete or help each other, and the one to put first. Each change he accepts goes through `para-proyecto`. Write the date in that line.

## 5. Photos, once a month

Run `para-fotos` when «Última revisión de fotos» is due. If it is not due but its line says «copia al disco pendiente» and the external disk is connected, run only its copy. Without the disk, sort anyway: the copy stays pending.

## 6. Indexes

Check that every path named in `~/Drive/AGENTS.md` and in the `README.md` files of the four folders exists, and that each folder inside `3-recursos` and `4-archivo` is in its index. Check that every active project on the board names its area and has an unchecked task. Fix the text; moving files needs approval.

## 7. Close

Write the date in the line «Última revisión: aaaa-mm-dd» at the top of `1-proyectos/README.md`. Report the three things to do this week, in order, and what is still pending. If `~/.local/state/backup-workspace/last-ok` is missing or older than 7 days, tell Pedro to plug in the external disk.
