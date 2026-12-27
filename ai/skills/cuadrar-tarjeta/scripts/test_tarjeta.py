"""Checks tarjeta.py on an invented statement.

Run: python3 -m unittest discover -s ai/skills/cuadrar-tarjeta/scripts
"""
import unittest
from datetime import date

import tarjeta

STATEMENT = """
   Periodo:          13-ENE-2030 al 12-FEB-2030
   Fecha de corte:                  12-FEB-2030
 Adeudo del periodo anterior       $500.00  Monto de intereses pagados
 PAGO PARA NO GENERAR INTERESES2   $1,380.50  0.3% Sin IVA
   Saldo cargos a meses:   $0.00
   DESGLOSE DE MOVIMIENTOS
 14-ENE-2030 15-ENE-2030 TIENDA UNO MX                     +$1,000.50
 20-ENE-2030 21-ENE-2030 SERVICIO EN DOLARES               +$180.00
   01/20/30 10.0000 USD RT 18.0000
 01-FEB-2030 01-FEB-2030 PAGO TDC POR SPEI
   Transferencia
   000BANCO / CLABE 000000000000000000     -$500.00
 10-FEB-2030 11-FEB-2030 FARMACIA                          +$200.00
   Total cargos +$1,380.50
   Total abonos   -$500.00
"""


def row(day, cents, name="x", **extra):
    return {"date": date.fromisoformat(day), "name": name, "cents": cents, "type": "expense", "statement": None, **extra}


def statement(*rows, start="2030-01-13", cut="2030-02-12", previous=0, due=0):
    return {"start": date.fromisoformat(start), "end": date.fromisoformat(cut), "cut": date.fromisoformat(cut),
            "previous": previous, "due": due, "rows": list(rows)}


class Parse(unittest.TestCase):
    def test_reads_charges_and_a_payment_on_several_lines(self):
        parsed = tarjeta.parse(STATEMENT)
        self.assertEqual([r["cents"] for r in parsed["rows"]], [100050, 18000, -50000, 20000])
        self.assertEqual(parsed["cut"], date(2030, 2, 12))

    def test_stops_when_a_charge_is_missing(self):
        with self.assertRaisesRegex(ValueError, "cargos"):
            tarjeta.parse(STATEMENT.replace("10-FEB-2030 11-FEB-2030 FARMACIA                          +$200.00\n", "\n"))

    def test_stops_when_a_charge_has_no_amount(self):
        with self.assertRaisesRegex(ValueError, "sin monto"):
            tarjeta.parse(STATEMENT.replace("TIENDA UNO MX                     +$1,000.50", "TIENDA UNO MX"))


class AppRows(unittest.TestCase):
    def test_signs_are_those_of_the_debt(self):
        base = {"date": "2030-01-20", "name": "x", "cents": 100, "account": "Tarjeta", "to_account": None}
        items = [
            {**base, "type": "expense"},
            {**base, "type": "income"},
            {**base, "type": "adjustment", "cents": -100},
            {**base, "type": "transfer", "account": "Banco", "to_account": "Tarjeta"},
            {**base, "type": "transfer", "to_account": "Banco"},
        ]
        rows = tarjeta.app_rows([{"results": items}], "Tarjeta")
        self.assertEqual([r["cents"] for r in rows], [100, -100, 100, -100, 100])


class Compare(unittest.TestCase):
    def test_what_is_only_on_one_side(self):
        result = tarjeta.compare([statement(row("2030-01-14", 5000, "seguro"))], [row("2030-01-25", 7000, "otra tarjeta")])
        self.assertEqual([r["name"] for r in result["bank_only"]], ["seguro"])
        self.assertEqual([r["name"] for r in result["app_only"]], ["otra tarjeta"])

    def test_a_repeated_charge_needs_two_in_the_app(self):
        twice = statement(row("2030-01-14", 5000), row("2030-01-14", 5000))
        result = tarjeta.compare([twice], [row("2030-01-14", 5000)])
        self.assertEqual((len(result["matched"]), len(result["bank_only"])), (1, 1))

    def test_different_amount(self):
        result = tarjeta.compare([statement(row("2030-01-14", 10050))], [row("2030-01-14", 10000)])
        self.assertEqual((len(result["amount"]), result["bank_only"], result["app_only"]), (1, [], []))

    def test_fee_and_tax_equal_one_in_the_app(self):
        result = tarjeta.compare([statement(row("2030-01-14", 69500), row("2030-01-14", 11120))], [row("2030-01-14", 80620)])
        self.assertEqual((len(result["grouped"]), result["bank_only"]), (1, []))

    def test_refund_cancels_its_charge(self):
        result = tarjeta.compare([statement(row("2030-01-14", 5000), row("2030-01-24", -5000))], [])
        self.assertEqual((len(result["canceled"]), result["bank_only"]), (1, []))

    def test_last_days_may_enter_the_next_cut(self):
        result = tarjeta.compare([statement()], [row("2030-02-11", 5000)])
        self.assertEqual((len(result["next_cut"]), result["app_only"]), (1, []))

    def test_a_purchase_moved_to_the_next_cut_is_not_missing(self):
        moved = row("2030-01-20", 5000, statement=date(2030, 3, 12))
        self.assertEqual(tarjeta.compare([statement()], [moved])["app_only"], [])

    def test_stops_when_a_statement_is_missing(self):
        january = statement(due=100)
        march = statement(start="2030-03-13", cut="2030-04-12", previous=100)
        with self.assertRaisesRegex(ValueError, "falta un estado"):
            tarjeta.compare([january, march], [])


if __name__ == "__main__":
    unittest.main()
