import unittest

from compare import breach, replay


class RebalanceTests(unittest.TestCase):
    def test_boundary(self):
        self.assertFalse(breach([0.20, 0.25, 0.25, 0.30]))
        self.assertTrue(breach([0.199, 0.251, 0.25, 0.30]))
        self.assertTrue(breach([0.249, 0.25, 0.20, 0.301]))

    def test_gap_before_execution_and_turnover_cost(self):
        flat = (1, 1, 1, 1)
        periods = [
            ("2020-01", "2020-01-02", flat, (2, 1, 1, 1)),
            ("2020-02", "2020-02-03", (3, 1, 1, 1), (1.5, 1, 1, 1)),
        ]
        result = replay(flat, periods, {"2020-01": 0, "2020-02": 0}, "band", 10)
        self.assertEqual(result["trades"], [{"signal": "2020-01", "execution": "2020-02-03"}])
        # First asset has drifted to 50% at execution. Restore four equal weights.
        self.assertAlmostEqual(result["total_turnover"], 0.5)
        wealth = 1.5 * (1 - 0.5 * 0.001) * 0.875
        self.assertAlmostEqual(result["cagr"], wealth ** 6 - 1)

    def test_annual_does_not_trade_on_december_signal_close(self):
        flat = (1, 1, 1, 1)
        periods = [
            ("2020-12", "2020-12-01", flat, (2, 1, 1, 1)),
            ("2021-01", "2021-01-04", (3, 1, 1, 1), (3, 1, 1, 1)),
        ]
        result = replay(flat, periods, {"2020-12": 0, "2021-01": 0}, "annual", 0)
        self.assertEqual(result["trades"], [{"signal": "2020-12", "execution": "2021-01-04"}])
        self.assertAlmostEqual(result["total_turnover"], 0.5)


if __name__ == "__main__":
    unittest.main()
