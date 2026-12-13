# Replay Q3 information on a fixed EDGAR clock

We paired 30 SEC filings from [Berkshire Hathaway](https://www.sec.gov/edgar/browse/?CIK=1067983) with the [reconciled issuer balances](../replication/berkshire.csv). The 2011 reports supply a full prior year for the seasonal benchmark. The replay uses all 14 subsequent years through 2025. We left 2010 out because we could verify an archive modification time for Q3 but lacked its acceptance header.

| 4 pm Eastern cutoff | Q3 reports usable | Carry error | Pace error | Prior Q4 move error |
| --- | ---: | ---: | ---: | ---: |
| November 1 | 0 | 101.75 | 101.75 | 101.75 |
| November 3 | 3 | 102.05 | 102.31 | 106.30 |
| November 5 | 8 | 95.13 | 94.15 | 100.87 |
| November 7 | 11 | 82.38 | 77.91 | 88.72 |
| November 10 | 14 | 32.93 | 13.54 | 33.93 |

Mean absolute errors are in basis points of the Q3 share count. Each origin uses only filings accepted before the cutoff and carrying a filing date no later than the cutoff. Calendar dates include weekends. In a second replay every acceptance incurs a 24-hour processing delay. At November 5 this changes the pace error from 94.15 to 96.02 bp and carry from 95.13 to 96.53 bp.

## What crossed the cutoff?

The [source ledger](edgar.csv) gives accession codes, original SEC pages, accepted times in Eastern time and filing dates for each 10-Q and 10-K. For 2019 Q3 the SEC header provides the timestamp directly. The six third-quarter reports unavailable on November 5 first enter the following scheduled runs.

| Q3 year | Accepted, Eastern | Next eligible run |
| --- | --- | --- |
| 2014 | Nov 7, 17:01:47 | Nov 10 |
| 2015 | Nov 6, 16:17:04 | Nov 7 |
| 2020 | Nov 9, 06:08:26 | Nov 10 |
| 2021 | Nov 8, 06:06:05 | Nov 10 |
| 2022 | Nov 7, 06:04:15 | Nov 7 |
| 2023 | Nov 6, 06:05:03 | Nov 7 |

For example, [the 2014 report](https://www.sec.gov/Archives/edgar/data/1067983/000119312514403605/0001193125-14-403605-index.htm) missed even the November 7 cutoff. This comparison measures the information available under a specified SEC acceptance rule. The timestamps cannot establish the first public release across all channels or exact distribution delays.

## Design and checks

The scope stays with the two observations per year used in the [prior study](../replication/README.md). Until Q3 qualifies, all methods use the last December balance. The resulting delay penalty depends on that fallback. A user with Q1 or Q2 balances would face a different comparison.

After Q3 qualifies, carry holds it fixed, pace extrapolates the year-to-date net movement over the remaining 92 days, and seasonal adds the previous Q4 change. The Q3 denominator enters only when scoring. On November 10 all three rules reproduce the original year-by-year errors exactly over the 14 common years. The [results](results.json) include both clock assumptions, each delayed year, medians and individual errors. Repeated cutoffs reuse the same targets.

Run from this directory with standard-library Python 3.11 or later and IANA time zone data. The script checks the SHA-256 digests of both ledgers, validates issuer, form, dates and share reconciliation, and compares the full recomputation against the saved output. Omit `--check` to regenerate it.

```sh
python -B experiment.py --root /path/to/finreplay-os --check
```
