"""Run from the repository with PYTHONPATH=tools and the archived rebuild ZIP."""
import ast
import csv
import io
import json
import sys
from datetime import datetime
from zipfile import ZipFile
from zoneinfo import ZoneInfo

from saa_backtest import backtest

BOND = "KR_TREASURY10Y"
# Kiwoom record-year distributions confirmed on the issuer's 148070 product page.
DISTRIBUTIONS = {2018: 2500, 2019: 2900, 2020: 2300, 2022: 1200,
                 2023: 3500, 2024: 4000, 2025: 3742}
BENCHMARK = {"2026-07": 108402.60 / 109644.57 - 1,
             "2026-08": 108418.42 / 108402.60 - 1}
METRICS = ("cagr", "mdd", "sharpe_rf_proxy", "sortino_rf_proxy")


def seoul_day(timestamp):
    return datetime.fromtimestamp(timestamp, ZoneInfo("Asia/Seoul")).date().isoformat()


def reconstruct(archive):
    quote = json.loads(archive.read("original/raw/yahoo/148070.KS.json"))["chart"]["result"][0]
    closes = {seoul_day(t): p for t, p in zip(quote["timestamp"],
              quote["indicators"]["quote"][0]["close"], strict=True) if p is not None}
    events = quote["events"]["dividends"].values()
    observations = ast.literal_eval(archive.read("supplement/raw/naver-bond-adjusted.txt").decode().strip())
    dates = sorted(datetime.strptime(r[0], "%Y%m%d").date().isoformat() for r in observations[1:])
    rebuilt = {}
    for year, cash in DISTRIBUTIONS.items():
        month = f"{year}-12"
        start = max(d for d in dates if d.startswith(f"{year}-11"))
        end = max(d for d in dates if d.startswith(month))
        event, = [e for e in events if seoul_day(e["date"]).startswith(month)]
        ex = seoul_day(event["date"])
        assert event["amount"] == cash and ex in dates
        rebuilt[month] = closes[end] / closes[start] * (1 + cash / closes[ex]) - 1
    return rebuilt


def run(path):
    with ZipFile(path) as archive:
        def rows(name):
            return list(csv.DictReader(io.StringIO(archive.read("experiment/inputs/" + name).decode())))
        archive_result = json.loads(archive.read("experiment/results-full.json"))["universes"]["five_asset"]
        assets = archive_result["assets"]
        panel = {asset: {} for asset in assets}
        for row in rows("monthly_returns.csv"):
            if row["asset_id"] in panel:
                panel[row["asset_id"]][row["month"]] = float(row["return_krw"])
        rates = {r["month"]: float(r["krw_rf_proxy"]) for r in rows("rates.csv")}
        months = sorted(set(rates).intersection(*panel.values()))
        payouts = reconstruct(archive)
    assert len(months) == 179 and set(payouts | BENCHMARK) <= set(months)
    for month, value in sorted((payouts | BENCHMARK).items()):
        print(month, "replacement_minus_proxy_bp", round((value - panel[BOND][month]) * 10000, 5))
    for label, changes in [("baseline", {}), ("benchmark", BENCHMARK),
                           ("distributions", payouts), ("combined", payouts | BENCHMARK)]:
        data = [[changes.get(m, panel[a][m]) if a == BOND else panel[a][m]
                 for a in assets] for m in months]
        result = backtest(months, assets, data, lookback=60, rebalance=12, cost_bps=10,
                          seed=17, grid_count=2500, risk_free=[rates[m] for m in months],
                          signal_lag=2, include_series=True, include_initial_cost=False)
        for name, s in result["strategies"].items():
            if label == "baseline":
                old = archive_result["strategies"][name]
                assert s["rebalance_targets"] == old["rebalance_targets"]
                assert max(abs(x-y) for x,y in zip(s["gross_returns"],old["gross_returns"],strict=True)) < 1e-10
                assert all(abs(s[k]-old[k]) < 1e-10 for k in METRICS)
            if name in ("equal", "risk_parity"):
                print(label, name, *(round(s[k], 9) for k in METRICS))


if __name__ == "__main__":
    run(sys.argv[1])
