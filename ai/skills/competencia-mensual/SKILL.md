---
name: competencia-mensual
description: "Monthly competitor analysis for a client with Meta's Ad Library and Apify: pull competitors' ads, find the winners, the new ones, and the ones switched off, and draw ideas to steal like an artist. Triggers: \"analiza la competencia\", \"el análisis mensual de la competencia\", \"qué anuncia la competencia este mes\", \"competitor ads\". Not for analysing the client's own ads."
---

# Monthly competition

Every month, a snapshot of what the active client's competitors advertise and what is worth stealing: the structure (format, hook type, message order), never the photo, the copy, or the brand.

The client's marketing folder is `~/Documents/Workspace/clientes/<client>/marketing/` (below, «the client folder»). The tools live in `~/Documents/Workspace/herramientas/marketing-machine/` (below, «the method repo»).

In Mexico, Meta publishes no results for commercial ads and the Library shows only active ones. A **winner** is judged by three signals: days active (nobody pays for months for an ad that does not sell), its rank in its page's impressions order, and how many versions it has. An ad present last month and gone now was switched off; if it lived 45 days or less it is a **loser**: the competitor tested it and it did not work.

## 1. Pull the ads

From the method repo:

```
python3 scripts/competencia.py <client>
```

- It reads `competencia.json` in the client folder (competitor pages and searches; the ones with `"descubrir": true` are local, and new advertisers come from them) and `APIFY_TOKEN` from the method repo's `.env`. When the token is missing, the user creates it in Apify Console → Settings → API & Integrations and pastes it into `.env`; it never passes through the chat.
- It costs ~US$0.75 per 1,000 ads, with a cap per run (`tope_usd`).
- When the summary warns about empty columns, the actor changed its fields: adjust `normalizar()` and run `--solo-resumen`, which does not charge again.

Done when `competencia/YYYY-MM-DD/resumen.md` exists in the client folder without the empty-columns warning.

## 2. Read the summary and look at the creatives

Read `resumen.md` (and `resumen.csv` to filter). Leave `crudo.json` unread. The summary has four parts: the competitors' winners, the most seen in the searches (good for hooks, not competition), new and switched-off ads, and new advertisers.

Open in Chrome (Ad Library, each row's link) the ads you will cite, to see the image or video: the text alone does not show the format.

Done when every winner, every fast loser, and every new advertiser has a line on what it is and why it won or lost.

## 3. Write the report

Before proposing ideas, read the client folder's `perfil.md`, `numeros.md`, `aprendizajes.md`, and `CLAUDE.md`: what the client does not do (for example, film themselves) or cannot promise outranks what the competition does.

In the client folder's `reportes/YYYY-MM-DD-competencia.md`:

1. What changed since last month: new ads, switched-off ads, and new advertisers.
2. Winners, with link, days active, and what to steal from each.
3. Fast losers and what they teach: what not to test.
4. Prices and offers the competition advertises, compared with the client's in `numeros.md`.
5. 3 to 5 ideas to steal like an artist, each mixing at least two sources, with hook, body, CTA, format, and stage (cold or remarketing), written with the rules of the client's `creativos.md`. Hooks ask about the topic («¿Cuánto cuesta reponer una muela?») and never about the viewer, even when the competition does: Meta's personal-attributes policy forbids it.

Add to `inspiracion/<niche>/analisis.md` in the method repo only the new ideas. When a new advertiser is a clinic competing with the client, add it to `competencia.json` and note in the report that next month its ads will show as new even though they are not.

Done when the report covers every winner and every new advertiser in the summary.
