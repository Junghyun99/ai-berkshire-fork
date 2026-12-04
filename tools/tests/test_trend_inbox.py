import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import trend_inbox as inbox


class InboxTest(unittest.TestCase):
    def test_market_period_repeat_and_state(self):
        state = {"items": {}}
        stat = {"slope": -1, "breakoutCount": 1}
        doc = {"market": "kr", "config": {"market": "kr", "periods": ["3m"],
               "periodConfigs": {"3m": {"slopeFilter": "negative"}}, "patternFilter": {"enabled": True}},
               "result_count": 2, "results": [
                   {"ticker": "000001.KS", "name": "예시", "periodStats": {"3m": stat}},
                   {"ticker": "000002.KQ", "name": "제외", "periodStats": {"1y": stat}}]}
        inbox.ingest(state, "kr", doc, "first", "2026-12-04")
        item = state["items"]["KR:000001"]
        item["status"] = "published"
        inbox.ingest(state, "kr", doc, "second", "2026-12-05")
        self.assertEqual(list(state["items"]), ["KR:000001"])
        self.assertEqual((item["status"], item["first_source"], item["last_source"]), ("published", "first", "second"))

    def test_quality_gate(self):
        for verdict, status in [("통과", "ready"), ("면제 통과", "ready"), ("데이터 부족", "hold"),
                                ("통과 (데이터부족)", "hold"), ("배제", "excluded")]:
            item = dict(market="US", ticker="A", status="pending", first_seen="2026-12-04")
            rows = {("US", "A"): ("Example", verdict, "reason")}
            with patch.object(inbox, "evidence", return_value=(None, "screening/example.md")), patch.object(
                    inbox, "read_screen", return_value=(inbox.date(2026, 12, 4), rows)):
                inbox.screen(item, "source")
            self.assertEqual(item["status"], status)

    def test_replay_updates_in_order(self):
        state = {"cursors": {"us": "old"}}
        with patch.object(inbox, "api", return_value=[{"sha": s} for s in ["new", "middle", "old"]]), patch.object(
                inbox, "read_commit") as read:
            inbox.sync_market(state, "us", "head")
        self.assertEqual([c.args[-1] for c in read.call_args_list], ["middle", "new"])
        self.assertEqual(state["cursors"]["us"], "new")
