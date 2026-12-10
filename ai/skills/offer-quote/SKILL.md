---
name: offer-quote
description: "Write a sales quote for an app or automation sold to a Mexican small business, built on Hormozi's $100M Offers: a pre-meeting diagnosis or the client-facing offer, always the same structure and a rule-based price. Triggers: \"cotiza\", \"cotización\", \"propuesta para el cliente\", \"diagnóstico antes de la reunión\", \"quote\", \"proposal\". Not for invoices, contracts, or a SaaS pricing page."
---

# Offer quote

Turn what a client loses today into a **Grand Slam Offer**: value so far above the price that saying no feels stupid. Every quote has the same structure and the same price rule, so quotes stay comparable across clients. Read [references/hormozi.md](references/hormozi.md) first: it defines the leading words used here (**leak**, **L**, **value stack**, **quick win**, **cost**).

Instructions are in English. Every document is written in Spanish (Mexico), about the client in the third person ("la clínica pierde…").

## Pick the mode

- **Diagnosis**: before the meeting. An internal doc for the seller, never sent to the client. It ends in the **Datos** table.
- **Offer**: after the meeting. The client-facing quote, built only from a complete Datos table.

No diagnosis exists for this client, or its Datos table still has empty values → Diagnosis. Otherwise → Offer.

## Output

- Claude Docs connector available → one doc per mode. Its outline is the template's headings, each as a pending block, filled one section per call. The connector's own instructions govern the calls.
- No connector → a Markdown file in the cwd: `diagnostico-<client-slug>.md` or `oferta-<client-slug>.md`.

Client documents live in the client's space, never in `~/dotfiles` (a public repo).

## Diagnosis

1. **Gather the business.** In the product's repo, read its README, PRD, docs, and client brief. Elsewhere, interview the user one question at a time. Done when you can name the client's sites, hours, catalog with prices, team, and the channel customers use today.
2. **Audit with AOA** ([references/aoa-diagnosis.md](references/aoa-diagnosis.md)): Audita, Optimiza, Automatiza. Done when every candidate task has its three scores, a total, and a verdict.
3. **List the leaks** as hypotheses, each with its formula and the assumption behind each number.
4. **Check fit**: the client has the pain and can pay, meaning the payback test passes at the rule's price ([references/pricing.md](references/pricing.md)): run [scripts/price.py](scripts/price.py) on the hypotheses, with the market range from [references/market.md](references/market.md). A client that fails is reported to the user as a poor fit, with the reason.
5. **Write the doc** from [assets/DIAGNOSIS.template.md](assets/DIAGNOSIS.template.md). Done when every Datos row holds either a value with its source or the meeting question that will fill it.

## Offer

1. **Load Datos.** Every value is a client number or a sourced public fact (date and link). For an empty value, ask the user for it, one at a time. The offer runs on real numbers only.
2. **Compute L**, leak by leak, with the diagnosis formulas and the real numbers.
3. **Build the offer** ([references/hormozi.md](references/hormozi.md)): dream outcome, every problem, a solution for each, the pieces that deliver them (trim & stack), and the value of each piece with its calculation.
4. **Price it** with [references/pricing.md](references/pricing.md): the rule, the cost, and the payback test. Take the market range for this kind of project from [references/market.md](references/market.md); a kind without a row gets one first, with its source and date. Write the numbers to a JSON file outside `~/dotfiles` and run `python3 scripts/price.py --input <file>` (input format in its docstring). Show the user the rule's price and which candidate set it (market or cost), the cost and the margin, the payback, every warning, how many clients like this one recover the product, and a proposed deadline for the bonuses. Done when the user approves the price and the deadline, or gives their own. Rerun the script whenever a number changes (the approved price, the value stack, the guarantee unit): every figure in the doc comes from its latest output.
5. **Enhance it**: 2–4 bonuses from [references/bonuses.md](references/bonuses.md), the guarantee and conditions from `pricing.md`, and a name built with MAGIC.
6. **Write the doc** from [assets/OFFER.template.md](assets/OFFER.template.md), all 14 sections in order, under the BORRADOR mark, with its folio and validity date. [assets/example-offer.md](assets/example-offer.md) shows a finished, approved one.
7. **Check** each point before you report:
   - Every peso or dollar figure shows its calculation or its source, and matches the script's latest output.
   - The cost, the margin, the market range, the task-list hours, and every internal cost stay out of the doc.
   - The annex says what the monthly fee covers and what it does not, with the content-change cap, the response times, and the extra-hour rate.
   - Every assumption sits in the annex with its source. The client sections carry only settled numbers, with no "por confirmar".
   - Every concession appears as a dated bonus. The price stays whole.
   - Scarcity and deadlines are true. If none apply, section 12 is gone.
   - The guarantee is present, with its metric, target, term, client conditions, and remedy.
   - The third-party costs the client pays sit in the annex with their calculation, and the quick win, the payback, and the guarantee target count them.
   - The quick win leads the return section. The conservative payback follows it.

Report in at most four lines: the doc link or file path, the rule's price against the approved price, the payback months, and what the user does next.

## Approval and versions

The BORRADOR mark stays until the user approves the finished doc; then delete it, and the doc is ready to send. A change after the client has the doc is a new version: the folio's `v<n>` goes up, the date and validity are new, and the old doc's first line becomes "Reemplazada por v<n+1>".
