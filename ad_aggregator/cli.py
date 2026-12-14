"""Command-line entry point: aggregate the CSV and write both top 10 files."""

import argparse
import sys
import time
from pathlib import Path
from typing import Sequence

from ad_aggregator.aggregate import aggregate_by_campaign
from ad_aggregator.ranking import top_by_cpa, top_by_ctr
from ad_aggregator.reader import InputFileError, ReadReport, read_records
from ad_aggregator.writer import write_campaigns_csv

CTR_OUTPUT_FILENAME = "top10_ctr.csv"
CPA_OUTPUT_FILENAME = "top10_cpa.csv"

EXIT_OK = 0
EXIT_FAILURE = 1


def parse_args(argv: Sequence[str] | None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Aggregate ad performance by campaign and write the top 10 campaigns by CTR and CPA.",
    )
    parser.add_argument("--input", required=True, type=Path, help="path to the input CSV file")
    parser.add_argument(
        "--output",
        default=Path("results"),
        type=Path,
        help="directory for the result CSV files (default: results)",
    )
    return parser.parse_args(argv)


def pluralize(count: int, noun: str) -> str:
    return f"{count} {noun}" if count == 1 else f"{count} {noun}s"


def warn_about_skipped_rows(report: ReadReport) -> None:
    if report.rows_skipped == 0:
        return
    print(
        f"warning: skipped {pluralize(report.rows_skipped, 'malformed row')} out of {report.rows_read}",
        file=sys.stderr,
    )
    for skipped in report.first_skipped:
        print(f"  line {skipped.line_number}: {skipped.reason}", file=sys.stderr)
    not_shown = report.rows_skipped - len(report.first_skipped)
    if not_shown:
        print(f"  ... and {not_shown} more", file=sys.stderr)


def main(argv: Sequence[str] | None = None) -> int:
    args = parse_args(argv)
    started = time.perf_counter()

    report = ReadReport()
    try:
        campaigns = aggregate_by_campaign(read_records(args.input, report)).values()
    except InputFileError as error:
        print(f"error: {error}", file=sys.stderr)
        return EXIT_FAILURE
    warn_about_skipped_rows(report)
    if not campaigns:
        # Header-only result files would look like a successful run to a
        # scheduler or pipeline, so this is treated as a failure.
        print("error: no valid rows found; result files were not written", file=sys.stderr)
        return EXIT_FAILURE

    ctr_path = args.output / CTR_OUTPUT_FILENAME
    cpa_path = args.output / CPA_OUTPUT_FILENAME
    try:
        args.output.mkdir(parents=True, exist_ok=True)
        write_campaigns_csv(ctr_path, top_by_ctr(campaigns))
        write_campaigns_csv(cpa_path, top_by_cpa(campaigns))
    except OSError as error:
        print(f"error: cannot write results to {args.output}: {error}", file=sys.stderr)
        return EXIT_FAILURE

    elapsed = time.perf_counter() - started
    print(
        f"Processed {pluralize(report.rows_read, 'row')} ({report.rows_skipped} skipped), "
        f"{pluralize(len(campaigns), 'campaign')} in {elapsed:.1f}s"
    )
    print(f"Wrote {ctr_path}")
    print(f"Wrote {cpa_path}")
    return EXIT_OK
