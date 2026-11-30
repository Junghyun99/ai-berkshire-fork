"""Four-asset benchmark; month-end decisions and next common close execution."""
import argparse
import calendar
import csv
import hashlib
import json
import sys
from bisect import bisect_right
from datetime import date, datetime
from pathlib import Path
from statistics import mean
from zoneinfo import ZoneInfo

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "tools"))
from saa_backtest import performance
from saa_korea_rebuild import issuer_prices, naver_prices, reconstruct

ASSETS = ("069500.KS", "SPY", "148070.KS", "IEF")
TARGET = 0.25


def read_inputs(root):
    src = root / "supplement/raw"
    raw = root / "original/raw"
    files = [src / "kodex-standard.xls", root / "experiment/inputs/dividend-ledger.json",
             src / "naver-bond-adjusted.txt", raw / "fred/DEXKOUS.csv",
             root / "experiment/inputs/rates.csv"]
    kr = dict(reconstruct(issuer_prices(files[0]), json.loads(files[1].read_text()),
                          convention="exdate_close_cash"))
    bond = naver_prices(files[2].read_text())
    with files[3].open() as stream:
        fx = {r["observation_date"]: float(r["DEXKOUS"]) for r in csv.DictReader(stream)
              if r["DEXKOUS"] not in ("", ".")}
    with files[4].open() as stream:
        rates = {r["month"]: float(r["krw_rf_proxy"]) for r in csv.DictReader(stream)}
    markets = [kr, None, bond, None]
    for idx in (1, 3):
        path = raw / "yahoo" / (ASSETS[idx] + ".json")
        files.append(path)
        j = json.loads(path.read_text())["chart"]["result"][0]
        tz = ZoneInfo(j["meta"]["exchangeTimezoneName"])
        markets[idx] = {datetime.fromtimestamp(t, tz).date().isoformat(): v
                        for t, v in zip(j["timestamp"], j["indicators"]["adjclose"][0]["adjclose"], strict=True)
                        if v is not None}
    hashes = {str(f.relative_to(root)): hashlib.sha256(f.read_bytes()).hexdigest() for f in files}
    return markets, fx, rates, hashes


def schedule(markets, fx):
    series = markets + [fx]
    dates = [sorted(s) for s in series]
    common = sorted(set.intersection(*(set(s) for s in series)))

    def marks(day):
        values = []
        for keys, observations in zip(dates, series):
            idx = bisect_right(keys, day) - 1
            if idx < 0 or (date.fromisoformat(day) - date.fromisoformat(keys[idx])).days > 7:
                raise ValueError(f"Missing recent price on {day}")
            values.append(observations[keys[idx]])
        kr, spy, bond, ief, usd = values
        return (kr, spy * usd, bond, ief * usd)

    periods = []
    for year in range(2017, 2027):
        for month in range(1, 13):
            label = f"{year}-{month:02}"
            if label > "2026-09":
                break
            end = f"{label}-{calendar.monthrange(year, month)[1]}"
            first = common[bisect_right(common, label + "-00")]
            if first[:7] != label:
                raise ValueError(f"No common execution date for {label}")
            periods.append((label, first, marks(first), marks(end)))
    return marks("2016-12-31"), periods


def breach(weights):
    return any(w < 0.20 - 1e-12 or w > 0.30 + 1e-12 for w in weights)


def replay(initial, periods, rates, rule, bps):
    units = [TARGET / price for price in initial]
    previous_nav = 1.0
    returns, turnover, risk_free, deviations, trades = [], [], [], [], []
    outside = 0
    pending = None
    for month, first, opening, closing in periods:
        traded = 0.0
        if pending is not None:
            holdings = [u * px for u, px in zip(units, opening)]
            nav = sum(holdings)
            traded = sum(abs(v / nav - TARGET) for v in holdings)
            available = nav * (1 - traded * bps / 10000)
            units = [TARGET * available / px for px in opening]
            trades.append({"signal": pending, "execution": first})
        holdings = [u * px for u, px in zip(units, closing)]
        nav = sum(holdings)
        weights = [v / nav for v in holdings]
        outside += int(breach(weights))
        deviations.append(max(abs(w - TARGET) for w in weights))
        trigger = month.endswith("-12") if rule == "annual" else breach(weights)
        pending = month if trigger else None
        returns.append(nav / previous_nav - 1)
        previous_nav = nav
        turnover.append(traded)
        risk_free.append(rates[month])
    # Trading costs already reduced wealth on the execution date.
    scores = performance(returns, turnover, 0, risk_free)
    return {k: scores[k] for k in ("cagr", "mdd", "sortino_rf_proxy", "sharpe_rf_proxy",
                                    "total_turnover", "months")} | {
        "trades": trades, "outside_months": outside, "mean_max_drift": mean(deviations),
        "peak_max_drift": max(deviations), "pending_at_end": pending}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("snapshot", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    markets, fx, rates, hashes = read_inputs(args.snapshot)
    initial, periods = schedule(markets, fx)
    results = {str(cost): {rule: replay(initial, periods, rates, rule, cost)
                           for rule in ("annual", "band")} for cost in (0, 10, 30)}
    args.output.write_text(json.dumps({"hashes": hashes, "results": results}, indent=2) + "\n")


if __name__ == "__main__":
    main()
