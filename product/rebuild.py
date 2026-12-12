"""Regenerate the browser inputs in memory. Pass --write to refresh the tracked data."""

import csv
import hashlib
import json
import math
from argparse import ArgumentParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
APP = ROOT / "web"
parser = ArgumentParser(description=__doc__)
parser.add_argument(
    "--write", action="store_true", help="write checked assets instead of comparing them"
)

args = parser.parse_args()
if not __debug__:
    raise SystemExit("Use normal Python mode to run the numerical checks.")
snapshots = {}


def check(path, body):
    if args.write:
        path.parent.mkdir(exist_ok=True, parents=True)
        path.write_bytes(body)
    assert path.read_bytes() == body, f"{path.name} differs from its research inputs"
    snapshots[path.name] = hashlib.sha256(body).hexdigest()


def take(path, name=None):
    path = ROOT / path
    data = path.read_bytes()
    check(APP / "public" / "studies" / (name or path.name), data)
    if path.suffix == ".csv":
        return list(csv.DictReader(data.decode().splitlines()))
    return json.loads(data)


def write(name, data):
    target = APP / "app" / (name + ".json")
    if args.write:
        target.write_text(json.dumps(data, separators=(",", ":")) + "\n")
    assert json.loads(target.read_text()) == data, name + " differs from the computed result"


a = take("showcase/decision-audit.csv", "seasonality.csv")
f = take("examples/issuer_equity/results/forecasts.csv")
q = take("comparisons/forecast-updates.csv")
docs = {v["key"]: v for v in take("examples/issuer_equity/filings.json")}
studies = []
for data, update in zip(a, q, strict=True):
    y = update["target_fy"]
    assert data["scenario"] == "FY" + y
    by_year = {r["origin"]: r for r in f if r["target"] == y}
    yr = str(int(y) - 1)
    q3, annual = by_year[y + "q3"], by_year[yr]
    anchor = float(q3["hold"]) / 1000
    expected = float(q3["actual_k"]) / 1000
    prior = next(r for r in f if r["origin"] == yr + "q3")
    seasonal = anchor + (float(prior["actual_k"]) - float(prior["hold"])) / 1000 * int(
        q3["days_remaining"]
    ) / int(prior["days_remaining"])
    est = [float(annual["bridge"]) / 1000, anchor, float(q3["bridge"]) / 1000, seasonal]
    errors = [abs(e - expected) for e in est]
    for x, k in zip(
        errors[:3],
        ["annual_error_million", "q3_hold_error_million", "q3_bridge_error_million"],
        strict=True,
    ):
        assert abs(x - float(update[k])) < 0.000001
    assert abs(errors[-1] - float(data["seasonal_error_m"])) < 0.0001
    assert abs(expected - float(data["realized_m"])) < 1e-6

    def link(key):
        return {"url": docs[key]["primary"], "filed": docs[key]["filed"], "end": docs[key]["as_of"]}

    studies.append(
        {
            "year": y,
            "annual": link(yr),
            "q": link(y + "q3"),
            "closed": link(y),
            "days": int(data["days_left"]),
            "estimate": est,
            "actual": expected,
            "errors": errors,
        }
    )
    # Check cutoff order and independently recompute year-to-date shares from reported balances.
    assert docs[yr]["filed"] < docs[y + "q3"]["filed"] < docs[y]["filed"]
    assert all(
        docs[k]["primary"].startswith("https://www.sec.gov/Archives/") for k in (yr, y + "q3", y)
    )
    rate = (anchor - float(annual["hold"]) / 1000) / int(q3["days_observed"])
    assert math.isclose(est[2], anchor + rate * int(q3["days_remaining"]), abs_tol=1e-7)
    assert math.isclose(est[3], float(data["prior_q4_forecast_m"]), abs_tol=0.000051)
    assert int(data["days_left"]) == int(q3["days_remaining"])
assert len(studies) == 5
assert len({r["year"] for r in studies}) == 5
assert [r["year"] for r in studies if r["errors"][3] < r["errors"][2]] == ["2022", "2026"]
write("share-study", studies)
print("Replayed 5 fiscal years, 20 forecast errors and 15 dated filing links.")
