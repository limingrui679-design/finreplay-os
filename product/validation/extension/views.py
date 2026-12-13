"""Generate the public comparison module directly from the verified results."""

import argparse
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def build(data):
    core = {k: v for k, v in data.items() if k not in ("details", "rows")}
    d = data["details"]
    views = []

    def add(title, caption, rows=None, metric=None, unit=None, digits=None):
        active = rows if rows is not None else data["rows"]
        if len({r[0] for r in active}) != len(active) or len(active) < 2:
            raise ValueError(title)
        for r in active:
            if len(r) == 4 and not r[3][0] <= r[1] <= r[3][1]:
                raise ValueError(r)
        views.append(
            {
                "name": title,
                "note": caption,
                "rows": active,
                "metric": metric or data["metric"],
                "unit": data["unit"] if unit is None else unit,
                "digits": data["digits"] if digits is None else digits,
            }
        )

    tag, teaser, button = (
        "30 filings",
        "Six of 14 filings were pending on November 5. What changed by November 10?",
        "Replay cutoffs",
    )
    add("Current pace", "Use reports available by 4 pm Eastern. Lower absolute error is better.")
    for key, mode in [("at_acceptance", "As filed"), ("after_24_hours", "24h lag")]:
        for day, r in d[key].items():
            lag = r["delayed"]
            rows = [
                [name, x, f"Median absolute error {m:.2f} bp."]
                for name, x, m in zip(d["methods"], r["mean_bp"], r["median_bp"], strict=False)
            ]
            why = "Before Q3 arrives, each rule carries the prior December balance. " + (
                "Years awaiting Q3 at this cutoff include " + ", ".join(map(str, lag)) + "."
                if lag
                else "All fourteen Q3 reports were available at this cutoff."
            )
            add(f"Nov {day} · {mode}", why, rows, "Mean absolute error (basis points)", " bp", 2)
    core.update(
        {
            "key": "fin",
            "tag": tag,
            "teaser": teaser,
            "action": button,
            "filter": "Measure",
            "code": "https://github.com/limingrui679-design/finreplay-os/tree/main/product/validation/extension",
            "views": views,
        }
    )
    return core


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--public", type=Path, default=(HERE / "../../../web/public").resolve())
    a = parser.parse_args()
    src = HERE / "results.json"
    module = build(json.loads(src.read_text(encoding="utf-8")))
    text = (
        "// Generated from product/validation/extension/results.json by views.py.\nexport default "
        + json.dumps(module, ensure_ascii=False, indent=2, allow_nan=False)
        + ";\n"
    )
    js = a.public / "extension.js"
    raw = a.public / "extension.json"
    if a.check:
        if js.read_text(encoding="utf-8") != text or raw.read_bytes() != src.read_bytes():
            raise SystemExit("The public views or the machine-readable results changed")
    else:
        js.write_text(text, encoding="utf-8")
        raw.write_bytes(src.read_bytes())
    print(len(module["views"]), "public views checked" if a.check else "public views generated")


if __name__ == "__main__":
    main()
