"""Render screening results and company histories from the published reports."""
import csv
from screening_report import read_screen
from collections import defaultdict
from hashlib import sha256
from html import escape as e
from pathlib import Path
from urllib.parse import quote

MARKETS = {"kospi200": "KOSPI 200", "sp500": "S&P 500", "nasdaq100": "나스닥 100"}


def company_url(name):
    return "company-" + sha256(name.encode()).hexdigest()[:20] + ".html"


def page(title, body, section):
    links = [("./", "리포트"), ("kospi200.html", "스크리닝"), ("ledger.html", "판단원장"), ("methodology.html", "방법론")]
    nav = " ".join(f'<a href="{url}"' + (' aria-current="page"' if label == section else '') +
                   f'>{label}</a>' for url, label in links)
    return (f'<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" '
            f'content="width=device-width,initial-scale=1"><title>{e(title)} · AI Berkshire</title>'
            f'<link rel="stylesheet" href="style.css"><header><div class="bar"><a class="brand" href="./">'
            f'AI Berkshire</a><nav>{nav}</nav></div></header><main><h1>{e(title)}</h1>{body}</main></html>')


def build_screens(root, out, items, ledger, source_url, report_url):
    finals = defaultdict(list)
    for item in items:
        if item["kind"] == "최종보고서":
            finals[item["group"]].append(item)
    records = {report_url(root / row["리포트"]): row for row in ledger
               if row["리포트"].startswith("reports/") and row["스킬"] == "investment-team"}
    outcomes = defaultdict(list)
    outcome_file = root / "reports/decision-outcomes.csv"
    if outcome_file.exists():
        with outcome_file.open() as f:
            for result in csv.DictReader(f):
                outcomes[result["id"]].append(result)
    symbols = {}
    for name, history in finals.items():
        history.sort(key=lambda item: item["date"], reverse=True)
        lines = []
        evaluations = []
        for item in history:
            row = records.get(Path(item["url"]).name, {})
            if row:
                market = "KR" if row["시장"] in {"KOSPI", "KOSDAQ"} else row["시장"]
                symbols[market, row["티커"].replace(".", "-")] = name
            for result in outcomes.get(row.get("id"), []):
                values = [item["date"], result["구간"], result["평가일"],
                          f'{float(result["수익률"]):+.2%}', f'{float(result["벤치마크수익률"]):+.2%}',
                          f'{float(result["알파"])*100:+.2f}%p']
                evaluations.append("<tr>" + "".join(f"<td>{e(v)}</td>" for v in values) + "</tr>")
            price = row.get("기록시점가") or "—"
            bounds = " ~ ".join(row.get(k) or "—" for k in ("내재가치하단", "내재가치상단"))
            score = f" ★{item['confidence']}" if item.get("confidence") else ""
            opinion = (item.get("opinion") or "의견 미표기") + score
            lines.append(f'<tr><td><a href="{item["url"]}">{e(item["date"])} 최종보고서</a></td>'
                         f'<td>{e(opinion)}</td><td>{e(price)}</td><td>{e(bounds)}</td>'
                         f'<td>{e(row.get("통화", "—"))}</td></tr>')
        header = "<tr>" + "".join(f"<th>{c}</th>" for c in ["발행일", "의견", "기록 시점가", "내재가치 범위", "통화"]) + "</tr>"
        body = ('<h2>판단 이력</h2><div class="scroll-table"><table><thead>' + header + '</thead><tbody>' +
                "".join(lines) + '</tbody></table></div><p><a href="./?view=all&amp;q=' + quote(name) +
                '">이 종목의 전체 자료</a></p>')
        body += "<h2>판단 사후검증</h2>"
        if evaluations:
            headings = ["발행일", "구간", "평가일", "수익률", "벤치마크", "초과수익률"]
            body += ('<div class="scroll-table"><table><thead><tr>' +
                     "".join(f"<th>{h}</th>" for h in headings) + "</tr></thead><tbody>" +
                     "".join(evaluations) + "</tbody></table></div>")
        else:
            body += "<p>이 종목의 정산 기록이 아직 없습니다.</p>"
        (out / company_url(name)).write_text(page(name, body, "리포트"))

    for market, title in MARKETS.items():
        files = sorted((root / "screening" / market).glob("*-부실배제결과-????????.md"),
                       key=lambda p: p.stem[-8:])
        path = files[-1]
        stamp, rows = read_screen(path)
        lines = []
        statuses = sorted({status for _, status, _ in rows.values()})
        for (exchange, ticker), (label, status, reason) in rows.items():
            company = symbols.get((exchange, ticker.replace(".", "-")))
            name = e(company or label)
            report = "리포트 없음"
            if company:
                name = f'<a href="{company_url(company)}">{name}</a>'
                item = finals[company][0]
                score = f" ★{item['confidence']}" if item.get("confidence") else ""
                report = (f'<a href="{item["url"]}">{e(item.get("opinion") or "의견 미표기")}{score}</a>'
                          f'<br><small>{e(item["date"])}</small>')
            lines.append(f'<tr data-status="{e(status)}" data-key="{e(" ".join([ticker, label, company or ""]).lower())}">'
                         f'<td>{name}<br><small>{e(ticker)}</small></td><td><details><summary>{e(status)}</summary>'
                         f'{e(reason)}</details></td><td>{report}</td></tr>')
        markets = " · ".join(f'<a href="{k}.html">{e(v)}</a>' for k, v in MARKETS.items())
        options = "".join(f'<option>{e(v)}</option>' for v in statuses)
        body = (f'<nav aria-label="지수">{markets}</nav><h2>{e(title)}</h2>'
                f'<p>검사일 {stamp} · {len(rows)}종목 · <a href="{source_url}{quote(path.relative_to(root).as_posix())}">스크리닝 원문</a></p>'
                '<form id="screen-filter"><label class="lookup">종목명·티커<input type="search" id="query"></label>'
                f'<label>스크리닝 판정<select id="status"><option value="">전체</option>{options}</select></label></form>'
                f'<p id="matched" role="status">{len(rows)}종목</p><div class="scroll-table"><table class="screen">'
                '<thead><tr><th>종목</th><th>스크리닝 판정·근거</th><th>최신 리포트</th></tr></thead><tbody>'
                + "".join(lines) + '</tbody></table></div><script src="screen-filter.js"></script>')
        (out / f"{market}.html").write_text(page("스크리닝 후보군", body, "스크리닝"))
