"""Independently reconcile all source facts and replay every output through FinReplay."""

from __future__ import annotations

import csv
import json
import tempfile
from decimal import Decimal
from pathlib import Path

from study import HERE, run


def rows(path):
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


def verify():
    raw = rows(HERE / "facts.csv")
    filings = {f["key"]: f for f in json.loads((HERE / "filings.json").read_text())}
    assert len(filings) == 12
    assert len({(r["key"], r["metric"]) for r in raw}) == len(raw)
    f = {(r["key"], r["metric"]): r["value"] for r in raw}
    assert all(r["filed"] == filings[r["key"]]["filed"] and int(r["pdf_page"]) > 0 for r in raw)
    for y in range(2021, 2027):
        k = str(y)
        q = k + "q3"

        def d(key, fiscal_key=k):
            return Decimal(f[fiscal_key, key])

        assert d("closing") == d("opening") + d("issued_net") - d("repurchased")
        assert abs(d("eps") - 1000 * d("net_income") / d("diluted_average")) < Decimal(".0051")
        assert d("diluted_average") >= d("basic_average")
        assert f[k, "opening"] == f[q, "opening"]
        if y > 2021:
            assert d("opening") == Decimal(f[str(y - 1), "closing"])
        for key in (k, q):
            assert filings[key]["as_of"] < f[key, "cover_date"] <= filings[key]["filed"]
    table = rows(HERE / "results/value-grid.csv")
    for r in table:
        delta = Decimal(r["per_share_change"])
        discount = Decimal(r["break_even_buy_price"]) - Decimal(r["program_price_proxy"])
        assert (delta > 0) == (discount > 0)
    forecast = rows(HERE / "results/forecasts.csv")
    assert len(forecast) == 11
    for r in forecast:
        origin = filings[r["origin"]]
        target = filings[r["target"]]
        assert origin["filed"] < target["filed"]
        assert Decimal(r["actual_k"]) == Decimal(f[r["target"], "closing"])
        assert Decimal(r["hold"]) == Decimal(f[r["origin"], "closing"])
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp)
        run(out)
        for file in out.glob("*.csv"):
            assert file.read_bytes() == (HERE / "results" / file.name).read_bytes(), file.name
    print(
        f"Verified {len(raw)} located facts from 12 filings, six share bridges, "
        "eleven forecasts and all valuation scenarios."
    )


if __name__ == "__main__":
    verify()
