"""Check PDF and XBRL values against their filing and fiscal context."""

import csv
import json
from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path

import duckdb

from .extract_xbrl import TAGS

CASE = Path(__file__).resolve().parents[1] / "examples/issuer_equity"
PDF_UNITS = {"USD": "USD_millions", "shares": "thousand_shares", "USD/shares": "USD_per_share"}


def fiscal_start(year):
    # Apple's fiscal year ends on the last Saturday of September (10-K, Note 1).
    september_end = date(year - 1, 9, 30)
    last_saturday = september_end - timedelta(days=(september_end.weekday() - 5) % 7)
    return (last_saturday + timedelta(days=1)).isoformat()


XBRL = Path(__file__).with_name("xbrl.csv")


def measure(xbrl=XBRL):
    filings = {f["key"]: f for f in json.loads((CASE / "filings.json").read_text())}
    with (CASE / "facts.csv").open() as source:
        # The pinned mirror predates the 2026 10-K. Its 2026 Q3 filing is available.
        expected = {
            (r["key"], r["metric"]): r
            for r in csv.DictReader(source)
            if r["metric"] in TAGS and r["key"] != "2026"
        }
    rows = []
    with duckdb.connect() as db:
        records = db.execute(
            'SELECT key, metric, accession, gaap_tag, start, "end", xbrl_unit,'
            " scale, xbrl_value"
            " FROM read_csv(?, all_varchar=true) ORDER BY key, metric",
            [str(xbrl)],
        ).fetchall()
    for key, metric, accession, tag, start, end, unit, scale, value in records:
        fact = expected.pop((key, metric), None)
        if fact is None:
            raise ValueError(f"Unexpected or repeated evidence for {key}/{metric}")
        filing = filings[key]
        expected_tag, expected_unit, expected_scale = TAGS[metric]
        if (accession, tag, start, end, unit, int(scale)) != (
            filing["accession"],
            expected_tag,
            fiscal_start(filing["year"]),
            filing["as_of"],
            expected_unit,
            expected_scale,
        ):
            raise ValueError(f"Wrong filing context for {key}/{metric}")
        if (fact["form"], fact["filed"], fact["period"], fact["unit"]) != (
            filing["form"],
            filing["filed"],
            end,
            PDF_UNITS[unit],
        ):
            raise ValueError(f"PDF context disagrees for {key}/{metric}")
        pdf, normalized = Decimal(fact["value"]), Decimal(value) / expected_scale
        if pdf != normalized:
            raise ValueError(f"Values disagree for {key}/{metric}: {pdf}, {normalized}")
        rows.append([key, metric, tag, accession, format(pdf, ".6f"), format(normalized, ".6f")])
    if expected:
        raise ValueError(f"Missing evidence: {sorted(expected)}")
    return ["filing", "metric", "gaap_tag", "accession", "reported_pdf", "standardised_xbrl"], rows


if __name__ == "__main__":
    import sys

    columns, records = measure()
    output = csv.writer(sys.stdout, lineterminator="\n")
    output.writerow(columns)
    output.writerows(records)
