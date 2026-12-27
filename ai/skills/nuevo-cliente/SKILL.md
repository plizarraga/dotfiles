---
name: nuevo-cliente
description: "Start a client repo in the Workspace (`clientes/<client>/`) from the client template: copy it, interview Pedro about the client relationship, and register the client's claude.ai artifacts folder. Triggers: \"nuevo cliente\", \"alta de cliente\", \"arranca el repo del cliente\", \"new client\". Not for a client that already has a folder, nor for a project inside one."
---

# New client

Builds `~/Documents/Workspace/clientes/<slug>/` from `~/Documents/Workspace/herramientas/plantilla-cliente/` (its README says what each file is). The template's README names the finished example client repo: read its `AGENTS.md` before writing, to match the tone and level of detail.

Instructions are in English; everything written in the client repo, and every question to Pedro, is in Spanish (Mexico).

**PENDIENTE** is the leading word: every fact Pedro does not know right now is written as `PENDIENTE` (with who owes it, if Pedro says), never guessed. A finished repo with ten PENDIENTE lines is correct; one invented fact is a bug.

Ask one question at a time and wait for the answer.

## Steps

1. **Name.** Ask for the client's public name. Derive the slug: lowercase, hyphens, no accents or signs (`Clínica Dental Ejemplo` → `clinica-dental-ejemplo`). Confirm the slug with Pedro. Done when the slug is confirmed and `clientes/<slug>/` does not exist (if it does, stop and say so).
2. **Copy.** Copy `plantilla-cliente/plantilla/` with its dotfiles (`cp -R plantilla/. clientes/<slug>/`), replace `{{nombre}}` with the public name in every file, and `git init -b main`. Done when `rg '\{\{' clientes/<slug>` finds nothing.
3. **Who and what.** Ask what the client does, where, what it sells, its flagship product and its entry offer. Write «Quién es y qué vende» in `AGENTS.md`: three or four sentences, like the example.
4. **Relationship.** Ask, one by one, each line of «Relación con el cliente»: trato, canal, idioma, quién decide y quién participa, acuerdo comercial, temas delicados. Then «Marca y voz» (nombre público, voz) and «Reglas» the client has asked for. Done when every line of those three sections holds an answer or PENDIENTE.
5. **Projects.** Ask which projects exist or are planned (web, agent, app…). For each: a row in the «Proyectos» table (ruta, propósito, repo, producción; unknown cells PENDIENTE) and its two lines in `.gitignore` (`/<proyecto>/` and `/<proyecto>-*/`). No projects yet → leave the table header alone.
6. **Shared data.** Only when a fact (price, hours, address) is or will be in 2 or more projects: copy `plantilla-cliente/opcional/negocio.yaml` and `sync.yaml` into the repo, fill what Pedro knows, put each unknown in `pendientes:`, set the `destinos`, and point «Cambiar un dato» in `AGENTS.md` to `negocio.yaml` as the example repo does. Run `node src/cli.ts validar <repo>` from `herramientas/cliente-sync`. Done when it passes, or its only errors are formatted fields Pedro does not know yet (each listed in `pendientes:`). One project or none → skip this step.
7. **Artifacts folder.** Ask Pedro to create the client's folder at https://claude.ai/artifacts (named like the client) and paste its link. Write it in `artefactos.md`. Without a link, it stays PENDIENTE.
8. **Commit.** `git add -A` and commit `feat: repo del cliente`, with the body `Plantilla: plantilla-cliente@<hash>` (`git -C ~/Documents/Workspace/herramientas/plantilla-cliente rev-parse --short HEAD`): it tells later which template changes the client lacks. Ask whether it goes to GitHub as a private repo; create it (`gh repo create plizarraga/<slug> --private --source . --push`) only with Pedro's yes.

## Report

End with the folder tree, every PENDIENTE left (file and line), and the repo URL if one was created.
