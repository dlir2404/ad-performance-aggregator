"""Top-N campaign rankings.

Rankings compare exact ``Fraction`` values, so two campaigns only tie when
their metrics are truly equal; ties are broken by ``campaign_id`` ascending to
keep the output deterministic.
"""

from typing import Iterable

from ad_aggregator.aggregate import CampaignStats

TOP_N = 10


def top_by_ctr(campaigns: Iterable[CampaignStats], limit: int = TOP_N) -> list[CampaignStats]:
    """Highest CTR first; campaigns without impressions are excluded."""
    eligible = [campaign for campaign in campaigns if campaign.ctr is not None]
    eligible.sort(key=lambda campaign: (-campaign.ctr, campaign.campaign_id))
    return eligible[:limit]


def top_by_cpa(campaigns: Iterable[CampaignStats], limit: int = TOP_N) -> list[CampaignStats]:
    """Lowest CPA first; campaigns without conversions are excluded."""
    eligible = [campaign for campaign in campaigns if campaign.cpa is not None]
    eligible.sort(key=lambda campaign: (campaign.cpa, campaign.campaign_id))
    return eligible[:limit]
