# Ad Performance Aggregator

CLI that aggregates a large ad performance CSV (~1 GB) by `campaign_id` and
writes the top 10 campaigns by CTR and by CPA.

> Work in progress: setup, usage, benchmark and output sections will be
> filled in once the CLI is complete.

## Running the tests

Requires Python 3.10+. Only the standard library is used.

```bash
python3 -m unittest discover -s tests -t .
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

`CTR` and `CPA` are computed as exact fractions and only rounded when written,
so ranking compares exact values rather than rounded ones.

### Rows sharing a (campaign_id, date) are all summed

The dataset has only 9,050 distinct `(campaign_id, date)` pairs across
26.8 million rows, so each pair appears thousands of times. The CSV has no
row identifier, and the challenge asks for totals per `campaign_id` without
mentioning deduplication, so each row is treated as an independent record
and every row is added to its campaign's totals. Deduplicating on
`(campaign_id, date)` would discard over 99.9% of the data.

### Malformed rows are skipped, not fatal

A row is skipped and counted when it has the wrong number of fields, an empty
`campaign_id`, a date that is not `YYYY-MM-DD`, a numeric field that is not a
non-negative number, a `spend` with more than 2 decimal places, or bytes that
are not valid UTF-8. Blank lines are ignored. Problems that make the whole file
unusable (missing file, empty file, missing required column) stop the program
with an error.

### Undefined metrics

`CPA` is undefined when a campaign has no conversions, and `CTR` when it has no
impressions. Such values are written as empty cells and those campaigns are
left out of the corresponding top 10 list.
