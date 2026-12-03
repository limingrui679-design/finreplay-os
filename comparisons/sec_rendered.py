"""Match the SEC's rendered annual XBRL statement cells with the issuer's PDF ledger."""

import csv
import json
from decimal import Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent
CASE = HERE.parent / "examples/issuer_equity"
OBSERVATIONS = HERE / "sec-rendered-fy2026.csv"
REPORTS = {
    "net_income": "R3.htm",
    "eps": "R3.htm",
    "basic_average": "R3.htm",
    "diluted_average": "R3.htm",
    "sbc": "R8.htm",
    "cfo": "R8.htm",
    "capex": "R8.htm",
    "cash_repurchase": "R8.htm",
}
CASH_OUTFLOWS = {"capex", "cash_repurchase"}


def check(rows):
    filing = next(f for f in json.loads((CASE / "filings.json").read_text()) if f["key"] == "2026")
    with (CASE / "facts.csv").open() as src:
        pdf = {r["metric"]: r for r in csv.DictReader(src) if r["key"] == filing["key"]}
    seen = set()
    for row in rows:
        metric = row["metric"]
        if metric in seen or REPORTS.get(metric) != row["report"]:
            raise ValueError(f"Unexpected or repeated statement cell: {metric}")
        seen.add(metric)
        fact = pdf[metric]
        if (row["accession"], row["period_end"], row["months"], row["display_unit"]) != (
            filing["accession"],
            filing["as_of"],
            "12",
            fact["unit"],
        ) or (fact["form"], fact["period"], fact["filed"]) != (
            "10-K",
            filing["as_of"],
            filing["filed"],
        ):
            raise ValueError(f"Wrong filing, period or reporting unit: {metric}")
        cell = row["displayed_value"].removeprefix("$").strip().replace(",", "")
        # Cash-flow statements display spending in parentheses. The PDF ledger
        # stores the positive magnitude of repurchase and capital expenditures.
        parentheses = cell.startswith("(") and cell.endswith(")")
        if parentheses != (metric in CASH_OUTFLOWS):
            raise ValueError(f"Unexpected presentation sign: {metric}")
        normalized = Decimal(cell[1:-1] if parentheses else cell)
        if normalized < 0 or normalized != Decimal(fact["value"]):
            raise ValueError(f"SEC and issuer PDF disagree for {metric}")
    if seen != set(REPORTS):
        raise ValueError(f"Missing statement cells: {sorted(set(REPORTS) - seen)}")
    return len(seen)


if __name__ == "__main__":
    with OBSERVATIONS.open() as source:
        count = check(csv.DictReader(source))
    print(f"Verified {count} FY2026 SEC-rendered XBRL cells against the as-filed 10-K PDF.")
