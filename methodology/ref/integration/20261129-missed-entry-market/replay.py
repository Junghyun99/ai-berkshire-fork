"""Compare the unfilled first tranches with their frozen local benchmarks."""
import csv
from collections import defaultdict
from decimal import Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent


def read(path):
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def gross_pct(opening, closing, dividend):
    return 100 * ((Decimal(closing) + dividend) / Decimal(opening) - 1)


def eligible(events, start, end):
    return sum((Decimal(e["amount"]) for e in events if start < e["ex_date"] <= end), Decimal(0))


def replay():
    first = ROOT / "20261128-first-five"
    cases = [r for r in read(first / "results.csv") if r["status"] == "종가 미도달"]
    coverage = {r["id"]: r for r in read(ROOT / "20261128-ledger-coverage/coverage.csv")}
    bars = {(r["ticker"], r["date"]): r for r in read(first / "bars.csv")}
    market = {(r["symbol"], r["date"]): r for r in read(HERE / "market.csv")}
    events = defaultdict(list)
    for row in read(HERE / "dividends.csv"):
        events[row["instrument"]].append(row)
    results = []
    for case in cases:
        item = coverage[case["id"]]
        stock = item["ticker"]
        etf = item["benchmark"].split(".")[0]
        start, end = case["start"], case["fifth"]
        assert stock in events and etf in events
        sd, md = (eligible(events[s], start, end) for s in (stock, etf))
        s = gross_pct(bars[stock, start]["open"], bars[stock, end]["close"], sd)
        m = gross_pct(market[etf, start]["open"], market[etf, end]["close"], md)
        results.append(dict(id=case["id"], start=start, end=end, ticker=stock, etf=etf,
                            stock_div=sd, etf_div=md, stock_pct=round(s, 4),
                            market_pct=round(m, 4), stock_minus_market_pp=round(s-m, 4),
                            cash_minus_stock_pp=round(-s, 4), cash_minus_market_pp=round(-m, 4)))
    assert len(results) == len({row["id"] for row in results}) == 19
    with (HERE / "results.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=results[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(results)


if __name__ == "__main__":
    replay()
