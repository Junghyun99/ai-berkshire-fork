"""Import 3m trend signals and advance research candidates using published evidence."""
import argparse
import csv
import json
import os
import re
from datetime import date
from pathlib import Path
from tempfile import NamedTemporaryFile
from urllib.parse import quote, urlencode
from urllib.request import Request, urlopen

from screening_report import read_screen

ROOT = Path(__file__).resolve().parents[1]
STATE = ROOT / "inbox/trend.json"
REPO = "teams-jh/give-me-the-money"
PASS = {"통과", "면제 통과"}


def fetch(url):
    with urlopen(Request(url, headers={"User-Agent": "ai-berkshire-trend-inbox"}), timeout=40) as resp:
        return json.load(resp)


def api(path):
    return fetch(f"https://api.github.com/repos/{REPO}/{path}")


def ingest(state, market, doc, url, stamp):
    config = doc["config"]
    if doc["market"] != market or config["market"] != market or len(doc["results"]) != doc["result_count"]:
        raise ValueError(f"Invalid market or result count: {url}")
    if "3m" not in config["periods"]:
        return
    period = config["periodConfigs"]["3m"]
    if period["slopeFilter"] != "negative" or not config["patternFilter"]["enabled"]:
        raise ValueError(f"Unexpected upstream 3m strategy: {url}")
    for row in doc["results"]:
        stat = row["periodStats"].get("3m")
        if not stat or stat["breakoutCount"] < 1 or stat["slope"] >= 0:
            continue
        symbol = row["ticker"].upper()
        ticker = re.sub(r"\.(KS|KQ)$", "", symbol) if market == "kr" else symbol
        key = f"{market.upper()}:{ticker}"
        item = state["items"].setdefault(key, {
            "market": market.upper(), "ticker": ticker, "symbol": symbol, "name": row["name"],
            "status": "pending", "first_seen": stamp, "first_source": url,
        })
        item.update(last_seen=stamp, last_source=url)


def sync_market(state, market, head):
    folder = f"src/db/{market}/trend_sim"
    cursor = state["cursors"].get(market)
    commits = []
    page = 1
    while True:
        query = urlencode(dict(sha=head, path=folder, per_page=30, page=page))
        batch = [r["sha"] for r in api(f"commits?{query}")]
        if cursor in batch:
            commits.extend(batch[:batch.index(cursor)])
            break
        if not batch:
            if cursor:
                raise ValueError(f"{market}: saved cursor missing in upstream history")
            break
        commits.extend(batch)
        if not cursor:
            # Bootstrap from the newest source revision containing a 3m publication.
            for sha in batch:
                if read_commit(state, market, folder, sha):
                    state["cursors"][market] = commits[0]
                    return
        page += 1
    if cursor:
        for sha in reversed(commits):
            read_commit(state, market, folder, sha)
        if commits:
            state["cursors"][market] = commits[0]


def read_commit(state, market, folder, sha):
    matched = False
    page = 1
    while True:
        files = api(f"commits/{sha}?per_page=100&page={page}")["files"]
        for change in files:
            path = change["filename"]
            match = re.fullmatch(re.escape(folder) + rf"/sim_{market}_([a-z0-9+]+)_([0-9]{{8}})\.json", path)
            if not match or "3m" not in match[1].split("+") or change["status"] == "removed":
                continue
            url = f"https://raw.githubusercontent.com/{REPO}/{sha}/{quote(path)}"
            stamp = match[2]
            iso = date.fromisoformat(f"{stamp[:4]}-{stamp[4:6]}-{stamp[6:]}").isoformat()
            ingest(state, market, fetch(url), url, iso)
            matched = True
        if len(files) < 100:
            return matched
        page += 1


def evidence(path, directory):
    file = (ROOT / path).resolve()
    if not file.is_relative_to(ROOT / directory) or not file.is_file():
        raise ValueError(f"Missing {directory} evidence: {path}")
    return file, file.relative_to(ROOT).as_posix()


def screen(item, path):
    file, reference = evidence(path, "screening")
    stamp, rows = read_screen(file)
    if stamp.isoformat() < item["first_seen"]:
        raise ValueError("Screening predates signal")
    verdict = rows[item["market"], item["ticker"]][1]
    if item["status"] not in {"pending", "hold"}:
        raise ValueError("Candidate already screened")
    status = "ready" if verdict in PASS else "excluded" if verdict == "배제" else "hold"
    item.update(status=status, screening=reference, verdict=verdict)


def publish(item, path):
    file, reference = evidence(path, "reports")
    if item["status"] != "ready" or item.get("verdict") not in PASS:
        raise ValueError("Candidate has not passed screening")
    match = re.fullmatch(r"(\d{8})-최종보고서\.md", file.name)
    if not match or match[1] < item["first_seen"].replace("-", ""):
        raise ValueError("Expected a dated final report after detection")
    with (ROOT / "reports/decision-ledger.csv").open() as f:
        for row in csv.DictReader(f):
            market = "KR" if row["시장"] in {"KOSPI", "KOSDAQ", "KR"} else row["시장"]
            if (row["스킬"] == "investment-team" and row["리포트"] == reference
                    and market == item["market"] and row["티커"].replace(".", "-") == item["ticker"].replace(".", "-")):
                item.update(status="published", report=reference)
                return
    raise ValueError("Missing matching investment-team decision ledger entry")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    cmds = parser.add_subparsers(dest="command", required=True)
    cmds.add_parser("sync")
    listing = cmds.add_parser("list")
    listing.add_argument("status", choices=["pending", "ready", "excluded", "hold", "published"])
    for name in ("screen", "publish"):
        cmd = cmds.add_parser(name)
        cmd.add_argument("key")
        cmd.add_argument("path")
    args = parser.parse_args()
    state = json.loads(STATE.read_text())
    if args.command == "list":
        for key, item in sorted(state["items"].items(), key=lambda pair: (pair[1]["first_seen"], pair[0])):
            if item["status"] == args.status:
                print(key, item["name"], item["first_seen"])
        return
    if args.command == "sync":
        head = api("commits/main")["sha"]
        for market in ("kr", "us"):
            sync_market(state, market, head)
    else:
        action = screen if args.command == "screen" else publish
        action(state["items"][args.key], args.path)
    with NamedTemporaryFile("w", encoding="utf-8", dir=STATE.parent, delete=False) as f:
        json.dump(state, f, indent=2, ensure_ascii=False, sort_keys=True)
        f.write("\n")
    os.replace(f.name, STATE)


if __name__ == "__main__":
    main()
