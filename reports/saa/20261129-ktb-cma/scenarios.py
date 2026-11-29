"""Reproduce 10-year conditional nominal KRW returns (Python 3, standard library)."""
from math import isclose

YEARS = 10
TRADE_COST = 0.001  # Common research assumption on entry and exit.
KR_DIV = (80 + 446 + 183 + 136) / 73140
US_DIV = 7.5827 / 716.70
KR_YIELD = 0.03761
US_YIELD = 0.048


def annualize(wealth):
    return wealth ** (1 / YEARS) - 1


def equity_wealth(dividend, growth, terminal_multiple_ratio):
    # Annual dividend reinvestment at a constant proportional yield.
    return ((1 + growth) * (1 + dividend)) ** YEARS * terminal_multiple_ratio


def par_bond_price(coupon, remaining_years, market_yield):
    coupons = sum(coupon / (1 + market_yield) ** n
                  for n in range(1, remaining_years + 1))
    return coupons + (1 + market_yield) ** -remaining_years


def bond_wealth(start_yield, tenor, shift):
    # Annual par coupon. Reprice after first coupon, then roll at new flat yield.
    new_yield = start_yield + shift
    first_year = start_yield + par_bond_price(start_yield, tenor - 1, new_yield)
    return first_year * (1 + new_yield) ** (YEARS - 1)


def net_rate(wealth, fx_ratio=1):
    return annualize(wealth * fx_ratio * (1 - TRADE_COST) ** 2)


def rows():
    return {
        "KOSPI 200": [net_rate(equity_wealth(KR_DIV, g, m))
                      for g, m in EQUITY_CASES],
        "S&P 500": [net_rate(equity_wealth(US_DIV, g, m))
                    for g, m in EQUITY_CASES],
        "한국 10년": [net_rate(bond_wealth(KR_YIELD, 10, s)) for s in SHIFTS],
        "미국 7~10년": [net_rate(bond_wealth(US_YIELD, 8, s)) for s in SHIFTS],
    }


EQUITY_CASES = [(0.02, 0.8), (0.045, 1), (0.07, 1.2)]
SHIFTS = [-0.01, 0, 0.01]


if __name__ == "__main__":
    for y, tenor in [(KR_YIELD, 10), (US_YIELD, 8)]:
        assert isclose(par_bond_price(y, tenor, y), 1)
        assert isclose(bond_wealth(y, tenor, 0), (1 + y) ** YEARS)
    assert isclose(equity_wealth(0, 0, 1), 1)
    assert isclose((1 + net_rate(1, 0.9)) ** YEARS, 0.9 * (1 - TRADE_COST) ** 2)
    results = rows()
    for label, rates in results.items():
        print(label, *(f"{100 * rate:.2f}%" for rate in rates))
    for label in ("S&P 500", "미국 7~10년"):
        base = results[label][1]
        print(label, "FX", *(f"{100 * ((1 + base) * fx ** (1 / YEARS) - 1):.2f}%"
                              for fx in (0.9, 1, 1.1)))
    kr = results["한국 10년"][1]
    us = results["미국 7~10년"][1]
    print("Bond FX break-even", f"{100 * (((1 + kr) / (1 + us)) ** YEARS - 1):.2f}%")
