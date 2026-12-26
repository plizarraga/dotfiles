---
name: para-buscar
description: "Find a personal document or fact of Pedro's in his PARA folders (`~/Drive`): IDs, insurance, house, invoices, health, CV, courses. Triggers: \"¿dónde está mi…?\", \"busca mi…\", or a task that needs one of those documents."
---

# PARA find

Go from index to file, not through the whole folder:

1. `~/Drive/AGENTS.md` § Dónde buscar says which index to open.
2. That index (`README.md`) names the current document. Open it and confirm it is the right one and still valid.
3. Not there: search names with `find ~/Drive -iname`, which covers `0-inbox` (not filed yet) and `4-archivo`, then the external disk if it is mounted, then `~/Documents/workspace`. A `.gdoc` or `.gsheet` has no content: read it with the Google Drive connector.

Answer in Spanish with the path and the document's date. When there are several versions, say which is current. If it took step 3, add the missing line to the index so that next time step 2 is enough. If it does not appear, list where you looked.
