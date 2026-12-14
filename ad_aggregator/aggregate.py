"""Per-campaign aggregation of ad records.

Every row is added to its campaign's totals; rows sharing the same
(campaign_id, date) are not deduplicated (see README, "Design decisions").
"""

from dataclasses import dataclass
from fractions import Fraction
from typing import Iterable

from ad_aggregator.reader import CENTS_PER_DOLLAR, AdRecord


@dataclass(slots=True)
class CampaignStats:
    campaign_id: str
    impressions: int = 0
    clicks: int = 0
    spend_cents: int = 0
    conversions: int = 0

    def add(self, record: AdRecord) -> None:
        self.impressions += record.impressions
        self.clicks += record.clicks
        self.spend_cents += record.spend_cents
        self.conversions += record.conversions

    @property
    def ctr(self) -> Fraction | None:
        """Exact click-through rate, or None when there are no impressions."""
        if self.impressions == 0:
            return None
        return Fraction(self.clicks, self.impressions)

    @property
    def cpa(self) -> Fraction | None:
        """Exact cost per acquisition in dollars, or None without conversions."""
        if self.conversions == 0:
            return None
        return Fraction(self.spend_cents, self.conversions * CENTS_PER_DOLLAR)


def aggregate_by_campaign(records: Iterable[AdRecord]) -> dict[str, CampaignStats]:
    stats: dict[str, CampaignStats] = {}
    for record in records:
        campaign = stats.get(record.campaign_id)
        if campaign is None:
            campaign = stats[record.campaign_id] = CampaignStats(record.campaign_id)
        campaign.add(record)
    return stats
