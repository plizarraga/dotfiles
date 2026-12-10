"""Run: python3 -m unittest discover -s <skill>/scripts"""
import unittest

from price import calculate


def example():
    """The numbers of assets/example-offer.md: the script and the example must agree."""
    return {
        "fx": 18.50,
        "leaks_mxn_per_year": {"A": 46800, "B": 108000, "C": 182000},
        "market_implementation_usd": 3000,
        "market_monthly_usd": 150,
        "implementation_hours": 47,
        "bonus_hours": 7,
        "support_hours_per_month": 2,
        "platform_hours_per_month": 6,
        "platform_clients": 5,
        "infra_usd_per_month": 1,
        "client_third_party_usd_per_month": 104.80,
        "value_stack": [
            {"name": "Asistente", "mxn": 108000},
            {"name": "Agenda", "mxn": 46800},
            {"name": "Confirmación", "mxn": 182000},
            {"name": "Panel web", "hours": 60},
            {"name": "Revisión diaria", "hours": 5},
            {"name": "Reporte a 90 días", "hours": 2},
        ],
        "guarantee_unit_value_mxn": 700,
    }


class ExampleOfferTests(unittest.TestCase):
    def setUp(self):
        self.result = calculate(example())

    def test_rule_price_matches_the_example(self):
        self.assertEqual(self.result["L_mxn"], "336800")
        rule = self.result["rule"]
        self.assertEqual((rule["implementation_usd"], rule["monthly_usd"]), ("4500.00", "250.00"))
        self.assertEqual(rule["set_by"], {"implementation": "cost", "monthly": "cost"})
        self.assertEqual(self.result["price"]["implementation_mxn"], "83250")
        self.assertEqual(self.result["first_year_mxn"], "138750")

    def test_cost_and_margin_match_the_example(self):
        self.assertEqual(self.result["cost"], {"implementation_usd": "3159.00", "monthly_usd": "188.20"})
        self.assertEqual(self.result["margin_percent"], {"implementation": "29.8", "monthly": "24.7"})
        self.assertEqual(self.result["extra_hour_usd"], "85.00")

    def test_payback_matches_the_example(self):
        self.assertEqual(
            self.result["payback"],
            {"monthly_recovery_mxn": "7470", "months": "11.1", "yearly_after_mxn": "89634"},
        )

    def test_value_stack_and_guarantee_match_the_example(self):
        self.assertEqual(self.result["value_stack"]["total_mxn"], "392578")
        self.assertEqual(self.result["guarantee_target_units"], 10)
        self.assertEqual(self.result["client_third_party"]["mxn_per_month"], "1939")
        self.assertEqual(self.result["warnings"], [])


class RuleTests(unittest.TestCase):
    def test_market_sets_the_price_when_the_cost_is_low(self):
        data = example()
        data["implementation_hours"] = 20
        data["bonus_hours"] = 0
        rule = calculate(data)["rule"]
        self.assertEqual((rule["implementation_usd"], rule["set_by"]["implementation"]), ("4000.00", "market"))

    def test_bonus_hours_raise_the_cost_and_the_price(self):
        data = example()
        data["bonus_hours"] = 25
        self.assertEqual(calculate(data)["rule"]["implementation_usd"], "6000.00")

    def test_platform_share_counts_at_least_five_clients(self):
        data = example()
        data["platform_clients"] = 1
        self.assertEqual(calculate(data)["cost"]["monthly_usd"], "188.20")
        data["platform_clients"] = 30
        result = calculate(data)
        self.assertEqual((result["cost"]["monthly_usd"], result["rule"]["monthly_usd"]), ("129.70", "200.00"))

    def test_approved_price_replaces_the_rule(self):
        data = example()
        data["approved"] = {"implementation_usd": 5000}
        price = calculate(data)["price"]
        self.assertEqual((price["source"], price["implementation_usd"], price["monthly_usd"]), ("approved", "5000.00", "250.00"))

    def test_approved_price_below_cost_warns(self):
        data = example()
        data["approved"] = {"implementation_usd": 3000}
        self.assertTrue(calculate(data)["warnings"][0].startswith("implementation_below_cost"))

    def test_slow_payback_is_a_poor_fit(self):
        data = example()
        data["leaks_mxn_per_year"] = {"A": 200000}
        self.assertTrue(calculate(data)["warnings"][0].startswith("payback_fails: over 24"))

    def test_no_recovery_warns_without_months(self):
        data = example()
        data["leaks_mxn_per_year"] = {"A": 100000}
        result = calculate(data)
        self.assertIsNone(result["payback"]["months"])
        self.assertTrue(any(w.startswith("payback_fails: recovery") for w in result["warnings"]))


class ProductRecoveryTests(unittest.TestCase):
    def test_clients_to_recover_the_product(self):
        data = example()
        data["product_hours"] = 256
        self.assertEqual(
            calculate(data)["product_recovery"],
            {"value_usd": "11520.00", "margin_per_client_usd": "1341.00", "clients": "8.6"},
        )

    def test_no_margin_means_no_recovery(self):
        data = example()
        data["approved"] = {"implementation_usd": 2000}
        data["product_hours"] = 256
        self.assertIsNone(calculate(data)["product_recovery"]["clients"])


class InputTests(unittest.TestCase):
    def test_missing_number_is_refused(self):
        data = example()
        del data["market_monthly_usd"]
        with self.assertRaisesRegex(ValueError, "missing: market_monthly_usd"):
            calculate(data)

    def test_negative_number_is_refused(self):
        data = example()
        data["support_hours_per_month"] = -1
        with self.assertRaises(ValueError):
            calculate(data)

    def test_stack_item_needs_exactly_one_value(self):
        data = example()
        data["value_stack"] = [{"name": "Panel", "hours": 60, "mxn": 1000}]
        with self.assertRaises(ValueError):
            calculate(data)


if __name__ == "__main__":
    unittest.main()
