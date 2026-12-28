---
name: para-proyecto
description: "Open, change, pause or close a project on Pedro's PARA board in Notion, and decide whether something is a project or an area. Triggers: \"nuevo proyecto\", \"ya terminé…\", \"pausa…\", \"¿esto es proyecto o área?\". Not for creating a code repo."
---

# PARA project

The Notion board linked in `~/Drive/AGENTS.md` holds every project, active or «Por empezar», including the ones whose files live in `~/Documents/workspace`. Read the rules on the board's page and `~/Drive/AGENTS.md` § Cómo clasificar first. Talk in Spanish, one question at a time.

- The board has two linked tables: «Proyectos» and «Tareas». The connector does not return formulas or rollups, so the next step is the project's unchecked task with the lowest «Orden».
- Amounts, contacts and confidential client details never go on the board: they go in the project's section of `~/Drive/1-proyectos/README.md`.
- Only Pedro approves new tasks and moves a project to «Terminado».
- If the connector is not available, say so and stop: never keep a second list in a file.

## Project or area

Ask: **«¿Qué tendría que pasar para que digas "ya quedó"?»**

- He can answer: it is a project. It needs a result anyone could check and a date.
- He cannot, because it never ends (a business, a brand, a software that keeps improving): it is an area. Help him cut one project out of it: one result that fits in 2 to 12 weeks. Propose it from what the repo or folder shows and let him choose.
- He has not started and has no date: its card goes in «Por empezar», with what would start it and no tasks.

Never invent a goal or a date: propose, and write it down only after he says yes.

## Open

Create the card with the «Nuevo proyecto» template: project, status, area, goal, deadline and «Archivos» (where it is). Fill its «Prompt para retomar»: the message Pedro pastes to pick the project up again. It names the project, the files to read and what to help with, and asks for the next unchecked task instead of naming one, so it stays valid. Then propose 3 to 7 tasks, each one action with its verb, an owner and its «Orden»; once Pedro approves them, create them with the «Nueva tarea» template. Create a folder in `1-proyectos/` only if there are documents to keep; code goes in the workspace. The area is the folder with the context that outlives the project: one in `2-areas/`, or one of «Áreas que viven en Workspace». If none fits, ask Pedro before creating one. Done when the card's fields are filled or listed as «por confirmar» in its «Contexto», and an active project has its tasks.

### Software projects

Software that keeps improving is an area. A big release with a date gets a card whose «Archivos» links to where the work is tracked: milestone, main issue, roadmap or folder. Bugs and changes of one or two days stay in the repo, without a card, and issues are never copied to Notion. Each repo keeps its own issue tool.

## Change or pause

Edit the card or its tasks. If its name, files or conditions change, update «Prompt para retomar» too. Whoever finishes a task writes the result in the card's «Resultados» and proposes the next one. A paused project moves to «Por empezar», with the reason and what would bring it back in «Contexto».

## Close

1. Check the goal against evidence and tell Pedro what you found.
2. Ask for one lesson worth keeping, if any, and save it where it will be used.
3. Documents that are still current move to their area. Show the move of the rest to `4-archivo/<proyecto>/` and wait for approval.
4. Check or delete its pending tasks, so they leave the task views, and ask Pedro to move the card to «Terminado».
5. Remove its section from `1-proyectos/README.md`, if it has one, and add the folder to `4-archivo/README.md`. A repo stays in place; if it is no longer used, propose moving it to `workspace/archivo/`.

Done when the board, the folders and the indexes say the same.
