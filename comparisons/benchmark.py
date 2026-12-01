"""Join as-filed PDF and public XBRL values in DuckDB using their fiscal and unit keys."""

from pathlib import Path

import duckdb


def measure():
    case = Path("examples/issuer_equity")
    connection = duckdb.connect()
    result = connection.execute(
        """
        SELECT x.key, x.metric, x.gaap_tag, x.accession,
               CAST(f.value AS DECIMAL(30,6)) AS pdf_value,
               CAST(x.xbrl_value AS DECIMAL(30,6)) / x.scale AS xbrl_in_pdf_units
          FROM read_csv_auto(?, all_varchar=true) f
          JOIN read_csv_auto(?) x ON x.key=f.key AND x.metric=f.metric
             AND CAST(x."end" AS DATE)=CAST(f.period AS DATE)
         ORDER BY x.key, x.metric
    """,
        [str(case / "facts.csv"), "comparisons/xbrl.csv"],
    ).fetchall()
    rows = []
    for key, metric, tag, accession, pdf, xbrl in result:
        if abs(float(pdf) - xbrl) > 1e-6:
            raise ValueError((key, metric, pdf, xbrl))
        rows.append([key, metric, tag, accession, format(float(pdf), ".6f"), format(xbrl, ".6f")])
    if len(rows) != len({(r[0], r[1]) for r in rows}) or not rows:
        raise ValueError("Missing or repeated evidence")
    return ["filing", "metric", "gaap_tag", "accession", "reported_pdf", "standardised_xbrl"], rows


if __name__ == "__main__":
    import csv
    import sys

    columns, records = measure()
    output = csv.writer(sys.stdout, lineterminator="\n")
    output.writerow(columns)
    output.writerows(records)
