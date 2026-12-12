"""Compare two Q3 share forecasts at the same balance and horizon."""

import csv
import sys
from pathlib import Path

SOURCE = Path(__file__).resolve().parents[1] / "examples/issuer_equity/results/forecasts.csv"


def measure():
    with SOURCE.open() as src:
        rows = list(csv.DictReader(src))
    q3 = {int(r["target"]): r for r in rows if r["horizon"] == "Q3 to year end"}
    annual = {int(r["target"]): r for r in rows if r["horizon"] == "One fiscal year"}
    for year in sorted(q3.keys() & annual.keys()):
        row, prev, annual_filing = q3[year], q3[year - 1], annual[year]
        assert prev["filed"] < annual_filing["filed"] < row["filed"]
        # Reconcile the previous Q4 close to the balance in the annual filing.
        assert float(prev["actual_k"]) == float(annual_filing["hold"])
        anchor, actual = float(row["hold"]), float(row["actual_k"])
        ratio = int(row["days_remaining"]) / int(prev["days_remaining"])
        seasonal = anchor + (float(prev["actual_k"]) - float(prev["hold"])) * ratio
        pace = float(row["bridge"])
        yield {
            "scenario": f"FY{year}",
            "issued": row["filed"],
            "prior_year_close_filed": annual_filing["filed"],
            "days_left": row["days_remaining"],
            "prior_q4_days": prev["days_remaining"],
            "hold_error_m": f"{abs(anchor - actual) / 1000:.4f}",
            "seasonal_error_m": f"{abs(seasonal - actual) / 1000:.4f}",
            "ytd_error_m": f"{abs(pace - actual) / 1000:.4f}",
            "prior_q4_forecast_m": f"{seasonal / 1000:.4f}",
            "realized_m": f"{actual / 1000:.4f}",
        }


if __name__ == "__main__":
    rows = list(measure())
    out = csv.DictWriter(sys.stdout, rows[0], lineterminator="\n")
    out.writeheader()
    out.writerows(rows)
