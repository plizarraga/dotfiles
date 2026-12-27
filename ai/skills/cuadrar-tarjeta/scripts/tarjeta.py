"""Rename Banorte credit card statements and compare them, charge by charge, with Finance Tracker.

    python3 tarjeta.py nombrar --destino DIR PDF...
    python3 tarjeta.py comparar --app movimientos.json --cuenta Banorte PDF...

Reads only: it never writes to the app. Money is in integer cents; a charge is positive, a payment negative.
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
from datetime import date, timedelta
from itertools import combinations
from pathlib import Path

MONTHS = "ENE FEB MAR ABR MAY JUN JUL AGO SEP OCT NOV DIC".split()
DAY = r"\d\d-[A-Z]{3}-\d{4}"
ROW = re.compile(rf"^\s*({DAY})\s+({DAY})\s+(.*)$")
AMOUNT = re.compile(r"([+-])\s*\$([\d,]+\.\d\d)\s*$")
WINDOW = 7  # days between the bank's date and the one in the app
FAR = 31  # days for a refund, or for a purchase charged when it shipped


def to_date(text):
    day, month, year = text.split("-")
    return date(int(year), MONTHS.index(month) + 1, int(day))


def to_cents(text):
    return int(re.sub(r"[,.]", "", text))


def money(cents):
    return f"{'−' if cents < 0 else ''}${abs(cents) // 100:,}.{abs(cents) % 100:02}"


def find(pattern, text, what):
    match = re.search(pattern, text)
    if not match:
        raise ValueError(f"no encontré {what}")
    return match


def parse(text):
    """One statement. Raises ValueError when what was read does not add up to the printed totals."""
    start, end = map(to_date, find(rf"Periodo:\s+({DAY}) al ({DAY})", text, "el periodo").groups())
    cut = to_date(find(rf"Fecha de corte:\s+({DAY})", text, "la fecha de corte")[1])
    printed = {
        name: to_cents(find(rf"{label}\D*?\$([\d,]+\.\d\d)", text, label)[1])
        for name, label in {
            "previous": "Adeudo del periodo anterior",
            "due": "PAGO PARA NO GENERAR INTERESES2",
            "installments": "Saldo cargos a meses:",
            "charges": "Total cargos",
            "credits": "Total abonos",
        }.items()
    }
    rows, current = [], None
    for line in find(r"(?s)DESGLOSE DE MOVIMIENTOS(.*)Total abonos", text, "los movimientos")[1].splitlines():
        started = ROW.match(line)
        if started:
            if current:
                raise ValueError(f"cargo sin monto: {current['name']}")
            current = {"date": to_date(started[1]), "name": ""}
            line = started[3]
        if not current:
            continue
        amount = AMOUNT.search(line)
        current["name"] += " " + (line[: amount.start()] if amount else line)
        if amount:
            cents = to_cents(amount[2])
            name = " ".join(current["name"].split())
            rows.append({"date": current["date"], "name": name[:60], "cents": cents if amount[1] == "+" else -cents})
            current = None
    if current:
        raise ValueError(f"cargo sin monto: {current['name']}")
    checks = [
        ("cargos", sum(r["cents"] for r in rows if r["cents"] > 0), printed["charges"]),
        ("abonos", -sum(r["cents"] for r in rows if r["cents"] < 0), printed["credits"]),
    ]
    if not printed["installments"]:
        checks.append(("pago", printed["previous"] + printed["charges"] - printed["credits"], printed["due"]))
    for name, read, expected in checks:
        if read != expected:
            raise ValueError(f"{name}: leí {money(read)} y el banco dice {money(expected)}")
    return {"start": start, "end": end, "cut": cut, "rows": rows, **printed}


def read_pdf(path):
    done = subprocess.run(["pdftotext", "-layout", str(path), "-"], capture_output=True, text=True)
    if done.returncode:
        raise ValueError(done.stderr.strip() or "pdftotext falló")
    return done.stdout


def app_rows(payload, account):
    """Rows of the SKILL.md query, seen from the card: what raises the debt is positive."""
    rows = []
    for item in payload[0]["results"] if isinstance(payload, list) else payload["results"]:
        out = item["account"] == account
        cents = item["cents"]
        if item["type"] in ("income", "adjustment") or (item["type"] == "transfer" and not out):
            cents = -cents
        moved = item.get("statement_date")
        rows.append({
            "date": date.fromisoformat(item["date"]), "name": item["name"], "cents": cents,
            "type": item["type"], "statement": date.fromisoformat(moved) if moved else None,
        })
    return rows


def gap(a, b):
    return abs((a["date"] - b["date"]).days)


def take(bank, app, accepts, window=WINDOW):
    """Pair the closest dates first and remove the pairs from both lists."""
    options = sorted(
        (gap(b, a), i, j) for i, b in enumerate(bank) for j, a in enumerate(app)
        if gap(b, a) <= window and accepts(b, a)
    )
    pairs, used_bank, used_app = [], set(), set()
    for _, i, j in options:
        if i not in used_bank and j not in used_app:
            used_bank.add(i)
            used_app.add(j)
            pairs.append((bank[i], app[j]))
    bank[:] = [b for i, b in enumerate(bank) if i not in used_bank]
    app[:] = [a for j, a in enumerate(app) if j not in used_app]
    return pairs


def take_canceled(rows):
    """A charge and its refund on the same side: together they are zero."""
    pairs = []
    for row in list(rows):
        back = [r for r in rows if row["cents"] > 0 and r["cents"] == -row["cents"] and gap(row, r) <= FAR]
        if back and row in rows:
            other = min(back, key=lambda r: gap(row, r))
            pairs.append((row, other))
            rows.remove(row)
            rows.remove(other)
    return pairs


def take_groups(ones, many):
    """One row on a side that equals several on the other, a day apart at most: with more days, sums match by chance."""
    groups = []
    for one in list(ones):
        near = [m for m in many if gap(one, m) <= 1]
        hits = (c for n in range(2, 7) for c in combinations(near, n) if sum(m["cents"] for m in c) == one["cents"])
        best = next(hits, None)
        if best:
            groups.append((one, best))
            ones.remove(one)
            for m in best:
                many.remove(m)
    return groups


def similar(b, a):
    return a["cents"] * b["cents"] > 0 and abs(a["cents"] - b["cents"]) <= abs(b["cents"]) * 0.1


def compare(statements, app):
    statements = sorted(statements, key=lambda s: s["cut"])
    for before, after in zip(statements, statements[1:]):
        if before["due"] != after["previous"] or after["start"] != before["end"] + timedelta(days=1):
            raise ValueError(f"falta un estado de cuenta entre {before['cut']} y {after['cut']}")
    start, cut = statements[0]["start"], statements[-1]["cut"]
    bank = [r for s in statements for r in s["rows"]]
    pool = [a for a in app if start - timedelta(days=FAR) <= a["date"] <= cut + timedelta(days=WINDOW)]
    result = {"matched": take(bank, pool, lambda b, a: b["cents"] == a["cents"])}
    result["grouped"] = take_groups(pool, bank) + take_groups(bank, pool)
    result["canceled"] = [(where, *pair) for where, rows in (("banco", bank), ("app", pool)) for pair in take_canceled(rows)]
    result["far"] = take(bank, pool, lambda b, a: b["cents"] == a["cents"], FAR)
    result["amount"] = take(bank, pool, similar)
    result["bank_only"] = bank
    inside = [a for a in pool if start <= a["date"] <= cut and (not a["statement"] or a["statement"] <= cut)]
    result["app_only"] = [a for a in inside if (cut - a["date"]).days > 3]
    result["next_cut"] = [a for a in inside if (cut - a["date"]).days <= 3]
    return result


def line(row):
    return f"{row['date']}  {money(row['cents']):>12}  {row['name']}"


def show(title, rows):
    print(f"\n## {title}: {len(rows)}")
    for row in rows:
        print(f"- {row}")


def main():
    parser = argparse.ArgumentParser()
    commands = parser.add_subparsers(dest="command", required=True)
    rename = commands.add_parser("nombrar")
    rename.add_argument("--destino", type=Path, required=True)
    check = commands.add_parser("comparar")
    check.add_argument("--app", type=Path, required=True)
    check.add_argument("--cuenta", required=True)
    for command in (rename, check):
        command.add_argument("pdf", type=Path, nargs="+")
    args = parser.parse_args()

    statements = []
    for path in args.pdf:
        try:
            statements.append(parse(read_pdf(path)))
        except ValueError as error:
            sys.exit(f"{path.name}: {error}")

    if args.command == "nombrar":
        targets = [args.destino / f"{s['cut']}-estado-de-cuenta-banorte.pdf" for s in statements]
        taken = [t.name for t in targets if t.exists()]
        if taken or len(set(targets)) < len(targets):
            sys.exit(f"No moví nada: ya existe o se repite {', '.join(taken) or 'una fecha de corte'}")
        args.destino.mkdir(parents=True, exist_ok=True)
        for path, target in zip(args.pdf, targets):
            shutil.move(path, target)
            print(f"{path.name} -> {target}")
        return

    try:
        result = compare(statements, app_rows(json.loads(args.app.read_text()), args.cuenta))
    except ValueError as error:
        sys.exit(str(error))
    for s in sorted(statements, key=lambda s: s["cut"]):
        print(f"Corte {s['cut']}: {len(s['rows'])} movimientos, suma igual a la del banco. "
              f"Pago para no generar intereses {money(s['due'])}")
    print(f"\nCoinciden en monto y fecha cercana: {len(result['matched'])}")
    show("Está en el banco y no en la app", [line(r) for r in result["bank_only"]])
    show("Está en la app y no en el banco", [f"{line(r)} ({r['type']})" for r in result["app_only"]])
    show("El monto no coincide", [f"banco {line(b)} | app {line(a)}" for b, a in result["amount"]])
    show("Mismo monto, fecha lejana", [f"banco {line(b)} | app {line(a)}" for b, a in result["far"]])
    show("Cargo y devolución que se cancelan", [f"{where} {line(a)} | {line(b)}" for where, a, b in result["canceled"]])
    show("Uno equivale a varios", [f"{line(one)} = " + " + ".join(line(m) for m in many)
                                   for one, many in result["grouped"]])
    show("Últimos días del corte: quizá entra en el siguiente", [line(r) for r in result["next_cut"]])


if __name__ == "__main__":
    main()
