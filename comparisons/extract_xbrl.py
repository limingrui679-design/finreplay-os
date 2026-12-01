"""Read only the matching accessions and durations from a fixed public Companyfacts snapshot."""

import argparse
import csv
import hashlib
import json
from pathlib import Path

import duckdb

HERE = Path(__file__).resolve().parent
CASE = HERE.parent / "examples/issuer_equity"
DIGEST = "a6ab4fef2aaddaa6c9324dadccf80f057e2fcae0d80bdaadf4ed1f2483faed81"
TAGS = {
    "basic_average": ("WeightedAverageNumberOfSharesOutstandingBasic", "shares", 1000),
    "diluted_average": ("WeightedAverageNumberOfDilutedSharesOutstanding", "shares", 1000),
    "net_income": ("NetIncomeLoss", "USD", 1_000_000),
    "eps": ("EarningsPerShareDiluted", "USD/shares", 1),
    "cash_repurchase": ("PaymentsForRepurchaseOfCommonStock", "USD", 1_000_000),
    "cash_repurchase_ytd": ("PaymentsForRepurchaseOfCommonStock", "USD", 1_000_000),
    "cfo": ("NetCashProvidedByUsedInOperatingActivities", "USD", 1_000_000),
    "capex": ("PaymentsToAcquirePropertyPlantAndEquipment", "USD", 1_000_000),
    "sbc": ("ShareBasedCompensation", "USD", 1_000_000),
}


def extract(path, output):
    with path.open("rb") as source:
        if hashlib.file_digest(source, "sha256").hexdigest() != DIGEST:
            raise ValueError("Unexpected Companyfacts source fingerprint")
    filings = json.loads((CASE / "filings.json").read_text())
    with (CASE / "facts.csv").open() as source:
        facts = list(csv.DictReader(source))
    db = duckdb.connect()
    sql = """SELECT item, start, "end", accn, unit_type, val_text
           FROM read_parquet(?) WHERE accn IN (SELECT UNNEST(?)) AND item IN (SELECT UNNEST(?))"""
    records = db.execute(
        sql, [str(path), [r["accession"] for r in filings], sorted({v[0] for v in TAGS.values()})]
    ).fetchall()
    result = []
    for filing in filings:
        fiscal = filing["as_of"]
        for fact in facts:
            if fact["key"] != filing["key"] or fact["metric"] not in TAGS:
                continue
            tag, unit, scale = TAGS[fact["metric"]]
            possible = [
                r
                for r in records
                if r[0] == tag
                and str(r[2]) == fiscal
                and r[3] == filing["accession"]
                and r[4] == unit
                and r[1]
            ]
            if not possible:
                continue
            # Among same filing + endpoint contexts, the earliest start is the YTD/annual duration.
            beginning = min(str(r[1]) for r in possible)
            values = {r[5] for r in possible if str(r[1]) == beginning}
            if len(values) != 1:
                raise ValueError((filing["key"], tag, values))
            result.append(
                [
                    filing["key"],
                    filing["accession"],
                    fact["metric"],
                    tag,
                    beginning,
                    fiscal,
                    unit,
                    scale,
                    values.pop(),
                ]
            )
    with output.open("w", newline="") as target:
        writer = csv.writer(target, lineterminator="\n")
        writer.writerow(
            [
                "key",
                "accession",
                "metric",
                "gaap_tag",
                "start",
                "end",
                "xbrl_unit",
                "scale",
                "xbrl_value",
            ]
        )
        writer.writerows(result)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("parquet", type=Path)
    parser.add_argument("--output", type=Path, default=HERE / "xbrl.csv")
    args = parser.parse_args()
    extract(args.parquet, args.output)
