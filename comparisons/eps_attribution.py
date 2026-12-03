"""Exactly decompose the change in as-filed diluted EPS between adjacent fiscal years."""

import csv
import sys
from decimal import Decimal
from itertools import pairwise
from pathlib import Path

D = Decimal


def decompose(old_income, new_income, old_shares, new_shares):
    if old_shares <= 0 or new_shares <= 0:
        raise ValueError("Weighted-average diluted share counts must be positive")
    # Income is USD millions; the issuer reports diluted shares in thousands.
    a, b = D(1000) / old_shares, D(1000) / new_shares
    numerator = (new_income - old_income) * (a + b) / 2
    denominator = (old_income + new_income) * (b - a) / 2
    return numerator, denominator


def measure():
    with Path("examples/issuer_equity/results/share-bridge.csv").open() as f:
        rows = sorted(csv.DictReader(f), key=lambda r: int(r["year"]))
    for old, new in pairwise(rows):
        if int(new["year"]) != int(old["year"]) + 1:
            raise ValueError("Missing annual filing")
        old_income, new_income = (D(r["net_income_m"]) for r in (old, new))
        old_shares, new_shares = (D(r["diluted_average_k"]) for r in (old, new))
        income, shares = decompose(old_income, new_income, old_shares, new_shares)
        exact = 1000 * (new_income / new_shares - old_income / old_shares)
        reported = D(new["reported_eps"]) - D(old["reported_eps"])
        if abs(exact - income - shares) > D("1e-20") or abs(exact - reported) > D(".01"):
            raise ValueError(f"EPS bridge did not reconcile in {new['year']}")
        yield (
            old["year"],
            new["year"],
            *(f"{v:.6f}" for v in (income, shares, exact, reported, reported - exact)),
        )


if __name__ == "__main__":
    w = csv.writer(sys.stdout, lineterminator="\n")
    w.writerow(
        (
            "from_fy",
            "to_fy",
            "income_component_usd_per_share",
            "diluted_share_component_usd_per_share",
            "unrounded_eps_change",
            "reported_eps_change",
            "report_rounding",
        )
    )
    w.writerows(measure())
