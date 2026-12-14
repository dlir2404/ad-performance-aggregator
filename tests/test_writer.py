import tempfile
import unittest
from fractions import Fraction
from pathlib import Path

from ad_aggregator.aggregate import CampaignStats
from ad_aggregator.writer import campaign_to_row, format_half_up, write_campaigns_csv


class FormatHalfUpTest(unittest.TestCase):
    def test_rounds_half_up_not_to_even(self):
        # round() and "{:.2f}" would give 0.12 and 2.67 for these.
        self.assertEqual(format_half_up(Fraction(125, 1000), 2), "0.13")
        self.assertEqual(format_half_up(Fraction(2675, 1000), 2), "2.68")
        self.assertEqual(format_half_up(Fraction(5, 100000), 4), "0.0001")

    def test_rounds_down_below_half(self):
        self.assertEqual(format_half_up(Fraction(124999, 1000000), 2), "0.12")

    def test_repeating_values(self):
        self.assertEqual(format_half_up(Fraction(1, 3), 4), "0.3333")
        self.assertEqual(format_half_up(Fraction(2, 3), 2), "0.67")

    def test_pads_with_zeros(self):
        self.assertEqual(format_half_up(Fraction(20), 2), "20.00")
        self.assertEqual(format_half_up(Fraction(0), 4), "0.0000")
        self.assertEqual(format_half_up(Fraction(5, 100), 4), "0.0500")

    def test_rounding_carries_into_whole_part(self):
        self.assertEqual(format_half_up(Fraction(9995, 1000), 2), "10.00")

    def test_rejects_negative_values(self):
        with self.assertRaises(ValueError):
            format_half_up(Fraction(-1, 2), 2)


class CampaignToRowTest(unittest.TestCase):
    def test_formats_all_columns(self):
        # Values from the challenge README example (CMP042).
        campaign = CampaignStats("CMP042", 125000, 6250, 1250050, 625)
        self.assertEqual(
            campaign_to_row(campaign),
            ["CMP042", 125000, 6250, "12500.50", 625, "0.0500", "20.00"],
        )

    def test_undefined_metrics_are_empty(self):
        campaign = CampaignStats("CMP001", 0, 0, 1005, 0)
        self.assertEqual(campaign_to_row(campaign), ["CMP001", 0, 0, "10.05", 0, "", ""])


class WriteCampaignsCsvTest(unittest.TestCase):
    def test_writes_header_and_rows(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "out.csv"
            write_campaigns_csv(
                path,
                [CampaignStats("CMP001", 1000, 50, 2050, 0), CampaignStats("CMP002", 300, 1, 999, 3)],
            )
            self.assertEqual(
                path.read_text(encoding="utf-8"),
                "campaign_id,total_impressions,total_clicks,total_spend,total_conversions,CTR,CPA\n"
                "CMP001,1000,50,20.50,0,0.0500,\n"
                "CMP002,300,1,9.99,3,0.0033,3.33\n",
            )


if __name__ == "__main__":
    unittest.main()
