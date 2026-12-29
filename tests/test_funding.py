import unittest
import pandas as pd
from funding_monitor import (
    analyze_funding_snapshot,
    funding_zscore,
    generate_synthetic_snapshot,
)
from funding_monitor.cli import run_cli


class TestFundingMonitor(unittest.TestCase):
    def test_zscore_calculation(self):
        hist = pd.Series([0.0001, 0.0001, 0.0002, 0.0001, 0.0001])
        z = funding_zscore(0.0005, hist)
        self.assertGreater(z, 2.0)
        self.assertEqual(funding_zscore(0.0001, pd.Series([0.0001] * 5)), 0.0)

    def test_flags_and_sorting(self):
        snap, hist = generate_synthetic_snapshot()
        res = analyze_funding_snapshot(snap, hist)
        self.assertEqual(len(res), len(snap))
        # Sorted descending by APR
        self.assertTrue(res["funding_apr_pct"].is_monotonic_decreasing)
        sol_row = res[res["symbol"] == "SOLUSDT"].iloc[0]
        sui_row = res[res["symbol"] == "SUIUSDT"].iloc[0]
        self.assertEqual(sol_row["flag"], "EXTREME_LONG_CROWD")
        self.assertEqual(sui_row["flag"], "EXTREME_SHORT_CROWD")

    def test_cli_offline(self):
        out = run_cli(["--offline"])
        self.assertIn("Perp Funding & Basis Monitor", out)
        self.assertIn("EXTREME_LONG_CROWD", out)


if __name__ == "__main__":
    unittest.main()
