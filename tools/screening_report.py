"""Read and validate quality-screen Markdown publications."""
import argparse
from datetime import date
from hashlib import sha256
from pathlib import Path
import re

METRICS = ("①ROE", "②FCF", "③이자보상", "④매출총이익률", "⑤OCF/NI", "⑥순이익률", "⑦희석")
COLUMNS = ("시장", "티커", "기업명", *METRICS, "결과")
STATUSES = {"통과", "면제 통과", "배제", "판정 보류", "데이터 부족", "통과 (데이터부족)"}
LEGACY = {
    "kospi200/KOSPI200-부실배제결과-20261031.md":
        ("KR", "a6273069c34ff2d8269bef27c01c7da4b4ed8f4e169cd2f92c9b5316560f321b"),
    "sp500/S&P500-부실배제결과-20261120.md":
        ("US", "c250f1e596fbd3b87e04ca9927660a7b34541ccb1046cacf73fabe1047f7aa37"),
    "nasdaq100/나스닥100-부실배제결과-20261120.md":
        ("US", "6e5f28db3b630c9794dda06996e319914f3560810971cdc7ec171d6e50cdd85f"),
}


def _read_legacy(path, text):
    stamp = date.fromisoformat(re.search(r'\*\*스크리닝 날짜\*\*:\s*(\d{4}-\d\d-\d\d)', text)[1])
    expected = int(re.search(r'\*\*(?:기업 수|대상)\*\*:[^\n]*?(\d+)개', text)[1])
    rows = {}
    columns = []
    missing = False
    for line in text.splitlines():
        if line.startswith("## "):
            missing = line.startswith("## 데이터 부족")
        if missing and line.startswith("- "):
            entry = re.fullmatch(r'- (.+) \(([^()]+)\): (.+)', line)
            if not entry:
                continue
            name, ticker, reason = entry.groups()
            rows[ticker] = (name, "데이터 부족", reason)
        if not line.startswith("|"):
            columns = []
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if cells[-1] == "결과":
            columns = cells
            continue
        if not columns or cells[-1].startswith("-"):
            continue
        if len(cells) != len(columns):
            raise ValueError(f"{path}: 잘못된 결과 행 {line}")
        label = cells[1] if columns[0] == "#" else cells[0]
        parts = re.fullmatch(r'(.+)\s+\(([^()]+)\)', label)
        name, ticker = parts.groups() if parts else (label, label)
        if ticker in rows:
            raise ValueError(f"{path}: 중복 티커 {ticker}")
        metrics = " · ".join(f"{key} {value}" for key, value in zip(columns, cells)
                             if key[:1] in "①②③④⑤⑥⑦")
        status = cells[-1].replace("**", "")
        qualified = re.fullmatch(r"(배제|면제 통과)\(([ABC·]+)\)", status)
        if qualified:
            status, rules = qualified.groups()
            metrics += f" · 원문 면제 조항 표기: {rules}"
        rows[ticker] = (name, status, metrics)
    if len(rows) != expected:
        raise ValueError(f"{path}: 원문 {expected}개, 판독 {len(rows)}개")
    return stamp, rows


def _cells(line):
    return [cell.strip() for cell in line.strip()[1:-1].split("|")]


def _visible_lines(text):
    fence = ""
    for line in text.splitlines():
        marker = re.match(r"^ {0,3}(`{3,}|~{3,})", line)
        if fence:
            if re.fullmatch(r" {0,3}" + fence[0] + "{" + str(len(fence)) + r",}\s*", line):
                fence = ""
        elif marker:
            fence = marker[1]
        else:
            yield line.rstrip()
            continue
        yield ""


def read_screen(path):
    """Return publication date and rows keyed by (market, literal ticker)."""
    path = Path(path)
    text = path.read_text(encoding="utf-8")
    filename = re.fullmatch(r".+-(스크리닝|부실배제결과)-([0-9]{8})\.md", path.name)
    if not filename:
        raise ValueError(f"{path}: 보고서 파일명과 YYYYMMDD 날짜를 확인하세요")
    try:
        stamp = date.fromisoformat(f"{filename[2][:4]}-{filename[2][4:6]}-{filename[2][6:]}")
    except ValueError as exc:
        raise ValueError(f"{path}: 파일명 날짜 오류") from exc
    legacy = LEGACY.get(f"{path.parent.name}/{path.name}")
    if legacy and path.parent.parent.name == "screening" and sha256(text.encode()).hexdigest() == legacy[1]:
        reported, old = _read_legacy(path, text)
        if stamp != reported:
            raise ValueError(f"{path}: 파일명과 스크리닝 날짜 불일치")
        return stamp, {(legacy[0], ticker): row for ticker, row in old.items()}

    lines = list(_visible_lines(text))
    headings = [i for i, line in enumerate(lines) if line == "## 요약표"]
    if len(headings) != 1:
        raise ValueError(f"{path}: '## 요약표' 제목이 하나 필요합니다")
    start = headings[0]

    def field(name, pattern):
        prefix = f"**{name}**:"
        values = [line[len(prefix):].strip() for line in lines[:start] if line.startswith(prefix)]
        if len(values) != 1 or not re.fullmatch(pattern, values[0]):
            raise ValueError(f"{path}: 요약표 앞의 '{name}' 누락·중복 또는 형식 오류")
        return values[0]

    if field("스크리닝 날짜", r"[0-9]{4}-[0-9]{2}-[0-9]{2}") != stamp.isoformat():
        raise ValueError(f"{path}: 파일명과 스크리닝 날짜 불일치")
    expected = int(field("기업 수", r"[0-9]+개")[:-1])
    table = []
    for i in range(start + 1, len(lines)):
        line = lines[i].strip()
        if line.startswith("#"):
            break
        if not line:
            continue
        if not line.startswith("|") or not line.endswith("|"):
            raise ValueError(f"{path}:{i+1}: 요약표에는 표 행만 작성하세요")
        if table and table[-1][0] != i:
            raise ValueError(f"{path}:{i+1}: 표 안의 빈 줄을 제거하세요")
        table.append((i + 1, _cells(line)))
    if len(table) < 2:
        raise ValueError(f"{path}: 요약표 머리글 또는 구분선 누락")
    headers = table[0][1]
    if len(set(headers)) != len(headers) or not set(COLUMNS).issubset(headers):
        raise ValueError(f"{path}:{table[0][0]}: 필수 열 누락 또는 중복. 필수 열: {', '.join(COLUMNS)}")
    separators = table[1][1]
    if len(separators) != len(headers) or not all(re.fullmatch(r":?-{3,}:?", v) for v in separators):
        raise ValueError(f"{path}:{table[1][0]}: 요약표 구분선 오류")
    rows = {}
    for number, cells in table[2:]:
        if len(cells) != len(headers):
            raise ValueError(f"{path}:{number}: 요약표 열 개수 불일치")
        row = dict(zip(headers, cells))
        for key in COLUMNS:
            if not row[key] or row[key] in {"-", "—", "?"}:
                raise ValueError(f"{path}:{number}: {key} 값 누락")
        market, ticker = row["시장"], row["티커"]
        if not re.fullmatch(r"[A-Z]{2}", market) or not re.fullmatch(r"[A-Z0-9]+(?:[.-][A-Z0-9]+)*", ticker):
            raise ValueError(f"{path}:{number}: 시장 코드 또는 티커 형식 오류")
        if (market, ticker) in rows:
            raise ValueError(f"{path}:{number}: 중복 종목 {market} {ticker}")
        if row["결과"] not in STATUSES:
            raise ValueError(f"{path}:{number}: 알 수 없는 결과 '{row['결과']}'")
        reasons = [f"{metric} {row[metric]}" for metric in METRICS]
        if row.get("근거"):
            reasons.append(row["근거"])
        rows[market, ticker] = row["기업명"], row["결과"], " · ".join(reasons)
    if len(rows) != expected:
        raise ValueError(f"{path}: 기업 수 {expected}개, 요약표 {len(rows)}개")
    return stamp, rows


def publications(directory):
    for path in sorted(directory.rglob("*.md")):
        if not (any(token in path.stem for token in ("-스크리닝-", "-부실배제결과-"))
                or re.search(r"^\*\*스크리닝 날짜\*\*:", path.read_text(encoding="utf-8"), re.M)):
            continue
        relative = path.relative_to(directory).as_posix()
        if not re.fullmatch(r"(?:[^/]+-스크리닝|[a-z0-9-]+/[^/]+-부실배제결과)-[0-9]{8}\.md", relative):
            raise ValueError(f"{path}: 스크리닝 발행 경로 또는 파일명 오류")
        yield path


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paths", nargs="+", type=Path, help="보고서 파일 또는 screening 디렉토리")
    args = parser.parse_args()
    for item in args.paths:
        try:
            for path in publications(item) if item.is_dir() else [item]:
                stamp, rows = read_screen(path)
                print(f"{path}  {stamp}  {len(rows)}개")
        except (ValueError, OSError) as exc:
            parser.exit(1, f"{exc}\n")
