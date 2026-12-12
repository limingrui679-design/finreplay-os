"""Match two vintages of a closing-share forecast for the same fiscal-year outcome."""

import csv
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def measure():
    path = ROOT / "examples/issuer_equity/results/forecasts.csv"
    with path.open() as f:
        source = list(csv.DictReader(f))
    vintages = {}
    for r in source:
        key = (r["target"], r["horizon"])
        if key in vintages:
            raise ValueError("duplicate forecast")
        vintages[key] = r
    for target in sorted({k for k, h in vintages if h == "One fiscal year"}):
        a, q = (vintages[target, h] for h in ("One fiscal year", "Q3 to year end"))
        if not a["filed"] < q["filed"] or a["actual_k"] != q["actual_k"]:
            raise ValueError("unmatched filing timeline or fiscal outcome")
        old, new, anchor, actual = (
            float(a["bridge"]),
            float(q["bridge"]),
            float(q["hold"]),
            float(q["actual_k"]),
        )
        first = abs(old - actual)
        middle = abs(anchor - actual)
        last = abs(new - actual)
        update = new - old
        base_move = anchor - float(a["hold"])
        pace_move = (new - anchor) - (old - float(a["hold"]))
        if not math.isclose(update, base_move + pace_move, abs_tol=1e-7):
            raise ValueError("forecast update bridge failed")
        values = {
            "annual_error": first,
            "q3_hold_error": middle,
            "q3_bridge_error": last,
            "anchor_gain": first - middle,
            "pace_gain": middle - last,
            "total_gain": first - last,
            "signed_update": update,
            "reported_share_move": base_move,
            "pace_revision": pace_move,
        }
        yield {
            "target_fy": target,
            "annual_filed": a["filed"],
            "q3_filed": q["filed"],
            **{k + "_million": f"{v / 1000:.6f}" for k, v in values.items()},
        }


if __name__ == "__main__":
    rows = list(measure())
    w = csv.DictWriter(sys.stdout, rows[0], lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
