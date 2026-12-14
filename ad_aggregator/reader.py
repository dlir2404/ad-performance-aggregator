"""Streaming reader for the ad performance CSV.

Rows are parsed and validated one at a time, so memory use does not grow with
the size of the input file. Rows that fail validation are skipped and recorded
in a ``ReadReport`` instead of aborting the whole run.
"""

import csv
import datetime
from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterator, NamedTuple

REQUIRED_COLUMNS = (
    "campaign_id",
    "date",
    "impressions",
    "clicks",
    "spend",
    "conversions",
)

MAX_RECORDED_SKIPS = 10
CENTS_PER_DOLLAR = 100
# Invalid UTF-8 bytes are decoded to this character so that one bad byte
# skips one row instead of aborting the whole file.
UNDECODABLE_CHARACTER = "\ufffd"


class InputFileError(Exception):
    """The input file cannot be processed at all (missing, empty, bad header)."""


class MalformedRowError(ValueError):
    """A single data row does not match the expected schema."""


class AdRecord(NamedTuple):
    campaign_id: str
    impressions: int
    clicks: int
    spend_cents: int
    conversions: int


@dataclass(frozen=True)
class SkippedRow:
    line_number: int
    reason: str


@dataclass
class ReadReport:
    rows_read: int = 0
    rows_skipped: int = 0
    first_skipped: list[SkippedRow] = field(default_factory=list)

    def record_skip(self, line_number: int, reason: str) -> None:
        self.rows_skipped += 1
        if len(self.first_skipped) < MAX_RECORDED_SKIPS:
            self.first_skipped.append(SkippedRow(line_number, reason))


def parse_non_negative_int(value: str, column: str) -> int:
    value = value.strip()
    # isascii() rejects Unicode digits such as "²"; isdigit() rejects signs,
    # underscores and decimals, all of which int() would otherwise accept.
    if not (value.isascii() and value.isdigit()):
        raise MalformedRowError(f"{column} is not a non-negative integer: {value!r}")
    return int(value)


def parse_spend_cents(value: str) -> int:
    """Convert a dollar amount with at most 2 decimal places to integer cents.

    Integer cents keep the totals exact; summing millions of floats drifts.
    """
    value = value.strip()
    whole, dot, fraction = value.partition(".")
    if dot and not fraction:
        raise MalformedRowError(f"spend has a trailing decimal point: {value!r}")
    if not (whole.isascii() and whole.isdigit()):
        raise MalformedRowError(f"spend is not a non-negative amount: {value!r}")
    if fraction and not (fraction.isascii() and fraction.isdigit()):
        raise MalformedRowError(f"spend is not a non-negative amount: {value!r}")
    if len(fraction) > 2:
        raise MalformedRowError(f"spend has more than 2 decimal places: {value!r}")
    return int(whole) * CENTS_PER_DOLLAR + int(fraction.ljust(2, "0"))


def validate_date(value: str) -> None:
    value = value.strip()
    # fromisoformat() also accepts forms like "20250101"; the length check
    # pins the format to YYYY-MM-DD.
    try:
        if len(value) != 10:
            raise ValueError
        datetime.date.fromisoformat(value)
    except ValueError:
        raise MalformedRowError(f"date is not a valid YYYY-MM-DD date: {value!r}") from None


def parse_row(row: list[str], column_index: dict[str, int], width: int) -> AdRecord:
    if len(row) != width:
        raise MalformedRowError(f"expected {width} fields, got {len(row)}")

    campaign_id = row[column_index["campaign_id"]].strip()
    if not campaign_id:
        raise MalformedRowError("campaign_id is empty")
    if UNDECODABLE_CHARACTER in campaign_id:
        raise MalformedRowError("campaign_id contains bytes that are not valid UTF-8")
    validate_date(row[column_index["date"]])

    return AdRecord(
        campaign_id=campaign_id,
        impressions=parse_non_negative_int(row[column_index["impressions"]], "impressions"),
        clicks=parse_non_negative_int(row[column_index["clicks"]], "clicks"),
        spend_cents=parse_spend_cents(row[column_index["spend"]]),
        conversions=parse_non_negative_int(row[column_index["conversions"]], "conversions"),
    )


def build_column_index(header: list[str]) -> dict[str, int]:
    names = [name.strip() for name in header]
    missing = [column for column in REQUIRED_COLUMNS if column not in names]
    if missing:
        raise InputFileError(f"header is missing required columns: {', '.join(missing)}")
    return {column: names.index(column) for column in REQUIRED_COLUMNS}


def read_records(path: Path, report: ReadReport) -> Iterator[AdRecord]:
    """Yield valid records from ``path``; skipped rows are counted in ``report``.

    Raises ``InputFileError`` if the file is missing, unreadable, empty or
    has no usable header.
    """
    try:
        # utf-8-sig drops a BOM if one is present; newline="" lets the csv
        # module handle the file's CRLF line endings.
        with open(path, newline="", encoding="utf-8-sig", errors="replace") as handle:
            reader = csv.reader(handle)
            header = next(reader, None)
            if header is None:
                raise InputFileError(f"input file is empty: {path}")
            column_index = build_column_index(header)
            width = len(header)

            for row in reader:
                if not row:
                    continue
                report.rows_read += 1
                try:
                    yield parse_row(row, column_index, width)
                except MalformedRowError as error:
                    report.record_skip(reader.line_num, str(error))
    except FileNotFoundError:
        raise InputFileError(f"input file not found: {path}") from None
    except IsADirectoryError:
        raise InputFileError(f"input path is a directory: {path}") from None
    except PermissionError:
        raise InputFileError(f"input file is not readable: {path}") from None
    except csv.Error as error:
        raise InputFileError(f"input file is not valid CSV: {error}") from None
