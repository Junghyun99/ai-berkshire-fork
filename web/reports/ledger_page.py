"""Render latest final-report decisions and the dated ledger history."""
from collections import Counter
from html import escape

from decision_ledger import VERDICTS
from screening import page

VIEWS = (("ledger.html", "종목별 최신 판단"), ("ledger-history.html", "전체 이력"))
TYPES = {"investment-team": "최종보고서", "investment-checklist": "체크리스트"}


def entry(row, report_links, history):
    def value(key):
        return escape(row[key].strip() or "미기록")

    kind = TYPES.get(row["스킬"], row["스킬"])
    source = report_links.get(row["리포트"])
    link = f'<a href="{escape(source)}">보고서 원문</a>' if source else "원문 링크 없음"
    currency = escape(row["통화"])
    price = f'{value("기록시점가")} {currency}' if row["기록시점가"] else "미기록"
    bounds = f'{value("내재가치하단")} ~ {value("내재가치상단")} {currency}'
    key = escape(" ".join(row[k] for k in ("종목", "시장", "티커")).lower())
    category = f' · {escape(kind)}' if history else ""
    confidence = f' ★{value("확신도")}' if row["확신도"] else ""
    return (
        f'<li data-key="{key}" data-status="{value("판단")}"><details><summary>'
        f'<strong>{value("종목")}</strong> <small>{value("시장")} · {value("티커")}</small>'
        f'<span class="judgment">{value("판단")}{confidence}</span>'
        f'<small>{value("기록일")}{category}</small>'
        f'<span class="thesis">{value("핵심논지") if row["핵심논지"] else "핵심논지 미기록"}</span>'
        '</summary><div class="decision-detail"><dl>'
        f'<dt>반증조건</dt><dd>{value("반증조건")}</dd>'
        f'<dt>기록 당시 가격</dt><dd>{price}</dd>'
        f'<dt>당시 내재가치 범위</dt><dd>{bounds}</dd>'
        f'</dl>{link}</div></details></li>'
    )


def build_ledger(out, rows, report_links):
    history = sorted(rows, key=lambda r: (r["기록일"], r["id"]), reverse=True)
    latest = {}
    for row in history:
        if row["스킬"] == "investment-team":
            key = (row["시장"], row["티커"] or row["심볼"] or row["종목"])
            latest.setdefault(key, row)

    for (filename, label), records in zip(VIEWS, (list(latest.values()), history)):
        full = filename == "ledger-history.html"
        unit = "건" if full else "종목"
        tabs = " ".join(
            f'<a href="{url}"' + (' aria-current="page"' if url == filename else '') + f'>{name}</a>'
            for url, name in VIEWS
        )
        counts = Counter(r["판단"] for r in records)
        totals = " · ".join(f"{status} {counts[status]}{unit}" for status in VERDICTS)
        options = "".join(f"<option>{status}</option>" for status in VERDICTS)
        entries = "".join(entry(r, report_links, full) for r in records)
        body = (f'<nav class="ledger-views" aria-label="판단원장 보기">{tabs}</nav>'
                f'<h2>{label}</h2><p>{totals}</p>'
                '<form id="screen-filter"><label class="lookup">종목 검색'
                '<input type="search" id="query" placeholder="종목명, 시장, 티커"></label>'
                f'<label>의견<select id="status"><option value="">전체 의견</option>{options}</select></label></form>'
                f'<p id="matched" data-unit="{unit}" role="status">{len(records)}{unit}</p>'
                f'<ul class="decisions">{entries}</ul><script src="screen-filter.js"></script>')
        (out / filename).write_text(page("판단원장", body, "판단원장"))
