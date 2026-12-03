# Reference comparison

DuckDB joins as-filed financial statement values from the project’s PDF evidence with US-GAAP Companyfacts values from a separately distributed public XBRL snapshot. The match requires the original filing accession, same period end, correct duration, GAAP concept and reporting unit.

[Measured comparison](results.csv) · [Implementation](benchmark.py) · [XBRL rows](xbrl.csv)

## Result

All 46 available matching values across 11 filings agree after scaling shares and dollars. The mirror supplies no matching FY2026 annual record. The FY2026 annual calculations continue to use the original 10-K pages and the existing independent Decimal reconciliation.

The public extract carries the GAAP tag, duration, unit multiplier and accession for every comparison. It distinguishes fiscal-year repurchase cash outflows from subsequent share cover counts, and makes it possible to reproduce the check without downloading the full mirror.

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
