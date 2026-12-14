"""Streaming reader for the ad performance CSV.

Rows are parsed and validated one line at a time, so memory use does not grow
with the size of the input file. Rows that fail validation are skipped and
recorded in a ``ReadReport`` instead of aborting the whole run.
"""

import csv
import datetime
import functools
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
DATE_CACHE_SIZE = 4096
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


# A dataset covers a limited range of days (181 distinct dates in 26.8 million
# rows), so caching the result skips almost every date parse.
@functools.lru_cache(maxsize=DATE_CACHE_SIZE)
def is_valid_date(value: str) -> bool:
    # fromisoformat() also accepts forms like "20250101"; the length check
    # pins the format to YYYY-MM-DD.
    if len(value) != 10:
        return False
    try:
        datetime.date.fromisoformat(value)
    except ValueError:
        return False
    return True


def validate_date(value: str) -> None:
    value = value.strip()
    if not is_valid_date(value):
        raise MalformedRowError(f"date is not a valid YYYY-MM-DD date: {value!r}")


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


def split_fields(line: str) -> list[str]:
    """Split one physical line into fields.

    The schema has no field that can contain a comma or a line break, so a
    plain split handles almost every line. Lines containing a quote go through
    the csv module, limited to that single line, so a stray or unclosed quote
    makes only its own line malformed instead of swallowing the lines after it.
    """
    if '"' not in line:
        return line.split(",")
    try:
        return next(csv.reader([line], strict=True))
    except csv.Error as error:
        raise MalformedRowError(f"invalid quoting: {error}") from None


def read_records(path: Path, report: ReadReport) -> Iterator[AdRecord]:
    """Yield valid records from ``path``; skipped rows are counted in ``report``.

    The file is read one physical line at a time, so line numbers in the
    report always match the file and a malformed line never affects another.

    Raises ``InputFileError`` if the file is missing, unreadable, empty or
    has no usable header.
    """
    try:
        # utf-8-sig drops a BOM if one is present; newline="" keeps line
        # endings untranslated so CRLF and LF files are both stripped below.
        with open(path, newline="", encoding="utf-8-sig", errors="replace") as handle:
            header_line = handle.readline()
            if not header_line:
                raise InputFileError(f"input file is empty: {path}")
            try:
                header = split_fields(header_line.rstrip("\r\n"))
            except MalformedRowError as error:
                raise InputFileError(f"header is not valid CSV: {error}") from None
            column_index = build_column_index(header)
            width = len(header)

            for line_number, line in enumerate(handle, start=2):
                line = line.rstrip("\r\n")
                if not line.strip():
                    continue
                report.rows_read += 1
                try:
                    yield parse_row(split_fields(line), column_index, width)
                except MalformedRowError as error:
                    report.record_skip(line_number, str(error))
    except FileNotFoundError:
        raise InputFileError(f"input file not found: {path}") from None
    except IsADirectoryError:
        raise InputFileError(f"input path is a directory: {path}") from None
    except PermissionError:
        raise InputFileError(f"input file is not readable: {path}") from None
