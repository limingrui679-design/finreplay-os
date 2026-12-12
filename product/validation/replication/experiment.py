"""Sequential year-end share replay, with exact two-class reconciliation."""

import argparse
import csv
import hashlib
import importlib.util
import io
import json
import math
from datetime import date
from fractions import Fraction
from itertools import combinations
from pathlib import Path
from statistics import mean, median

HERE = Path(__file__).resolve().parent
DIGEST = "6420bc08fae1aef5f955e37f7f7e2b5c0822faee24af8ba847b4f85183a2c44f"
LANDING = "https://www.berkshirehathaway.com/reports.html"
LABELS = ["Hold Q3", "Current pace", "Prior Q4 change", "Fitted pace", "Freeze B shares"]


def sources():
    raw = (HERE / "berkshire.csv").read_bytes()
    assert hashlib.sha256(raw).hexdigest() == DIGEST
    rows = list(csv.DictReader(io.StringIO(raw.decode())))
    assert len(rows) == 32
    assert len({r["sha256"] for r in rows}) == 32
    series = {}
    for r in rows:
        year, q = int(r["year"]), int(r["quarter"])
        assert q in {3, 4}
        day = date.fromisoformat(r["balance_date"])
        stamp = date.fromisoformat(r["document_date"])
        assert day == (date(year, 9, 30) if q == 3 else date(year, 12, 31))
        assert day < stamp < date(year + 1, 7, 1)
        if q == 3:
            assert stamp < date(year, 12, 1)
        # Retain integer Class B equivalents so economic conversions cancel exactly.
        units = 1500 * int(r["a"]) + int(r["b"])
        assert abs(units - 1500 * int(r["equivalent"])) <= 750
        if year > 2010:
            prior = series[year - 1, 4][1]
            assert abs(prior - 1500 * int(r["prior_dec"])) <= 750
        series[year, q] = (day, units, stamp, 1500 * int(r["a"]))
    assert set(series) == {(y, q) for y in range(2010, 2026) for q in (3, 4)}
    return series


def shrink(history):
    """Fit the fraction of current pace that minimizes past absolute error in bp."""
    points = sorted((realized / pace, abs(pace)) for pace, realized in history if pace)
    if not points:
        return Fraction(1)
    total = sum(w for _, w in points)
    mass = Fraction(0)
    fit = Fraction(1)
    for ratio, w in points:
        mass += w
        if 2 * mass > total:
            fit = min(Fraction(1), max(Fraction(0), ratio))
            break

    # Independent exact check using every breakpoint of the piecewise linear objective.
    def loss(x):
        return sum(abs(x * p - r) for p, r in history)

    options = [Fraction(0), Fraction(1), *(x for x, _ in points if 0 <= x <= 1)]
    assert fit == min(options, key=lambda x: (loss(x), -x))
    return fit


def forecast(seen, y, past, reference):
    assert (y, 4) not in seen
    assert len(past) == y - 2011
    q3, cur, _, a = seen[y, 3]
    start, opening, _, prior_a = seen[y - 1, 4]
    _, third, _, _ = seen[y - 1, 3]
    remaining = (date(y, 12, 31) - q3).days
    scale = Fraction(remaining, (q3 - start).days)
    move = (cur - opening) * scale
    fitted = shrink(past)
    predictions = [
        cur,
        cur + move,
        cur + opening - third,
        cur + fitted * move,
        cur + (a - prior_a) * scale,
    ]
    legacy, _ = reference({k: v[:3] for k, v in seen.items()}, y, 3, remaining)
    for old, new in zip(legacy, predictions[:3], strict=True):
        assert math.isclose(old, float(new), rel_tol=1e-14)
    return predictions, fitted


def evaluate(root):
    spec = importlib.util.spec_from_file_location("previous", root / "product/validation/study.py")
    assert spec is not None
    assert spec.loader is not None
    base = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(base)
    series = sources()
    records = []
    past = []
    for y in range(2011, 2026):
        origin = date(y, 12, 1)
        seen = {k: v for k, v in series.items() if v[2] < origin}
        assert all(k[0] < y or k == (y, 3) for k in seen)
        projections, fitted = forecast(seen, y, past, base.forecast)
        # Only now allow the December outcome into scoring and next year's fit.
        day, target, stamp, _ = series[y, 4]
        assert origin < day < stamp
        scale = Fraction(10000, projections[0])
        errors = [abs(p - target) * scale for p in projections]
        past.append(((projections[1] - projections[0]) * scale, (target - projections[0]) * scale))
        records.append(
            {
                "fy": y,
                "as_of": origin.isoformat(),
                "lambda": round(float(fitted), 8),
                "target_a": round(target / 1500, 6),
                "forecasts_a": [round(float(x) / 1500, 6) for x in projections],
                "absolute_bp": [round(float(e), 8) for e in errors],
            }
        )
    vectors = list(zip(*(r["absolute_bp"] for r in records), strict=True))
    differences = [a - b for a, b in zip(vectors[0], vectors[1], strict=True)]
    sensitivity = {}
    for k in (1, 2, 3, 4, 5):
        scenarios = [
            (
                (sum(differences) - sum(differences[j] for j in exclude)) / (len(records) - k),
                [records[x]["fy"] for x in exclude],
            )
            for exclude in combinations(range(len(records)), k)
        ]
        sensitivity[str(k)] = {
            "tests": len(scenarios),
            "pace_wins": sum(x[0] > 0 for x in scenarios),
            "minimum_gap_bp": round(min(scenarios)[0], 6),
            "years_removed_at_minimum": min(scenarios)[1],
            "maximum_gap_bp": round(max(scenarios)[0], 6),
        }
    return {
        "order": LABELS,
        "n": len(records),
        "origins": records,
        "mean_bp": [round(mean(v), 6) for v in vectors],
        "median_bp": [round(median(v), 6) for v in vectors],
        "wins_against_hold": [
            sum(a < b for a, b in zip(v, vectors[0], strict=True)) for v in vectors
        ],
        "ties_against_hold": [
            sum(a == b for a, b in zip(v, vectors[0], strict=True)) for v in vectors
        ],
        "omit_years": sensitivity,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    detail = evaluate(args.root)
    write_result(detail, args.check)


def write_result(d, check):
    avg = d["mean_bp"]
    med = d["median_bp"]
    result = {
        "title": "Does the best share forecast also win in a typical year?",
        "answer": (
            f"Across 15 Berkshire Hathaway year-ends, continuing the current pace cut mean "
            f"absolute error from {avg[0]:.2f} to {avg[1]:.2f} basis points versus holding "
            f"Q3 shares fixed. Median error went the other way, from {med[0]:.2f} to "
            f"{med[1]:.2f}."
        ),
        "metric": "Mean absolute error relative to Q3 shares (bp)",
        "unit": " bp",
        "digits": 2,
        "rows": [
            [
                name,
                avg[j],
                f"Median {med[j]:.2f} bp. "
                + (
                    f"Beat hold in {d['wins_against_hold'][j]} of 15 years."
                    if j
                    else "Q3 balance carried forward."
                ),
            ]
            for j, name in enumerate(LABELS)
        ],
        "method": (
            "We reconstructed both share classes from 32 issuer reports. Each year from "
            "2011 to 2025, we used only reports dated before December 1 to predict year-end "
            "shares. Current pace extends the net change since last December. Fitted pace "
            "uses only prior forecast errors to scale that change. Lower is better."
        ),
        "boundary": (
            "These retrospective forecasts cover one issuer. Report dates establish document "
            "order. Public release times may differ. This study does not predict returns."
        ),
        "source": "Berkshire Hathaway annual and third-quarter reports, 2010 to 2025",
        "sourceUrl": LANDING,
        "details": d,
    }
    out = HERE / "results.json"
    if check:
        if result != json.loads(out.read_bytes()):
            raise ValueError("Recomputed results differ from results.json")
    else:
        out.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n")
    print(result["answer"])


if __name__ == "__main__":
    main()
