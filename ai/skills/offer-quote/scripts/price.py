#!/usr/bin/env python3
"""Every number of references/pricing.md, computed with Decimal so quotes stay consistent.

Usage: python3 price.py --input numbers.json   (or JSON on stdin)

Input (MXN unless the key says USD):
{
  "fx": 18.50,                                  # Banxico FIX of the quote date
  "leaks_mxn_per_year": {"A": 46800, "B": 108000},
  "market_implementation_usd": 3000,            # top of the market range, references/market.md
  "market_monthly_usd": 150,                    # top of the market range, references/market.md
  "implementation_hours": 47,                   # the task list the user corrected
  "bonus_hours": 7,                             # the hours the chosen bonuses take
  "support_hours_per_month": 2,                 # this client's support, references/pricing.md
  "platform_hours_per_month": 6,                # shared platform upkeep, all clients together
  "platform_clients": 5,                        # clients on the platform with this one; below 5 counts as 5
  "infra_usd_per_month": 1,                     # the seller's hosting share for this client
  "client_third_party_usd_per_month": 104.80,   # AI + Meta templates and replies, paid by the client directly
  "approved": {"implementation_usd": 4500, "monthly_usd": 250},   # optional: the user's price
  "value_stack": [{"name": "Panel web", "hours": 60}, {"name": "Fuga B", "mxn": 108000}],  # optional
  "guarantee_unit_value_mxn": 700,              # optional: value of one unit of the guarantee metric
  "product_hours": 256,                         # optional: hours spent building the reusable product
  "rate_usd": 45, "overhead": 1.3               # optional overrides
}

Output: JSON with L, the rule's price and the candidate that set it, the price in force, cost,
margin, extra-hour rate, third-party costs, payback, first-year cost, value stack, guarantee target,
product recovery, and warnings. Money is a string: USD in cents, MXN in whole pesos.
"""
import argparse
import json
import sys
from decimal import ROUND_CEILING, ROUND_HALF_UP, Decimal

MARKET_PREMIUM = Decimal("1.3")
TARGET_MARGIN = Decimal("0.30")
IMPLEMENTATION_STEP_USD = Decimal("500")
MONTHLY_STEP_USD = Decimal("50")
EXTRA_HOUR_STEP_USD = Decimal("5")
MIN_PLATFORM_CLIENTS = Decimal("5")
RECOVERED_SHARE_OF_L = Decimal("0.5")
PAYBACK_LIMIT_MONTHS = Decimal("24")
DEFAULT_RATE_USD = Decimal("45")
DEFAULT_OVERHEAD = Decimal("1.3")

REQUIRED = (
    "fx",
    "leaks_mxn_per_year",
    "market_implementation_usd",
    "market_monthly_usd",
    "implementation_hours",
    "bonus_hours",
    "support_hours_per_month",
    "platform_hours_per_month",
    "platform_clients",
    "infra_usd_per_month",
    "client_third_party_usd_per_month",
)


def amount(value, field):
    if isinstance(value, bool) or not isinstance(value, (int, float, str, Decimal)):
        raise ValueError(f"{field} must be a number")
    number = Decimal(str(value))
    if not number.is_finite() or number < 0:
        raise ValueError(f"{field} must be a finite number >= 0")
    return number


def round_to_step(value, step):
    return (value / step).quantize(Decimal("1"), rounding=ROUND_HALF_UP) * step


def usd(value):
    return str(value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def mxn(value):
    return str(value.quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def percent(value):
    return str((value * 100).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP))


def rule_price(market, cost, step):
    """The higher of market x premium and cost / (1 - margin), rounded to its step."""
    from_market = market * MARKET_PREMIUM
    from_cost = cost / (1 - TARGET_MARGIN)
    driver = "cost" if from_cost > from_market else "market"
    return round_to_step(max(from_market, from_cost), step), driver, from_market, from_cost


def margin(price, cost):
    return percent((price - cost) / price) if price > 0 else None


def calculate(data):
    missing = [key for key in REQUIRED if key not in data]
    if missing:
        raise ValueError(f"missing: {', '.join(missing)}; ask the user, the offer runs on real numbers only")

    fx = amount(data["fx"], "fx")
    if fx == 0:
        raise ValueError("fx must be greater than 0")
    rate = amount(data.get("rate_usd", DEFAULT_RATE_USD), "rate_usd")
    overhead = amount(data.get("overhead", DEFAULT_OVERHEAD), "overhead")
    loaded_rate = rate * overhead

    leaks = data["leaks_mxn_per_year"]
    if not isinstance(leaks, dict) or not leaks:
        raise ValueError("leaks_mxn_per_year must map each leak to its yearly MXN amount")
    leak_l = sum((amount(v, f"leak {k}") for k, v in leaks.items()), Decimal(0))

    implementation_cost = (
        amount(data["implementation_hours"], "implementation_hours") + amount(data["bonus_hours"], "bonus_hours")
    ) * loaded_rate
    platform_clients = max(amount(data["platform_clients"], "platform_clients"), MIN_PLATFORM_CLIENTS)
    monthly_cost = (
        amount(data["support_hours_per_month"], "support_hours_per_month") * loaded_rate
        + amount(data["platform_hours_per_month"], "platform_hours_per_month") * loaded_rate / platform_clients
        + amount(data["infra_usd_per_month"], "infra_usd_per_month")
    )

    rule_implementation, implementation_driver, implementation_market, implementation_from_cost = rule_price(
        amount(data["market_implementation_usd"], "market_implementation_usd"), implementation_cost, IMPLEMENTATION_STEP_USD
    )
    rule_monthly, monthly_driver, monthly_market, monthly_from_cost = rule_price(
        amount(data["market_monthly_usd"], "market_monthly_usd"), monthly_cost, MONTHLY_STEP_USD
    )

    approved = data.get("approved") or {}
    implementation = amount(approved.get("implementation_usd", rule_implementation), "approved.implementation_usd")
    monthly = amount(approved.get("monthly_usd", rule_monthly), "approved.monthly_usd")
    implementation_mxn = implementation * fx
    monthly_mxn = monthly * fx

    third_party = amount(data["client_third_party_usd_per_month"], "client_third_party_usd_per_month")
    third_party_mxn = third_party * fx

    warnings = []
    if implementation < implementation_cost:
        warnings.append("implementation_below_cost: the price loses money, report both numbers to the user")
    if monthly < monthly_cost:
        warnings.append("monthly_below_cost: the price loses money, report both numbers to the user")

    recovery = leak_l * RECOVERED_SHARE_OF_L / 12 - monthly_mxn - third_party_mxn
    payback = {"monthly_recovery_mxn": mxn(recovery), "months": None, "yearly_after_mxn": None}
    if recovery <= 0:
        warnings.append("payback_fails: recovery is zero or less; poor fit unless a real leak was left out")
    else:
        months = implementation_mxn / recovery
        payback["months"] = str(months.quantize(Decimal("0.1"), rounding=ROUND_HALF_UP))
        payback["yearly_after_mxn"] = mxn(recovery * 12)
        if months > PAYBACK_LIMIT_MONTHS:
            warnings.append("payback_fails: over 24 months; poor fit unless a real leak was left out")

    result = {
        "L_mxn": mxn(leak_l),
        "rule": {
            "implementation_usd": usd(rule_implementation),
            "monthly_usd": usd(rule_monthly),
            "set_by": {"implementation": implementation_driver, "monthly": monthly_driver},
            "candidates": {
                "implementation": {"market_usd": usd(implementation_market), "cost_usd": usd(implementation_from_cost)},
                "monthly": {"market_usd": usd(monthly_market), "cost_usd": usd(monthly_from_cost)},
            },
        },
        "price": {
            "source": "approved" if approved else "rule",
            "implementation_usd": usd(implementation),
            "implementation_mxn": mxn(implementation_mxn),
            "monthly_usd": usd(monthly),
            "monthly_mxn": mxn(monthly_mxn),
        },
        "cost": {"implementation_usd": usd(implementation_cost), "monthly_usd": usd(monthly_cost)},
        "margin_percent": {"implementation": margin(implementation, implementation_cost), "monthly": margin(monthly, monthly_cost)},
        "extra_hour_usd": usd(round_to_step(loaded_rate / (1 - TARGET_MARGIN), EXTRA_HOUR_STEP_USD)),
        "client_third_party": {"usd_per_month": usd(third_party), "mxn_per_month": mxn(third_party_mxn)},
        "payback": payback,
        "first_year_mxn": mxn(implementation_mxn + 12 * monthly_mxn),
        "warnings": warnings,
    }

    if "value_stack" in data:
        items = []
        for index, item in enumerate(data["value_stack"]):
            name = item.get("name", f"item {index + 1}")
            if ("hours" in item) == ("mxn" in item):
                raise ValueError(f"value_stack {name}: give either hours or mxn")
            value = amount(item["hours"], name) * rate * fx if "hours" in item else amount(item["mxn"], name)
            items.append({"name": name, "mxn": mxn(value)})
        total = sum((Decimal(i["mxn"]) for i in items), Decimal(0))
        result["value_stack"] = {"items": items, "total_mxn": mxn(total)}

    if "guarantee_unit_value_mxn" in data:
        unit = amount(data["guarantee_unit_value_mxn"], "guarantee_unit_value_mxn")
        if unit == 0:
            raise ValueError("guarantee_unit_value_mxn must be greater than 0")
        outlay = monthly_mxn + third_party_mxn
        result["guarantee_target_units"] = int((outlay / unit).quantize(Decimal("1"), rounding=ROUND_CEILING))

    if "product_hours" in data:
        product_value = amount(data["product_hours"], "product_hours") * rate
        margin_usd = implementation - implementation_cost
        clients = (product_value / margin_usd).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP) if margin_usd > 0 else None
        result["product_recovery"] = {
            "value_usd": usd(product_value),
            "margin_per_client_usd": usd(margin_usd),
            "clients": str(clients) if clients is not None else None,
        }

    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--input", help="JSON input file; defaults to stdin")
    args = parser.parse_args()
    try:
        if args.input:
            with open(args.input, encoding="utf-8") as handle:
                data = json.load(handle)
        else:
            data = json.load(sys.stdin)
        print(json.dumps(calculate(data), ensure_ascii=False, indent=2))
    except (ValueError, KeyError, TypeError, AttributeError, ArithmeticError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
