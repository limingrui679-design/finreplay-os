"""Reconstruct the public filing clock separately from the balance sheet clock."""

import argparse
import csv
import hashlib
import io
import itertools
import json
from datetime import date, datetime, timedelta
from fractions import Fraction
from pathlib import Path
from statistics import mean, median
from zoneinfo import ZoneInfo

HERE = Path(__file__).resolve().parent
ET = ZoneInfo("America/New_York")
EDGAR = "e109aef9b3e2955403ccefb2d04801b89c4625595935a5f5ac8c51920396251c"
BALANCES = "6420bc08fae1aef5f955e37f7f7e2b5c0822faee24af8ba847b4f85183a2c44f"
SCHEDULE = (1, 3, 5, 7, 10)
METHODS = ["Carry last", "Current pace", "Prior Q4 move"]


def read(path, digest):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != digest:
        raise ValueError(f"Changed input: {path.name}")
    return {
        (int(r["year"]), int(r["quarter"])): r for r in csv.DictReader(io.StringIO(raw.decode()))
    }


def clock(root):
    data = read(HERE / "edgar.csv", EDGAR)
    source = read(root / "product/validation/replication/berkshire.csv", BALANCES)
    assert set(data) == {(y, q) for y in range(2011, 2026) for q in (3, 4)}
    assert len({r["accession"] for r in data.values()}) == 30
    records = {}
    for k, r in data.items():
        assert r["form"] == ("10-Q" if k[1] == 3 else "10-K")
        assert r["url"].startswith("https://www.sec.gov/Archives/edgar/data/1067983/")
        assert r["accession"] in r["url"]
        period = date.fromisoformat(source[k]["balance_date"])
        accepted = datetime.fromisoformat(r["accepted_et"]).replace(tzinfo=ET)
        filed = date.fromisoformat(r["filing_date"])
        signed = date.fromisoformat(source[k]["document_date"])
        assert period < signed <= accepted.date() <= filed
        units = 1500 * int(source[k]["a"]) + int(source[k]["b"])
        assert abs(units - 1500 * int(source[k]["equivalent"])) <= 750
        records[k] = (units, accepted, filed, period)
    return records


def estimate(known, y):
    assert (y, 4) not in known
    previous = known[y - 1, 4][0]
    if (y, 3) not in known:
        return [previous] * 3
    q = known[y, 3][0]
    elapsed = (date(y, 9, 30) - date(y - 1, 12, 31)).days
    return [q, q + Fraction(92, elapsed) * (q - previous), q + previous - known[y - 1, 3][0]]


def trial(data, day, delay):
    scores = []
    for y in range(2012, 2026):
        cutoff = datetime(y, 11, day, 16, tzinfo=ET)
        known = {
            k: v
            for k, v in data.items()
            if v[1] + timedelta(hours=delay) < cutoff and v[2] <= cutoff.date()
        }
        guesses = estimate(known, y)
        available = (y, 3) in known
        # Independent clock test comparing elapsed seconds against the delay.
        stamp = data[y, 3][1]
        assert available == ((cutoff - stamp).total_seconds() > delay * 3600)
        assert not available or stamp < cutoff
        assert data[y, 4][1] > cutoff
        target = data[y, 4][0]
        # Ex post normalization keeps the scale fixed even when Q3 was unavailable.
        errors = [round(float(abs(g - target) * 10000 / data[y, 3][0]), 8) for g in guesses]
        scores.append({"year": y, "q3": available, "absolute_bp": errors})
    per_method = list(zip(*(r["absolute_bp"] for r in scores), strict=True))
    return {
        "delayed": [x["year"] for x in scores if not x["q3"]],
        "mean_bp": [round(mean(v), 6) for v in per_method],
        "median_bp": [round(median(v), 6) for v in per_method],
        "yearly": scores,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    data = clock(args.root)
    tests = {str(day): trial(data, day, 0) for day in SCHEDULE}
    delayed = {str(day): trial(data, day, 24) for day in SCHEDULE}
    for old, new in itertools.pairwise(SCHEDULE):
        assert set(tests[str(new)]["delayed"]) <= set(tests[str(old)]["delayed"])
    assert not tests["10"]["delayed"]
    history = json.loads((args.root / "product/validation/replication/results.json").read_bytes())
    for r, v in zip(tests["10"]["yearly"], history["details"]["origins"][1:], strict=True):
        assert r["year"] == v["fy"]
        assert r["absolute_bp"] == v["absolute_bp"][:3]
    details = {
        "methods": METHODS,
        "at_acceptance": tests,
        "after_24_hours": delayed,
        "displaced": {str(y): data[y, 3][1].isoformat() for y in tests["5"]["delayed"]},
    }
    write_result(details, args.check)


def write_result(d, check):
    tests = d["at_acceptance"]
    early, late = tests["5"], tests["10"]
    result = {
        "title": "How much does waiting for the Q3 filing change the replay?",
        "answer": (
            f"By November 5, {len(early['delayed'])} of 14 Berkshire filings were pending. "
            f"Mean pace error was {early['mean_bp'][1]:.2f} bp versus {early['mean_bp'][0]:.2f} "
            f"for carry, compared with {late['mean_bp'][1]:.2f} versus {late['mean_bp'][0]:.2f} "
            "by November 10."
        ),
        "metric": "Mean absolute error for the pace rule (bp of Q3 shares)",
        "unit": " bp",
        "digits": 2,
        "rows": [
            [
                f"November {k}",
                v["mean_bp"][1],
                f"{14 - len(v['delayed'])}/14 Q3 reports available. "
                f"Carry error {v['mean_bp'][0]:.2f} bp.",
            ]
            for k, v in tests.items()
        ],
        "method": (
            "We matched 30 SEC records to Berkshire share counts and tested five fixed "
            "4 pm Eastern cutoffs in 2012 to 2025. The replay uses EDGAR acceptance time "
            "and filing date. Each rule carries the prior December balance until Q3 enters "
            "the two-report series. A second run adds a 24-hour delay."
        ),
        "boundary": (
            "EDGAR timestamps describe one filing channel. An issuer may release figures "
            "earlier. The replay omits Q1 and Q2 and makes no investment recommendation."
        ),
        "source": "SEC EDGAR, Berkshire Hathaway 10-Q and 10-K filings",
        "sourceUrl": "https://www.sec.gov/edgar/browse/?CIK=1067983",
        "details": d,
    }
    path = HERE / "results.json"
    if check:
        if json.loads(path.read_bytes()) != result:
            raise ValueError("Recomputed results differ from results.json")
    else:
        path.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n")
    print(result["answer"])


if __name__ == "__main__":
    main()
