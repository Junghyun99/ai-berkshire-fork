"""Build the GitHub Pages report archive into a new output directory."""
import csv
import hashlib
import html
import json
import os
import re
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import quote, unquote, urlsplit


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from screening import build_screens, company_url, page
from ledger_page import build_ledger
from decision_ledger import VERDICTS, label_lines

REPORTS = ROOT / "reports"
SOURCE = "https://github.com/" + os.getenv("GITHUB_REPOSITORY", "Junghyun99/ai-berkshire-fork") + "/blob/main/"
esc = html.escape


def url_for(path):
    key = path.relative_to(REPORTS).as_posix().encode()
    return hashlib.sha256(key).hexdigest()[:20] + ".html"


def report_opinion(source):
    rows = label_lines(source)
    opinions = {row["판단"] for row in rows}
    if len(opinions) != 1 or not opinions.issubset(VERDICTS):
        return {"opinion": None, "confidence": None}
    scores = set()
    for row in rows:
        value = row.get("확신도", "")
        if re.fullmatch(r"★{1,5}", value):
            scores.add(len(value))
        elif re.fullmatch(r"★?[1-5]", value):
            scores.add(int(value[-1]))
        else:
            scores.add(None)
    return {"opinion": opinions.pop(), "confidence": scores.pop() if len(scores) == 1 else None}


def metadata(path, source, ledger):
    heading = re.search(r"^#\s+(.+)", source, re.M)
    title = heading[1].replace("**", "").strip() if heading else path.stem
    group = path.relative_to(REPORTS).parts[0] if path.parent != REPORTS else "공통 리서치"
    date = re.search(r"작성일\s*[*:：\s]+(20\d\d-\d\d-\d\d)", source)
    if date:
        date = date[1]
    else:
        stamp = re.search(r"(20\d\d)([01]\d)([0-3]\d)", path.stem)
        date = "-".join(stamp.groups()) if stamp else ""
    kind = "분석 자료"
    if re.fullmatch(r"(?:[0-9]{8}-)?최종보고서\.md", path.name):
        kind = "최종보고서"
    elif "earnings" in path.stem:
        kind = "실적 리뷰"
    elif path.name == "README.md":
        kind = "리서치 개요"
    elif group in ("공통 리서치", "bottleneck-map"):
        kind = "산업·종합"
    return dict(title=title, group=group, ticker=ledger.get(group, ""), kind=kind,
                date=date, file=path.stem, url="r/" + url_for(path),
                **(report_opinion(source) if kind == "최종보고서" else {}))


def rewrite_link(match, path, pages):
    attr, value = match.groups()
    url = urlsplit(html.unescape(value))
    if url.scheme and url.scheme.lower() not in {"https", "http", "mailto"}:
        return f'{attr}="#"'
    if url.scheme or url.netloc or not url.path:
        return match[0]
    target = (path.parent / unquote(url.path)).resolve()
    if target.is_dir():
        target = target / "README.md"
    if target in pages:
        dest = url_for(target)
    elif target.is_relative_to(ROOT):
        dest = SOURCE + quote(target.relative_to(ROOT).as_posix())
    else:
        return match[0]
    if url.fragment:
        dest += "#" + url.fragment
    return f'{attr}="{esc(dest)}"'


def build(out):
    out.mkdir(parents=True, exist_ok=False)
    (out / "r").mkdir()
    for name in ["index.html", "archive.js", "style.css", "screen-filter.js"]:
        shutil.copyfile(HERE / name, out / name)
    template = (HERE / "reader.html").read_text()
    paths = sorted(REPORTS.rglob("*.md"))
    pages = set(paths)
    with (REPORTS / "decision-ledger.csv").open() as f:
        ledger_rows = list(csv.DictReader(f))
        ledger = {row["종목"]: row["티커"] for row in ledger_rows}

    def render(path):
        source = path.read_text()
        item = metadata(path, source, ledger)
        body = subprocess.run(["pandoc", "-f", "gfm-raw_html", "-t", "html5", "--wrap=none"],
                              input=source, text=True, capture_output=True, check=True).stdout
        body = re.sub(r'\b(href|src)="([^"]*)"', lambda m: rewrite_link(m, path, pages), body)
        body = body.replace("<table", '<div class="scroll-table"><table').replace("</table>", "</table></div>")
        values = dict(title=esc(item["title"]), group=esc(item["group"]), query=quote(item["group"]),
                      kind=esc(item["kind"]), date=esc(item["date"]), body=body,
                      history=(f'<a href="../{company_url(item["group"])}">판단 이력</a>' if item["kind"] == "최종보고서" else ""),
                      original=SOURCE + quote(path.relative_to(ROOT).as_posix()))
        page = re.sub(r"@@(\w+)@@", lambda m: values[m[1]], template)
        (out / item["url"]).write_text(page)
        return item

    with ThreadPoolExecutor(max_workers=4) as pool:
        items = list(pool.map(render, paths))
    (out / "catalog.json").write_text(json.dumps(items, ensure_ascii=False, separators=(",", ":")))
    build_ledger(out, ledger_rows, {path.relative_to(ROOT).as_posix(): "r/" + url_for(path) for path in paths})
    build_screens(ROOT, out, items, ledger_rows, SOURCE, url_for)
    method = ROOT / "methodology" / "README.md"
    summary = subprocess.run(["pandoc", "-f", "gfm-raw_html", "-t", "html5"],
                             input=method.read_text(), text=True, capture_output=True, check=True).stdout
    summary = re.sub(r"<h1[^>]*>.*?</h1>", "", summary, count=1)
    summary = re.sub(r'\b(href|src)="([^"]*)"', lambda m: rewrite_link(m, method, set()), summary)
    (out / "methodology.html").write_text(page("투자 방법론", '<article class="scroll-table">' + summary + '</article>', "방법론"))
    print(f"{len(items)} reports")


if __name__ == "__main__":
    build(Path(sys.argv[1]))
