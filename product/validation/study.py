"""Replay closing shares from dated Microsoft releases and Apple filings."""

import argparse
import csv
import hashlib
import html
import json
import re
from datetime import date, timedelta
from pathlib import Path
from statistics import mean
from urllib.request import urlopen

HERE = Path(__file__).resolve().parent
MSFT = HERE / "microsoft.csv"
DAY = timedelta(days=1)
METHODS = ("hold", "pace", "seasonal")
APPLE = "d746adc7d65becb43467856620446de9eb167ce513f44c4e8fba2a84f4845cbb"


def extract(year, quarter, url, content):
    page = " ".join(html.unescape(re.sub("<[^>]+>", " ", content.decode())).split())
    stamp = re.search(r"REDMOND.{0,30}?(\w+ \d{1,2}, \d{4})", page, re.I)
    count = re.findall(
        r"Common stock and paid.{0,80}?outstanding ([\d, ]+) and (\d,\s*\d{3})", page, re.I
    )
    assert len(count) == 1
    assert stamp
    month, day, yyyy = stamp[1].replace(",", "").split()
    months = "January February March April May June July August September October November December"
    month_no = months.split().index(month) + 1
    published = date(int(yyyy), month_no, int(day))
    current, prior = (int(re.sub(r"\D", "", x)) for x in count[0])
    period = (date(year - 1, 9, 30), date(year - 1, 12, 31), date(year, 3, 31), date(year, 6, 30))[
        quarter - 1
    ]
    assert 0 < (published - period).days < 50
    return {
        "year": str(year),
        "quarter": str(quarter),
        "period": str(period),
        "published": str(published),
        "shares_m": str(current),
        "prior_june_m": str(prior),
        "url": url,
        "capture_sha256": hashlib.sha256(content).hexdigest(),
    }


def forecast(visible, year, quarter, horizon):
    # The input map is a time-filtered projection. The closing target does not exist here.
    assert (year, 4) not in visible
    q, balance, _ = visible[year, quarter]
    start, opening, _ = visible[year - 1, 4]
    prev, prior_balance, _ = visible[year - 1, quarter]
    assert prev < start < q
    ratio = horizon / (q - start).days
    return [
        balance,
        balance + (balance - opening) * ratio,
        balance + (opening - prior_balance) * horizon / (start - prev).days,
    ], ratio


def replay(ticker, series, quarters, unit):
    rows = []
    summary = []
    for quarter in quarters:
        values = []
        years = sorted(y for y, q in series if q == quarter and (y - 1, quarter) in series)
        for year in years:
            period, balance, release = series[year, quarter]
            cutoff = release + DAY
            known = {k: v for k, v in series.items() if v[2] + DAY <= cutoff}
            assert (year, quarter) in known
            assert all(v[2] < cutoff for v in known.values())
            horizon = 91 if ticker == "AAPL" else (date(year, 6, 30) - period).days
            guesses, ratio = forecast(known, year, quarter, horizon)
            close, target, outcome_release = series[year, 4]
            assert period < cutoff < close < outcome_release
            assert (close - period).days == horizon
            errors = [abs(g - target) for g in guesses]
            # Compare squared errors via (pace - hold) * (pace + hold - 2 * actual).
            # Both factors must keep their sign under simultaneous half-unit rounding.
            robust = (
                abs(guesses[1] - balance) > ratio * unit + 1e-9
                and abs(guesses[1] + balance - 2 * target) > (2 + ratio) * unit + 1e-9
            )
            decision = ("pace" if errors[1] < errors[0] else "hold") if robust else "unclear"
            values.append((errors, balance, decision))
            rows.append(
                {
                    "issuer": ticker,
                    "fy": year,
                    "q": quarter,
                    "cutoff": str(cutoff),
                    "target_release": str(outcome_release),
                    "target_m": target,
                    "forecast_m": [round(x, 5) for x in guesses],
                    "error_m": [round(x, 5) for x in errors],
                    "precision_winner": decision,
                }
            )
        for subset in ("all", "FY2022-26") if ticker == "MSFT" and quarter == 3 else ("all",):
            sample = [x for j, x in enumerate(values) if subset == "all" or years[j] >= 2022]
            summary.append(
                {
                    "issuer": ticker,
                    "q": quarter,
                    "sample": subset,
                    "n": len(sample),
                    "mae_m": [round(mean(v[0][j] for v in sample), 5) for j in range(3)],
                    "mean_error_bp": [
                        round(mean(v[0][j] * 10000 / v[1] for v in sample), 5) for j in range(3)
                    ],
                    "pace_beats_hold": sum(e[1] < e[0] for e, _, _ in sample),
                    "ties": sum(e[1] == e[0] for e, _, _ in sample),
                    "precision_counts": {
                        k: sum(v[2] == k for v in sample) for k in ("hold", "pace", "unclear")
                    },
                }
            )
    return rows, summary


def run(root, refetch=False):
    source = root / "examples/issuer_equity/facts.csv"
    assert hashlib.sha256(source.read_bytes()).hexdigest() == APPLE
    apple, microsoft = {}, {}
    with source.open() as stream:
        for row in csv.DictReader(stream):
            if row["metric"] == "closing":
                assert row["unit"] == "thousand_shares"
                apple[int(row["key"][:4]), 3 if row["form"] == "10-Q" else 4] = (
                    date.fromisoformat(row["period"]),
                    int(row["value"]) / 1000,
                    date.fromisoformat(row["filed"]),
                )
    with MSFT.open() as stream:
        for row in csv.DictReader(stream):
            y, q = int(row["year"]), int(row["quarter"])
            if refetch:
                with urlopen(row["url"], timeout=30) as remote:
                    fresh = extract(y, q, row["url"], remote.read())
                assert all(fresh[k] == row[k] for k in row if k != "capture_sha256")
            assert (y, q) not in microsoft
            if y > 2015:
                assert int(row["prior_june_m"]) == microsoft[y - 1, 4][1]
            microsoft[y, q] = (
                date.fromisoformat(row["period"]),
                int(row["shares_m"]),
                date.fromisoformat(row["published"]),
            )
    assert len(microsoft) == 48
    assert len(apple) == 12
    ms, sm = replay("MSFT", microsoft, (1, 2, 3), 1)
    aa, sa = replay("AAPL", apple, (3,), 0.001)
    assert len(aa) == 5
    assert len(ms) == 33
    return {
        "methods": list(METHODS),
        "apple_sha256": APPLE,
        "microsoft_sha256": hashlib.sha256(MSFT.read_bytes()).hexdigest(),
        "summary": sa + sm,
        "rows": aa + ms,
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root", type=Path, default=Path.cwd())
    p.add_argument("--check", action="store_true")
    p.add_argument("--refetch", action="store_true")
    args = p.parse_args()
    results = run(args.root, args.refetch)
    file = HERE / "results.json"
    if args.check:
        if results != json.loads(file.read_text()):
            raise SystemExit("Results changed")
        print("All 38 forecasts and date gates passed.")
    else:
        file.write_text(json.dumps(results, indent=2, allow_nan=False) + "\n")
