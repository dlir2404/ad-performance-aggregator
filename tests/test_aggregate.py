import unittest
from fractions import Fraction

from ad_aggregator.aggregate import CampaignStats, aggregate_by_campaign
from ad_aggregator.reader import AdRecord


class AggregateByCampaignTest(unittest.TestCase):
    def test_sums_rows_per_campaign(self):
        # Sample rows from the challenge README.
        records = [
            AdRecord("CMP001", 12000, 300, 4550, 12),
            AdRecord("CMP002", 8000, 120, 2800, 4),
            AdRecord("CMP001", 14000, 340, 4820, 15),
            AdRecord("CMP003", 5000, 60, 1500, 3),
            AdRecord("CMP002", 8500, 150, 3100, 5),
        ]
        stats = aggregate_by_campaign(records)

        self.assertEqual(set(stats), {"CMP001", "CMP002", "CMP003"})
        self.assertEqual(stats["CMP001"], CampaignStats("CMP001", 26000, 640, 9370, 27))
        self.assertEqual(stats["CMP002"], CampaignStats("CMP002", 16500, 270, 5900, 9))
        self.assertEqual(stats["CMP003"], CampaignStats("CMP003", 5000, 60, 1500, 3))

    def test_rows_with_same_campaign_and_date_are_all_counted(self):
        # The dataset has no unique key per row, so duplicates are summed.
        record = AdRecord("CMP001", 100, 10, 199, 1)
        stats = aggregate_by_campaign([record, record, record])
        self.assertEqual(stats["CMP001"], CampaignStats("CMP001", 300, 30, 597, 3))

    def test_spend_stays_exact_over_many_rows(self):
        # 0.1 has no exact float representation; a float sum would drift here.
        stats = aggregate_by_campaign(AdRecord("CMP001", 1, 0, 10, 0) for _ in range(1_000_000))
        self.assertEqual(stats["CMP001"].spend_cents, 10_000_000)

    def test_no_records(self):
        self.assertEqual(aggregate_by_campaign([]), {})


class CampaignStatsMetricsTest(unittest.TestCase):
    def test_ctr_and_cpa_are_exact(self):
        stats = CampaignStats("CMP001", impressions=3, clicks=1, spend_cents=1000, conversions=3)
        self.assertEqual(stats.ctr, Fraction(1, 3))
        self.assertEqual(stats.cpa, Fraction(10, 3))

    def test_cpa_is_in_dollars(self):
        stats = CampaignStats("CMP001", impressions=1, clicks=1, spend_cents=4550, conversions=12)
        self.assertEqual(stats.cpa, Fraction(4550, 1200))

    def test_cpa_is_none_without_conversions(self):
        stats = CampaignStats("CMP001", impressions=100, clicks=5, spend_cents=500, conversions=0)
        self.assertIsNone(stats.cpa)

    def test_ctr_is_none_without_impressions(self):
        stats = CampaignStats("CMP001", impressions=0, clicks=0, spend_cents=500, conversions=1)
        self.assertIsNone(stats.ctr)


if __name__ == "__main__":
    unittest.main()
