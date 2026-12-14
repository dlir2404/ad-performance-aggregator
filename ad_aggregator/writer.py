"""CSV output for ranked campaigns."""

import csv
from fractions import Fraction
from pathlib import Path
from typing import Iterable

from ad_aggregator.aggregate import CampaignStats
from ad_aggregator.reader import CENTS_PER_DOLLAR

OUTPUT_COLUMNS = (
    "campaign_id",
    "total_impressions",
    "total_clicks",
    "total_spend",
    "total_conversions",
    "CTR",
    "CPA",
)
CTR_DECIMAL_PLACES = 4
MONEY_DECIMAL_PLACES = 2


def format_half_up(value: Fraction, places: int) -> str:
    """Format a non-negative exact value, rounding half up.

    Integer arithmetic avoids both float representation error and Python's
    default round-half-to-even.
    """
    if value < 0:
        raise ValueError(f"expected a non-negative value, got {value}")
    scale = 10**places
    quotient, remainder = divmod(value.numerator * scale, value.denominator)
    if 2 * remainder >= value.denominator:
        quotient += 1
    whole, fraction = divmod(quotient, scale)
    return f"{whole}.{fraction:0{places}d}"


def format_optional(value: Fraction | None, places: int) -> str:
    return "" if value is None else format_half_up(value, places)


def campaign_to_row(campaign: CampaignStats) -> list[str | int]:
    return [
        campaign.campaign_id,
        campaign.impressions,
        campaign.clicks,
        format_half_up(Fraction(campaign.spend_cents, CENTS_PER_DOLLAR), MONEY_DECIMAL_PLACES),
        campaign.conversions,
        format_optional(campaign.ctr, CTR_DECIMAL_PLACES),
        format_optional(campaign.cpa, MONEY_DECIMAL_PLACES),
    ]


def write_campaigns_csv(path: Path, campaigns: Iterable[CampaignStats]) -> None:
    with open(path, "w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(OUTPUT_COLUMNS)
        writer.writerows(campaign_to_row(campaign) for campaign in campaigns)
