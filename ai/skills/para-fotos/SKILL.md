---
name: para-fotos
description: "Sort the new photos and videos of Pedro's iCloud library (Photos on the Mac) into theme albums and copy them to his external disk, once a month. Triggers: \"organiza mis fotos nuevas\", \"sincroniza mis fotos\", \"copia mis fotos al disco\". For one loose document use para-guardar."
---

# PARA photos

iCloud Photos is the main collection: one album per theme, one theme per photo. The external disk is its copy, one folder per theme. Talk in Spanish.

`F` is `python3 <this skill's folder>/scripts/fotos.py`; its `--help` lists the commands. All changes go through it: the library's own files stay read-only, and the disk only receives new files. If Pedro asks only for the copy, do steps 4 and 5.

## 1. Look

Run `F nuevas <new folder in the scratchpad>`. It writes `nuevas.tsv` and sheets of 30 numbered thumbnails; the number is the `indice` in the list, and on red it is a video. The images are personal: they stay on this Mac.

Open every sheet. Give each index one destination:

- **A theme** from `~/Documents/registro-organizacion-drive/fotos-temas.txt`. Albums outside that list are Pedro's own and stay as they are.
- **«Basura propuesta»:** blurry, accidental, repeated, or a screenshot that already served its purpose.
- **«Por revisar»:** you cannot tell, or it is a document. A document he wants to keep goes through `para-guardar` first.

If several photos fit no theme, propose a new one; once Pedro approves it, add its line to `fotos-temas.txt`. Done when every index has a destination. With zero new items, go to step 4.

## 2. Sort

Build a tsv `album<tab>uuid` from `nuevas.tsv` with a script, never copying uuids by hand, and run `F agregar <tsv>`. It creates missing albums, and is safe to repeat until nothing is missing.

## 3. Trash and doubts

Ask Pedro to open «Basura propuesta» in Photos and take out what he wants to keep, and to say the theme of each photo in «Por revisar». Give a theme with `F agregar` to what he keeps: a photo with a theme blocks the deletion while it is still in «Basura propuesta».

When he approves deleting, confirm the exact number with him and run `F borrar "Basura propuesta" <n>`; tell him first that macOS may ask on his screen. They stay in «Eliminado», recoverable for about 30 days. A different count means the album changed: show him the new number and ask again. «Por revisar» follows the same rule.

## 4. Copy

Run `F copiar`; `--simular` shows the list without writing. It copies photos with exactly one theme, checks each file by reading it back, and extends the record `fotos-icloud-copia.tsv`. It copies originals, without the edits made in Photos.

- **Disk not connected:** the copy stays pending; the sorting still counts.
- **«sin descargar»:** the original is only in iCloud. Ask Pedro to turn on "Descargar originales en esta Mac", and repeat later.
- **The library was rebuilt, or the record is missing:** stop and tell Pedro. Copying anyway would duplicate everything.

## 5. Close

Report how many were sorted by theme, trashed and copied. Then give the differences `copiar` printed, with your recommendation for each: on the disk but gone from Photos, changed theme, more than one theme or none, damaged. Pedro decides, and changes on the disk are done apart from this skill.

In `~/Drive/1-proyectos/README.md`, write the line «Última revisión de fotos: aaaa-mm-dd» under the other review dates, adding « (copia al disco pendiente)» if step 4 did not finish. Delete the scratchpad folder with the sheets.
