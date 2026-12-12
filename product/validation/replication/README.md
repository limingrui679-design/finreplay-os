# When the average and the median point to different rules

At Berkshire Hathaway, continuing the first nine months' pace cut mean absolute error to **13.19 basis points**, compared with **30.88** for carrying the third-quarter balance forward. Its median error was slightly higher. The pace rule won eight comparisons, lost six and tied one. Large errors in a few years explain much of the average difference.

| Q3 rule | Mean absolute error (bp) | Median absolute error (bp) | Years beating hold |
| --- | ---: | ---: | ---: |
| Hold Q3 | 30.88 | 4.28 | Reference |
| Current pace | 13.19 | 4.96 | 8 |
| Prior Q4 change | 31.88 | 15.55 | 7 |
| Fitted pace | 14.52 | 8.16 | 4 |
| Freeze B shares | 35.26 | 40.63 | 6 |

Each error is the absolute difference from actual year-end shares divided by the Q3 balance, multiplied by 10,000. The [yearly results](results.json) report forecasts and outcomes in Class A equivalents. Holding out any four years from scoring still leaves a lower mean error for current pace than for hold. Removing five reverses that result in 2 of 3,003 subsets, including removal of 2019–2023. These overlapping subsets measure sensitivity to the scoring years. They provide no confidence level.

## Reconciling the two share classes

The [issuer archive](https://www.berkshirehathaway.com/reports.html) contains the [third-quarter](https://www.berkshirehathaway.com/qtrly/3rdqtr24.pdf#page=24) and [annual](https://www.berkshirehathaway.com/2024ar/2024ar.pdf#page=126) reports. The [projection](berkshire.csv) links each of 32 reports for FY2010–25 to its PDF page numbers and SHA-256. Both classes use period-end outstanding counts. Where reported, issued shares minus treasury shares must reproduce each balance. The calculation keeps integer units of `1,500 × A + B` to cancel conversions between classes. After division by 1,500, each result must agree with the note's rounded Class A equivalent within half a share. The prior December comparison must also match the preceding annual report.

For example, at Q3 2024 the issuer reported 552,210 Class A and 1,328,097,016 Class B shares. Together they represent 1,437,608 Class A equivalents to the nearest share. The deliberately incomplete **Freeze B shares** variant extends only the change in A. Its large median error illustrates the cost of ignoring movements between classes.

## How each forecast is constructed

Each December 1 from 2011 to 2025, only earlier reports enter the replay. The dates are signature dates on quarterly filings and audit dates on annual statements. This retrospective design establishes document order. Exact market availability and investment performance are outside its scope.

The [original replay](../README.md) independently reproduces the three fixed rules. Hold uses the September balance. Current pace adds the change since last December scaled by remaining days over elapsed days. Prior Q4 change adds the previous September-to-December change. All horizons are 92 days.

**Fitted pace** multiplies the projected change by a fraction between zero and one. The weight minimizes absolute error in basis points over earlier forecasts. Divide each realized change by the corresponding projected change, weighting each ratio by the absolute projected change in basis points. The upper weighted median, clipped to the allowed range, solves this problem. Zero changes provide no information. The first forecast uses full pace. The script checks the solution against all breakpoints and endpoints using rational arithmetic. It reveals the year-end target only after prediction. Fitting this extra parameter increased mean and median error relative to current pace.

## Reproduce

From this directory, Python 3.11 or later recomputes the study from the pinned, checksum-verified projection using the standard library. Omit `--check` to refresh the output.

```sh
python -B experiment.py --root /path/to/finreplay-os --check
```

The optional source audit uses PyMuPDF, tested with 2.1. It downloads missing issuer reports into a separate directory and compares all extracted rows and file digests with the pinned CSV. Omit `--download` when the PDFs are already present.

```sh
python -B extract.py --cache /path/to/report-cache --download
```
