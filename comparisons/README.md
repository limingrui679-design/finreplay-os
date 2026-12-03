# Reference comparison

DuckDB reads the public XBRL extract. The offline reconciliation checks each row against the issuer’s filing accession, exact fiscal start and end, GAAP tag, unit and scale before comparing amounts with decimal arithmetic. It derives the expected facts from the PDF ledger and rejects missing or duplicate rows. The annual and third-quarter year-to-date windows use Apple’s fiscal calendar ending on the last Saturday of September.

[Measured comparison](results.csv) · [Implementation](benchmark.py) · [XBRL rows](xbrl.csv)

## Result

All 46 available matching values across 11 filings agree after scaling shares and dollars. The mirror supplies no matching FY2026 annual record. A separate SEC-rendered statement check covers eight FY2026 annual facts.

The public extract carries the GAAP tag, duration, unit multiplier and accession for every comparison. It distinguishes fiscal-year repurchase cash outflows from subsequent share cover counts, and makes it possible to reproduce the check without downloading the full mirror.

### FY2026 annual filing

Apple filed Form 10-K for September 26, 2026 on November 3, 2026, accession 0000320193-26-000026. The SEC index identifies the inline filing and extracted XBRL instance. The eight additional observations were collected from the first annual column of the SEC-rendered XBRL statements on December 3, 2026. Each row identifies the statement, unit and displayed value, including parentheses on cash outflows. [SEC filing index](https://www.sec.gov/Archives/edgar/data/320193/000032019326000026/0000320193-26-000026-index.htm) · [Operations (R3)](https://www.sec.gov/Archives/edgar/data/320193/000032019326000026/R3.htm) · [Cash flows (R8)](https://www.sec.gov/Archives/edgar/data/320193/000032019326000026/R8.htm)

Run `python -m comparisons.sec_rendered` to compare the [eight archived statement cells](sec-rendered-fy2026.csv) with the page-located PDF facts. The check covers net income, diluted EPS, basic and diluted weighted-average shares, operating cash flow, share-based compensation, capital expenditure and repurchase spending. This is agreement between two representations of the same filing. The 46 mirror observations have separate provenance. Raw FY2026 instance bytes and a full Companyfacts snapshot are outside this eight-cell extract.

## Reproduce

The optional full-source extraction checks the complete Parquet SHA-256 before selecting rows. This software-based corroboration is kept separate from the project’s independent human-review criterion.

Install the reference environment with `python -m pip install -r comparisons/requirements.txt`. From the repository root, run `python -m comparisons.check`. The command recomputes every row of the public comparison.

### Source reconstruction

[Fixed Companyfacts Parquet snapshot](https://huggingface.co/datasets/DenyTranDFW/edgar_xbrl_companyfacts/resolve/e4088db1b10363c29719508935991a851587d17c/Facts_UsGaap.parquet) · [Original filings](../examples/issuer_equity/filings.json). To rebuild the small extract, run `python -m comparisons.extract_xbrl /path/to/Facts_UsGaap.parquet` from the repository root. Full-source SHA-256 is checked before extraction.

[Upstream project](https://github.com/duckdb/duckdb) · [Upstream source snapshot inspected](https://github.com/duckdb/duckdb/tree/027bf36400d6d3288c8271b51298f42819478ecf)

### Which part of the EPS change came from earnings?

Rebuild the [published results](eps-attribution.csv) from the repository root.

```sh
python -m comparisons.eps_attribution
```
