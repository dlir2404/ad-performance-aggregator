"""Runs aggregator.py as a separate process, exactly as a user would."""

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
SCRIPT = PROJECT_ROOT / "aggregator.py"

INPUT_ROWS = [
    "campaign_id,date,impressions,clicks,spend,conversions",
    # CMP001 has two rows with the same date: both are summed.
    "CMP001,2025-01-01,1000,50,10.00,2",
    "CMP001,2025-01-01,1000,50,10.5,3",
    "CMP002,2025-01-01,1000,80,30.00,0",  # no conversions: CPA empty, not in CPA list
    "CMP003,2025-01-01,0,0,5,1",  # no impressions: CTR empty, not in CTR list
    "CMP004,2025-01-02,2000,100,8.00,2",  # CTR ties with CMP001
    "CMP005,2025-01-01,1000,10,1.00,1",
    "CMP006,2025-01-01,1000,11,2.00,1",
    "CMP007,2025-01-01,1000,12,3.00,1",
    "CMP008,2025-01-01,1000,13,6.00,1",
    "CMP009,2025-01-01,1000,14,7.00,1",
    "CMP010,2025-01-01,1000,15,8.00,1",
    "CMP011,2025-01-01,1000,16,9.00,1",
    "CMP012,2025-01-01,1000,17,1.00,8",  # CPA 0.125 rounds half up to 0.13
    "CMP013,2025-01-01,3,1,10.00,1",  # CTR 1/3
    "CMP005,2025-01-01,abc,10,1.00,1",  # malformed: impressions
    "CMP006,2025-01-01,1000,11,2.00",  # malformed: missing field
]

HEADER = "campaign_id,total_impressions,total_clicks,total_spend,total_conversions,CTR,CPA\n"

EXPECTED_TOP_CTR = HEADER + (
    "CMP013,3,1,10.00,1,0.3333,10.00\n"
    "CMP002,1000,80,30.00,0,0.0800,\n"
    "CMP001,2000,100,20.50,5,0.0500,4.10\n"
    "CMP004,2000,100,8.00,2,0.0500,4.00\n"
    "CMP012,1000,17,1.00,8,0.0170,0.13\n"
    "CMP011,1000,16,9.00,1,0.0160,9.00\n"
    "CMP010,1000,15,8.00,1,0.0150,8.00\n"
    "CMP009,1000,14,7.00,1,0.0140,7.00\n"
    "CMP008,1000,13,6.00,1,0.0130,6.00\n"
    "CMP007,1000,12,3.00,1,0.0120,3.00\n"
)

EXPECTED_TOP_CPA = HEADER + (
    "CMP012,1000,17,1.00,8,0.0170,0.13\n"
    "CMP005,1000,10,1.00,1,0.0100,1.00\n"
    "CMP006,1000,11,2.00,1,0.0110,2.00\n"
    "CMP007,1000,12,3.00,1,0.0120,3.00\n"
    "CMP004,2000,100,8.00,2,0.0500,4.00\n"
    "CMP001,2000,100,20.50,5,0.0500,4.10\n"
    "CMP003,0,0,5.00,1,,5.00\n"
    "CMP008,1000,13,6.00,1,0.0130,6.00\n"
    "CMP009,1000,14,7.00,1,0.0140,7.00\n"
    "CMP010,1000,15,8.00,1,0.0150,8.00\n"
)


class EndToEndTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.workdir = Path(directory.name)
        self.input_path = self.workdir / "ad_data.csv"
        # CRLF line endings, like the real dataset.
        self.input_path.write_bytes(("\r\n".join(INPUT_ROWS) + "\r\n").encode("utf-8"))

    def run_aggregator(self, *args: str) -> subprocess.CompletedProcess:
        return subprocess.run(
            [sys.executable, str(SCRIPT), *args],
            capture_output=True,
            text=True,
            cwd=PROJECT_ROOT,
        )

    def test_writes_expected_top_10_files(self):
        output_dir = self.workdir / "results"
        result = self.run_aggregator("--input", str(self.input_path), "--output", str(output_dir))

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual((output_dir / "top10_ctr.csv").read_text(encoding="utf-8"), EXPECTED_TOP_CTR)
        self.assertEqual((output_dir / "top10_cpa.csv").read_text(encoding="utf-8"), EXPECTED_TOP_CPA)
        self.assertIn("Processed 16 rows (2 skipped), 13 campaigns", result.stdout)

    def test_malformed_rows_are_reported_on_stderr(self):
        result = self.run_aggregator("--input", str(self.input_path), "--output", str(self.workdir / "out"))

        self.assertEqual(result.returncode, 0)
        self.assertIn("warning: skipped 2 malformed rows out of 16", result.stderr)
        self.assertIn("line 16: impressions is not a non-negative integer", result.stderr)
        self.assertIn("line 17: expected 6 fields, got 5", result.stderr)

    def test_singular_counts_are_worded_correctly(self):
        self.input_path.write_text(
            INPUT_ROWS[0] + "\nCMP001,2025-01-01,10,1,1.00,1\nCMP001,bad,10,1,1.00,1\n", encoding="utf-8"
        )
        result = self.run_aggregator("--input", str(self.input_path), "--output", str(self.workdir / "out"))

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("warning: skipped 1 malformed row out of 2", result.stderr)
        self.assertIn("Processed 2 rows (1 skipped), 1 campaign in", result.stdout)

    def test_creates_nested_output_directory(self):
        output_dir = self.workdir / "a" / "b"
        result = self.run_aggregator("--input", str(self.input_path), "--output", str(output_dir))

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue((output_dir / "top10_ctr.csv").is_file())
        self.assertTrue((output_dir / "top10_cpa.csv").is_file())

    def test_missing_input_file_fails_cleanly(self):
        result = self.run_aggregator("--input", str(self.workdir / "missing.csv"), "--output", str(self.workdir))

        self.assertEqual(result.returncode, 1)
        self.assertIn("error: input file not found", result.stderr)
        self.assertNotIn("Traceback", result.stderr)

    def test_output_path_that_is_a_file_fails_cleanly(self):
        blocker = self.workdir / "not_a_directory"
        blocker.write_text("")
        result = self.run_aggregator("--input", str(self.input_path), "--output", str(blocker))

        self.assertEqual(result.returncode, 1)
        self.assertIn("error: cannot write results", result.stderr)
        self.assertNotIn("Traceback", result.stderr)

    def test_input_argument_is_required(self):
        result = self.run_aggregator()

        self.assertEqual(result.returncode, 2)
        self.assertIn("--input", result.stderr)

    def test_file_with_only_malformed_rows_fails(self):
        self.input_path.write_text(INPUT_ROWS[0] + "\nCMP001,bad,1,1,1.00,1\n", encoding="utf-8")
        output_dir = self.workdir / "results"
        result = self.run_aggregator("--input", str(self.input_path), "--output", str(output_dir))

        self.assertEqual(result.returncode, 1)
        self.assertIn("line 2: date is not a valid", result.stderr)
        self.assertIn("error: no valid rows found", result.stderr)
        self.assertFalse(output_dir.exists())

    def test_header_only_file_fails(self):
        self.input_path.write_text(INPUT_ROWS[0] + "\n", encoding="utf-8")
        result = self.run_aggregator("--input", str(self.input_path), "--output", str(self.workdir / "results"))

        self.assertEqual(result.returncode, 1)
        self.assertIn("error: no valid rows found", result.stderr)

if __name__ == "__main__":
    unittest.main()
