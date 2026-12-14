import unittest

from ad_aggregator.aggregate import CampaignStats
from ad_aggregator.ranking import TOP_N, top_by_cpa, top_by_ctr


def campaign(campaign_id: str, impressions: int, clicks: int, spend_cents: int, conversions: int) -> CampaignStats:
    return CampaignStats(campaign_id, impressions, clicks, spend_cents, conversions)


def ids(campaigns: list[CampaignStats]) -> list[str]:
    return [c.campaign_id for c in campaigns]


class TopByCtrTest(unittest.TestCase):
    def test_orders_by_highest_ctr(self):
        campaigns = [
            campaign("CMP001", 1000, 10, 100, 1),  # 0.010
            campaign("CMP002", 1000, 30, 100, 1),  # 0.030
            campaign("CMP003", 1000, 20, 100, 1),  # 0.020
        ]
        self.assertEqual(ids(top_by_ctr(campaigns)), ["CMP002", "CMP003", "CMP001"])

    def test_ties_are_broken_by_campaign_id_ascending(self):
        campaigns = [
            campaign("CMP003", 100, 5, 100, 1),
            campaign("CMP001", 200, 10, 100, 1),
            campaign("CMP002", 300, 15, 100, 1),
        ]
        self.assertEqual(ids(top_by_ctr(campaigns)), ["CMP001", "CMP002", "CMP003"])

    def test_compares_exact_values_not_rounded_ones(self):
        # Both round to 0.0333 at 4 decimals, but 1/30 > 333/10000.
        campaigns = [campaign("CMP001", 10000, 333, 100, 1), campaign("CMP002", 30, 1, 100, 1)]
        self.assertEqual(ids(top_by_ctr(campaigns)), ["CMP002", "CMP001"])

    def test_campaigns_without_impressions_are_excluded(self):
        campaigns = [campaign("CMP001", 0, 0, 100, 1), campaign("CMP002", 100, 1, 100, 1)]
        self.assertEqual(ids(top_by_ctr(campaigns)), ["CMP002"])

    def test_returns_at_most_top_n(self):
        campaigns = [campaign(f"CMP{i:03d}", 1000, i, 100, 1) for i in range(1, 16)]
        result = top_by_ctr(campaigns)
        self.assertEqual(len(result), TOP_N)
        self.assertEqual(result[0].campaign_id, "CMP015")

    def test_fewer_campaigns_than_top_n(self):
        self.assertEqual(len(top_by_ctr([campaign("CMP001", 10, 1, 100, 1)])), 1)
        self.assertEqual(top_by_ctr([]), [])


class TopByCpaTest(unittest.TestCase):
    def test_orders_by_lowest_cpa(self):
        campaigns = [
            campaign("CMP001", 100, 1, 3000, 1),  # 30.00
            campaign("CMP002", 100, 1, 1000, 1),  # 10.00
            campaign("CMP003", 100, 1, 4000, 2),  # 20.00
        ]
        self.assertEqual(ids(top_by_cpa(campaigns)), ["CMP002", "CMP003", "CMP001"])

    def test_ties_are_broken_by_campaign_id_ascending(self):
        campaigns = [
            campaign("CMP002", 100, 1, 2000, 2),
            campaign("CMP001", 100, 1, 1000, 1),
        ]
        self.assertEqual(ids(top_by_cpa(campaigns)), ["CMP001", "CMP002"])

    def test_campaigns_without_conversions_are_excluded(self):
        campaigns = [campaign("CMP001", 100, 1, 0, 0), campaign("CMP002", 100, 1, 500, 1)]
        self.assertEqual(ids(top_by_cpa(campaigns)), ["CMP002"])

    def test_returns_at_most_top_n(self):
        campaigns = [campaign(f"CMP{i:03d}", 100, 1, i * 100, 1) for i in range(1, 16)]
        result = top_by_cpa(campaigns)
        self.assertEqual(ids(result), [f"CMP{i:03d}" for i in range(1, 11)])


if __name__ == "__main__":
    unittest.main()
