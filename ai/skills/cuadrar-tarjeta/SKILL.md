---
name: cuadrar-tarjeta
description: "Check Pedro's Banorte credit card statement (PDF) charge by charge against Finance Tracker, and square the card at month close. Triggers: \"ya llegó el estado de cuenta\", \"cuadra la tarjeta\", \"revisa mi estado de cuenta\", \"vamos a cerrar el mes\". Not for importing data or for debit accounts."
---

# Square the credit card

Equal totals are not proof: two errors can cancel out. Every charge of the bank ends with its match in the app or with an explanation.

Work from the Finance Tracker repo, `~/Documents/workspace/proyectos-personales/finance-tracker`. Its `data/` is gitignored, and both that repo and this one are public: statements, amounts and merchants stay in `data/` and the scratchpad, never in a commit, an issue, a PR or Engram. `S` below is this skill's `scripts/` folder.

## 1. File the statement

The PDF arrives as the bank gives it, usually `~/Downloads/EstadoCuenta<uuid>.pdf`. Move it with the year of its cut date:

```
python3 $S/tarjeta.py nombrar --destino data/2027/estados-de-cuenta ~/Downloads/EstadoCuenta….pdf
```

The name is `YYYY-MM-DD-estado-de-cuenta-banorte.pdf`, with the cut date. An existing file is never overwritten. If the PDF has a password, ask Pedro for a copy without it; the password never goes through the chat.

Done when the script prints the new path. If it stops because a sum differs from the bank's printed total, the bank changed its format: read that PDF directly, fix `parse()` and its test, and compare only once it adds up.

## 2. Read production

The comparison reads production with one read-only query, from `apps/api`, into the scratchpad. Set the date to 31 days before the period starts:

```
WRANGLER_WRITE_LOGS=false pnpm exec wrangler d1 execute DB --env production --remote --json --command "SELECT m.id, m.type, m.date, m.cents, m.name, m.note, a.name AS account, t.name AS to_account, m.statement_date FROM movements m JOIN accounts a ON a.user_id = m.user_id AND a.id = m.account_id LEFT JOIN accounts t ON t.user_id = m.user_id AND t.id = m.to_account_id WHERE (a.name = 'Banorte' OR t.name = 'Banorte') AND m.date >= 'YYYY-MM-DD' ORDER BY m.date" > <scratchpad>/app.json
```

Only `SELECT` goes through here: writing with SQL skips the app's log and its closed-month rule.

## 3. Compare

```
python3 $S/tarjeta.py comparar --app <scratchpad>/app.json --cuenta Banorte data/2027/estados-de-cuenta/2027-01-12-estado-de-cuenta-banorte.pdf
```

Several consecutive statements can go together. The script pairs by amount and date, not by merchant, so read every pair that is not exact and check that the names make sense. What each list usually means:

- **In the bank, not in the app:** insurance (Crediseguro, monthly), the yearly fee with its tax, interest, or a purchase nobody recorded.
- **In the app, not in the bank:** paid with another account, a duplicate, or a charge the bank never made.
- **Different amount:** a purchase in dollars usually settles about 0.5% above the first notice. The bank's amount is the good one.
- **One equals several:** one ticket split by category, or several tickets recorded as one. Nothing to fix.
- **Far date:** charged when it shipped. Nothing to fix.
- **Last days of the cut:** probably enters the next one; Pedro moves it to that cut in the app.

What is left over may still explain itself: a split purchase where one part also has a different amount. Add those up by hand before reporting them.

Done when every row outside the exact matches has an explanation or is a question for Pedro.

## 4. Report and correct

Give Pedro, in Spanish, what needs a decision, each with date, amount, merchant and the correction you propose; count the rest in one line. Charges he does not recognize go first: he disputes them with the bank. Correct nothing before he approves.

Then, with the Finance Tracker connector:

1. **Check that it points to production.** Compare its Banorte balance and latest movements with step 2. It has pointed to staging before, and a movement recorded there looks saved. If it is not production, say so and give Pedro the list to record in the app.
2. Record what is missing with its real date and account (`record_with_template` when there is a template), and fix amounts and accounts with `correct_movement`.
3. Repeat steps 2 and 3.

Adjustments, moving a purchase to another cut, and typing what the bank asks for are Pedro's, in the app. An adjustment never hides a difference nobody explained.

Done when the second comparison leaves nothing unexplained and the app's cut equals «Pago para no generar intereses».

## 5. Close the month

The cut and the end of the month are different days. To close, ask Pedro for Banorte's **available credit** today, which already counts what is in process, and pass it to `reconcile_account` (same check on the environment). With a difference, ask for the bank app's movements since the last cut and look for the one missing.

Pedro closes in the app, only at $0.00: a closed month rejects forgotten charges, and only the last one can be reopened.
