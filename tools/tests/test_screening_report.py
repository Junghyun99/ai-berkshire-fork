import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from screening_report import publications, read_screen


class ScreeningReportTest(unittest.TestCase):
    def setUp(self):
        self.tmp = TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name) / "예시-스크리닝-20261204.md"
        skill = (ROOT / ".claude/skills/quality-screen/SKILL.md").read_text()
        self.template = skill.split("```markdown\n# 부실기업 스크리닝 결과", 1)[1].split("```")[0]
        self.row = next(line for line in self.template.splitlines() if line.startswith("| KR |"))

    def parse(self, source):
        self.path.write_text(source)
        return read_screen(self.path)

    def test_skill_example_is_publishable(self):
        stamp, rows = self.parse(self.template)
        self.assertEqual(stamp.isoformat(), "2026-12-04")
        name, status, reason = rows["KR", "000001"]
        self.assertEqual((name, status), ("예시기업", "통과"))
        self.assertIn("①ROE ✅ 24%", reason)
        self.assertEqual(list(publications(self.path.parent)), [self.path])

    def test_omissions_and_contradictions(self):
        for source, error in [
            (self.template.replace("12-04", "12-05"), "날짜 불일치"),
            (self.template.replace("1개", "2개"), "기업 수"),
            (self.template.replace("⑦희석", "기타"), "필수 열"),
            (self.template.replace("✅ 24%", ""), "①ROE 값 누락"),
            (self.template.replace("| 통과 |", "| 미정 |"), "알 수 없는 결과"),
            (self.template.replace(self.row, self.row + "\n" + self.row), "중복 종목"),
            (self.template.replace(self.row, "\n" + self.row), "빈 줄"),
        ]:
            with self.subTest(error=error), self.assertRaisesRegex(ValueError, error):
                self.parse(source)

    def test_unavailable_metric_and_market_identity(self):
        other = self.row.replace("| KR |", "| US |").replace("✅ 24%", "데이터 부족")
        stamp, rows = self.parse(self.template.replace("1개", "2개").replace(self.row, self.row + "\n" + other))
        self.assertIn("데이터 부족", rows["US", "000001"][2])

    def test_wrong_publication_name(self):
        self.path = self.path.with_name("잘못된파일.md")
        self.path.write_text(self.template)
        with self.assertRaisesRegex(ValueError, "발행 경로"):
            list(publications(self.path.parent))

    def test_archived_reports(self):
        for path, count in (
            ("kospi200/KOSPI200-부실배제결과-20261031.md", 201),
            ("sp500/S&P500-부실배제결과-20261120.md", 503),
            ("nasdaq100/나스닥100-부실배제결과-20261120.md", 101),
        ):
            self.assertEqual(len(read_screen(ROOT / "screening" / path)[1]), count)
