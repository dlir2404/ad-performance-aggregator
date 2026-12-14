# Ad Performance Aggregator

A command-line tool that reads a large ad performance CSV (~1 GB, 26.8 million
rows), aggregates it by `campaign_id`, and writes two reports:

- `top10_ctr.csv`: the 10 campaigns with the highest CTR
- `top10_cpa.csv`: the 10 campaigns with the lowest CPA (campaigns with no
  conversions are excluded)

The results for the challenge dataset are committed in [`results/`](results/).

## Setup

Requirements: Python 3.10 or newer (developed and tested with Python 3.12).
No third-party packages are needed.

```bash
git clone https://github.com/dlir2404/ad-performance-aggregator.git
cd ad-performance-aggregator
```

The dataset is stored with Git LFS in the challenge repository, so the "raw"
link only returns a small pointer file. Download the real archive (363 MB) and
unzip it:

```bash
curl -L -o ad_data.csv.zip https://media.githubusercontent.com/media/flinters-vietnam/recruitment/main/fv-sec-001-software-engineer-challenge/ad_data.csv.zip
unzip ad_data.csv.zip
```

`ad_data.csv` and the archive are listed in `.gitignore`.

## Usage

```bash
python3 aggregator.py --input ad_data.csv --output results/
```

| Option     | Required | Default   | Description                                  |
|------------|----------|-----------|----------------------------------------------|
| `--input`  | yes      |           | Path to the input CSV file                   |
| `--output` | no       | `results` | Directory for the result files (created if missing) |

Example output:

```text
Processed 26843544 rows (0 skipped), 50 campaigns in 35.9s
Wrote results/top10_ctr.csv
Wrote results/top10_cpa.csv
```

Malformed rows are skipped and reported on stderr with their line number and
the reason (the first 10 are listed in detail):

```text
warning: skipped 2 malformed rows out of 16
  line 16: impressions is not a non-negative integer: 'abc'
  line 17: expected 6 fields, got 5
```

Exit codes: `0` success, `1` input or output error (missing file, empty file,
missing column, no valid rows, unwritable output directory), `2` invalid
command-line arguments.

### Output format

Both files have the columns
`campaign_id,total_impressions,total_clicks,total_spend,total_conversions,CTR,CPA`.
`total_spend` and `CPA` have 2 decimal places and `CTR` has 4, rounded half up.
An undefined metric (CPA with no conversions, CTR with no impressions) is an
empty cell.

### Docker

```bash
docker build -t ad-aggregator .
docker run --rm -v "$PWD:/data" ad-aggregator --input /data/ad_data.csv --output /data/results
```

## Running the tests

```bash
python3 -m unittest discover -s tests -t .
```

The suite has unit tests for parsing, aggregation, ranking and formatting, and
end-to-end tests that run `aggregator.py` as a separate process against a small
CSV with known expected output (ties, zero conversions, zero impressions,
half-up rounding, malformed rows, CRLF line endings, error exit codes).

## Libraries used

Only the Python standard library: `csv` (parsing and writing), `fractions`
(exact CTR/CPA), `argparse` (CLI), `dataclasses`, `pathlib`, `datetime`
(date validation) and `unittest` (tests).

## Benchmark

Measured on an Apple M3 Pro (36 GB RAM), macOS, Python 3.12.12, with the full
1,043,304,870-byte `ad_data.csv`, using `/usr/bin/time -l`. Three runs:

| Run | Wall time | Peak memory (max RSS) |
|-----|-----------|-----------------------|
| 1   | 35.91 s   | 21.6 MiB              |
| 2   | 35.49 s   | 21.5 MiB              |
| 3   | 35.67 s   | 21.7 MiB              |

- **Processing time:** about 36 seconds for the 1 GB file.
- **Peak memory:** about 22 MiB.

The full log is in [`benchmarks/benchmark.log`](benchmarks/benchmark.log).
To reproduce (the script can be run from any directory):

```bash
scripts/benchmark.sh ad_data.csv 3
```

The first version took about 40 seconds. Two changes brought it to about 36:
lines without a quote character are split with `str.split` instead of going
through the `csv` module, and date validation results are cached (the dataset
has only 181 distinct dates). The cache alone saved only about 3%.

Running the current version in Docker (`python:3.12-slim`, Python 3.12.16) on
the same machine, with the dataset mounted read-only, took 38.7 seconds and
produced result files byte-identical to `results/` (the first version took
45.6 seconds in Docker).

Memory stays flat because the file is read one row at a time and only the
running totals per campaign are kept (50 campaigns in this dataset). Memory
grows with the number of distinct campaigns, not with the number of rows.

The run is CPU-bound in a single process. It could be made faster by splitting
the file into byte ranges processed in parallel and merging the per-campaign
totals; this was not done because about 36 seconds is acceptable for a batch
job and the single-process version is simpler to read and verify.

## Project structure

```text
aggregator.py            entry point
ad_aggregator/
  reader.py              streaming CSV reader and row validation
  aggregate.py           per-campaign totals, exact CTR and CPA
  ranking.py             top 10 by CTR and by CPA
  writer.py              half-up formatting and CSV output
  cli.py                 argument parsing, warnings, exit codes
tests/                   unit and end-to-end tests
results/                 output for the challenge dataset
benchmarks/              benchmark log
scripts/benchmark.sh     benchmark script
REVIEW.md                self-review written by a separate Claude session
                         acting as a grader (Q1, N2, N4, N6, N7, N8 fixed since)
```

## Design decisions

### Spend is summed as integer cents

Every `spend` value in the dataset has at most 2 decimal places (checked over
all 26,843,544 rows: 24,158,955 have 2 decimals, 2,684,589 have 1). Values are
therefore parsed straight into integer cents (`964.6` → `96460`) and summed as
integers, which is exact. Summing the same values as floats accumulates
rounding error (up to ~2e-5 USD per campaign on this dataset); that error does
not change the 2-decimal output today, but it could on other data, so exact
arithmetic is used instead. A `spend` value with more than 2 decimal places is
treated as a malformed row.

### Rows sharing a (campaign_id, date) are all summed

The dataset has only 9,050 distinct `(campaign_id, date)` pairs across
26.8 million rows, so each pair appears thousands of times. The CSV has no
row identifier, and the challenge asks for totals per `campaign_id` without
mentioning deduplication, so each row is treated as an independent record
and every row is added to its campaign's totals. Deduplicating on
`(campaign_id, date)` would discard over 99.9% of the data.

### Ranking uses exact values, not rounded ones

`CTR` and `CPA` are computed as exact fractions and only rounded when written.
Rankings compare the exact values, and only campaigns whose exact values are
equal are ordered by `campaign_id` ascending.

This matters for this dataset: the campaigns are very close to each other, so
all 10 rows in `top10_ctr.csv` show a CTR of `0.0275`, and several rows in
`top10_cpa.csv` share a CPA (for example `CMP049` and `CMP032` both show
`19.30`). These are not ties. For example, `CMP005` (CTR ≈ 0.0275213) ranks
above `CMP022` (CTR ≈ 0.0275195); the difference is beyond the 4 decimals
that are written. Ranking by the rounded values would give a different order, so the order
in the files is correct even though the displayed values look equal. The
number format follows the challenge (4 decimals for CTR, 2 for CPA).

### Rounding is half up

Values are rounded half up with integer arithmetic (`0.125` → `0.13`). Python's
`round()` and `format()` round half to even and work on binary floats, which
would give `0.12` here.

### Malformed rows are skipped, not fatal

A row is skipped and counted when it has the wrong number of fields, an empty
`campaign_id`, a date that is not `YYYY-MM-DD`, a numeric field that is not a
non-negative number, a `spend` with more than 2 decimal places, or bytes that
are not valid UTF-8 (so one bad byte skips one row instead of stopping the
whole file). Blank and whitespace-only lines are ignored. Problems that make
the whole file unusable (missing file, empty file, missing required column)
stop the program with an error. Consistency between columns (for example more clicks than
impressions) is not checked, since the challenge does not define it as
invalid.

Columns are located by their header name, so a file with the same columns in
a different order is still read correctly.

The file is read one physical line at a time. No field in the schema can
contain a comma or a line break, so a line without a quote character is split
with `str.split(",")`, and only a line that contains `"` is parsed with the
`csv` module, limited to that line. This means a stray or unclosed quote
makes only its own line malformed. Reading the whole file with `csv.reader`
would let one unclosed quote swallow every following line into a single field,
which either silently drops valid rows or stops the whole run when the field
grows past the `csv` size limit. The trade-off is that quoted fields spanning
several lines are not supported; the challenge schema has none.

### No valid rows is an error

If the input has a header but not a single valid row (every row is malformed,
or there are no data rows), the program reports the skipped rows, prints
`error: no valid rows found`, writes no result files and exits with `1`.
Header-only result files with exit code `0` would look like a successful run
to a scheduler or a pipeline, while in practice an input with no usable data
almost always means the wrong file or a broken export.

### Undefined metrics

`CPA` is undefined when a campaign has no conversions, and `CTR` when it has no
impressions. Such values are written as empty cells and those campaigns are
left out of the corresponding top 10 list. The challenge dataset has no rows
with zero impressions and no campaign with zero total conversions.
