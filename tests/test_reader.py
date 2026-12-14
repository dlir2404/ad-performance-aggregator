import tempfile
import unittest
from pathlib import Path

from ad_aggregator.reader import (
    MAX_RECORDED_SKIPS,
    AdRecord,
    InputFileError,
    MalformedRowError,
    ReadReport,
    parse_non_negative_int,
    parse_spend_cents,
    read_records,
)

HEADER = "campaign_id,date,impressions,clicks,spend,conversions"


class ParseSpendCentsTest(unittest.TestCase):
    def test_two_decimal_places(self):
        self.assertEqual(parse_spend_cents("45.50"), 4550)

    def test_one_decimal_place_is_padded(self):
        self.assertEqual(parse_spend_cents("964.6"), 96460)

    def test_whole_dollars(self):
        self.assertEqual(parse_spend_cents("28"), 2800)

    def test_zero(self):
        self.assertEqual(parse_spend_cents("0.00"), 0)

    def test_surrounding_whitespace_is_ignored(self):
        self.assertEqual(parse_spend_cents(" 1.05 "), 105)

    def test_more_than_two_decimal_places_is_rejected(self):
        with self.assertRaisesRegex(MalformedRowError, "more than 2 decimal places"):
            parse_spend_cents("1.005")

    def test_invalid_values_are_rejected(self):
        for value in ["", "-1.00", "+1.00", "abc", "1.", ".5", "1.2.3", "1e3", "1,00", "1.-5"]:
            with self.subTest(value=value), self.assertRaises(MalformedRowError):
                parse_spend_cents(value)


class ParseNonNegativeIntTest(unittest.TestCase):
    def test_valid_values(self):
        self.assertEqual(parse_non_negative_int("12000", "impressions"), 12000)
        self.assertEqual(parse_non_negative_int("0", "impressions"), 0)
        self.assertEqual(parse_non_negative_int(" 7 ", "clicks"), 7)

    def test_invalid_values_are_rejected(self):
        # int() alone would accept "+5", "1_000" and "²"-style digits.
        for value in ["", "-5", "+5", "1.0", "1_000", "abc", "²", "1e3"]:
            with self.subTest(value=value), self.assertRaises(MalformedRowError):
                parse_non_negative_int(value, "clicks")

    def test_error_names_the_column(self):
        with self.assertRaisesRegex(MalformedRowError, "conversions"):
            parse_non_negative_int("x", "conversions")


class ReadRecordsTest(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)

    def write_file(self, content: str | bytes) -> Path:
        path = Path(self.directory.name) / "input.csv"
        if isinstance(content, str):
            content = content.encode("utf-8")
        path.write_bytes(content)
        return path

    def read_all(self, path: Path) -> tuple[list[AdRecord], ReadReport]:
        report = ReadReport()
        return list(read_records(path, report)), report

    def test_reads_valid_rows(self):
        path = self.write_file(
            f"{HEADER}\n"
            "CMP001,2025-01-01,12000,300,45.50,12\n"
            "CMP002,2025-01-01,8000,120,28.00,4\n"
        )
        records, report = self.read_all(path)
        self.assertEqual(
            records,
            [
                AdRecord("CMP001", 12000, 300, 4550, 12),
                AdRecord("CMP002", 8000, 120, 2800, 4),
            ],
        )
        self.assertEqual((report.rows_read, report.rows_skipped), (2, 0))

    def test_handles_crlf_line_endings(self):
        # The real dataset uses CRLF line endings, header included.
        path = self.write_file(f"{HEADER}\r\nCMP001,2025-01-01,10,1,1.5,0\r\n")
        records, _ = self.read_all(path)
        self.assertEqual(records, [AdRecord("CMP001", 10, 1, 150, 0)])

    def test_handles_byte_order_mark(self):
        path = self.write_file(b"\xef\xbb\xbf" + f"{HEADER}\nCMP001,2025-01-01,10,1,1.00,1\n".encode())
        records, _ = self.read_all(path)
        self.assertEqual(len(records), 1)

    def test_columns_are_located_by_header_name(self):
        path = self.write_file(
            "spend,conversions,campaign_id,clicks,impressions,date\n"
            "2.50,1,CMP009,5,100,2025-01-01\n"
        )
        records, _ = self.read_all(path)
        self.assertEqual(records, [AdRecord("CMP009", 100, 5, 250, 1)])

    def test_malformed_rows_are_skipped_and_reported(self):
        path = self.write_file(
            f"{HEADER}\n"
            "CMP001,2025-01-01,100,10,1.00,1\n"  # line 2: valid
            "CMP001,2025-01-01,100,10,1.00\n"  # line 3: missing field
            ",2025-01-01,100,10,1.00,1\n"  # line 4: empty campaign_id
            "CMP001,2025-13-01,100,10,1.00,1\n"  # line 5: bad date
            "CMP001,2025-01-01,abc,10,1.00,1\n"  # line 6: bad impressions
            "CMP001,2025-01-01,100,10,1.005,1\n"  # line 7: 3 decimal places
            "CMP001,2025-01-01,100,-1,1.00,1\n"  # line 8: negative clicks
            "CMP002,2025-01-02,200,20,2.00,2\n"  # line 9: valid
        )
        records, report = self.read_all(path)

        self.assertEqual([r.campaign_id for r in records], ["CMP001", "CMP002"])
        self.assertEqual(report.rows_read, 8)
        self.assertEqual(report.rows_skipped, 6)
        self.assertEqual([s.line_number for s in report.first_skipped], [3, 4, 5, 6, 7, 8])
        self.assertIn("expected 6 fields", report.first_skipped[0].reason)
        self.assertIn("more than 2 decimal places", report.first_skipped[4].reason)

    def test_date_must_be_yyyy_mm_dd(self):
        path = self.write_file(f"{HEADER}\nCMP001,20250101,100,10,1.00,1\n")
        records, report = self.read_all(path)
        self.assertEqual(records, [])
        self.assertIn("date", report.first_skipped[0].reason)

    def test_invalid_utf8_skips_only_that_row(self):
        path = self.write_file(
            HEADER.encode() + b"\n"
            b"CMP\xff01,2025-01-01,100,10,1.00,1\n"
            b"CMP002,2025-01-01,100,10,1.00,1\n"
        )
        records, report = self.read_all(path)
        self.assertEqual([r.campaign_id for r in records], ["CMP002"])
        self.assertEqual(report.rows_skipped, 1)

    def test_unclosed_quote_skips_only_its_own_line(self):
        path = self.write_file(
            f"{HEADER}\n"
            "CMP001,2025-01-01,100,10,1.00,1\n"
            '"CMP002,2025-01-01,100,10,1.00,1\n'
            "CMP003,2025-01-01,100,10,1.00,1\n"
            "CMP004,2025-01-01,100,10,1.00,1\n"
        )
        records, report = self.read_all(path)
        self.assertEqual([r.campaign_id for r in records], ["CMP001", "CMP003", "CMP004"])
        self.assertEqual((report.rows_read, report.rows_skipped), (4, 1))
        self.assertEqual(report.first_skipped[0].line_number, 3)
        self.assertIn("invalid quoting", report.first_skipped[0].reason)

    def test_unclosed_quote_in_large_file_does_not_abort(self):
        # Previously the quote swallowed the rest of the file into one field
        # and hit the csv field size limit, which stopped the whole run.
        valid_rows = "CMP003,2025-01-01,100,10,1.00,1\n" * 20_000
        path = self.write_file(f'{HEADER}\n"CMP002,2025-01-01,100,10,1.00,1\n{valid_rows}')
        records, report = self.read_all(path)
        self.assertEqual(len(records), 20_000)
        self.assertEqual(report.rows_skipped, 1)

    def test_very_long_quoted_field_skips_only_its_line(self):
        long_id = "C" * 200_000
        path = self.write_file(
            f'{HEADER}\n"{long_id}",2025-01-01,100,10,1.00,1\nCMP002,2025-01-01,100,10,1.00,1\n'
        )
        records, report = self.read_all(path)
        self.assertEqual([r.campaign_id for r in records], ["CMP002"])
        self.assertEqual(report.rows_skipped, 1)

    def test_properly_quoted_fields_are_read(self):
        path = self.write_file(f'{HEADER}\n"CMP,001","2025-01-01",100,10,"1.50",1\n')
        records, _ = self.read_all(path)
        self.assertEqual(records, [AdRecord("CMP,001", 100, 10, 150, 1)])

    def test_header_with_invalid_quoting(self):
        path = self.write_file('"campaign_id,date,impressions,clicks,spend,conversions\n')
        with self.assertRaisesRegex(InputFileError, "header is not valid CSV"):
            self.read_all(path)

    def test_blank_lines_are_ignored(self):
        path = self.write_file(f"{HEADER}\n\nCMP001,2025-01-01,100,10,1.00,1\n   \r\n\t\n\n")
        records, report = self.read_all(path)
        self.assertEqual(len(records), 1)
        self.assertEqual((report.rows_read, report.rows_skipped), (1, 0))

    def test_only_the_first_skips_are_kept_in_detail(self):
        bad_rows = "CMP001,bad-date,1,1,1.00,1\n" * (MAX_RECORDED_SKIPS + 5)
        path = self.write_file(f"{HEADER}\n{bad_rows}")
        _, report = self.read_all(path)
        self.assertEqual(report.rows_skipped, MAX_RECORDED_SKIPS + 5)
        self.assertEqual(len(report.first_skipped), MAX_RECORDED_SKIPS)

    def test_header_only_file_yields_nothing(self):
        path = self.write_file(f"{HEADER}\n")
        records, report = self.read_all(path)
        self.assertEqual((records, report.rows_read), ([], 0))

    def test_missing_file(self):
        with self.assertRaisesRegex(InputFileError, "not found"):
            self.read_all(Path(self.directory.name) / "missing.csv")

    def test_directory_instead_of_file(self):
        with self.assertRaisesRegex(InputFileError, "directory"):
            self.read_all(Path(self.directory.name))

    def test_empty_file(self):
        with self.assertRaisesRegex(InputFileError, "empty"):
            self.read_all(self.write_file(""))

    def test_missing_required_column(self):
        path = self.write_file("campaign_id,date,impressions,clicks,spend\nCMP001,2025-01-01,1,1,1.00\n")
        with self.assertRaisesRegex(InputFileError, "conversions"):
            self.read_all(path)


if __name__ == "__main__":
    unittest.main()
