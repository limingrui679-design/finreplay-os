"""Translate checked study outputs into public comparison views."""

import json
import math
import sys
from pathlib import Path


def row(name, val, note, ci=None):
    return [name, val, *(ci or [None, None]), note]


def chart(
    label,
    axis,
    unit,
    note,
    question,
    read,
    rows,
    goal=0,
    step=0.1,
    precision=2,
    lower=False,
):
    assert rows
    assert len({r[0] for r in rows}) == len(rows)
    assert all(math.isfinite(r[1]) and (r[2] is None or r[3] >= r[2]) for r in rows)
    return {
        "id": label.lower().replace(" ", "-"),
        "label": label,
        "axis": axis,
        "unit": unit,
        "note": note,
        "question": question,
        "read": read,
        "rows": rows,
        "goal": goal,
        "step": step,
        "precision": precision,
        "direction": "le" if lower else "ge",
    }


def story(tag, title, lead, source, method, scope, views):
    return {
        "tag": tag,
        "title": title,
        "lead": lead,
        "source": source,
        "method": method,
        "scope": scope,
        "views": views,
    }


def build(x):
    a, q1, q2, q3, m = x["summary"]
    assert a["n"] == m["n"] == 5
    assert m["precision_counts"]["pace"] == 2

    def compare(r):
        return [
            row(
                n,
                r["mean_error_bp"][i],
                f"Mean absolute error {r['mae_m'][i]:.3f} million shares",
            )
            for i, n in enumerate(["Hold balance", "Current pace", "Prior Q4 pace"])
        ]

    return story(
        "Apple and Microsoft · Archived quarterly releases",
        "Would the same rule work for Microsoft?",
        (
            "At the third quarter, projecting the current pace beats "
            "holding the balance in all five Apple years. For Microsoft "
            "in the same fiscal years, only two wins survive uncertainty "
            "from rounded disclosures."
        ),
        ("Apple SEC filings and Microsoft quarterly releases · fiscal years through 2026"),
        (
            "Use the share count available at each release, forecast "
            "year-end, then open the later filing. Perturb the reported "
            "inputs and target within their rounding cells. Count a win "
            "only when the comparison survives that precision check."
        ),
        (
            "Fiscal calendars differ. A shared fiscal-year label compares"
            " comparable stages of reporting. Multiple forecasts can "
            "share an annual outcome. The two issuers do not establish a "
            "rule for the whole market."
        ),
        [
            chart(
                "Rounding",
                "Clear wins for current pace over holding",
                "years out of five",
                (
                    "Third-quarter forecasts for FY2022\u201326. An ambiguous "
                    "comparison counts as no clear win."
                ),
                "How often can you call a winner?",
                (
                    "Microsoft reports shares in millions. Rounding makes three "
                    "of the five recent comparisons inconclusive. Apple reports "
                    "more precise counts."
                ),
                [
                    row(
                        n,
                        r["precision_counts"]["pace"],
                        f"{r['precision_counts']['unclear']} unclear · "
                        f"{r['precision_counts']['hold']} favour holding",
                    )
                    for n, r in [("Apple", a), ("Microsoft", m)]
                ],
                4,
                1,
                0,
            ),
            chart(
                "Apple",
                "Apple annual forecast error",
                "basis points",
                ("FY2022\u201326. Average absolute error relative to the share count at Q3."),
                "Which rule travels across years?",
                (
                    "The current pace has the smallest average error in this "
                    "window. The leave-one-year comparison on the main page shows"
                    " how 2023 affects the ranking."
                ),
                compare(a),
                10,
                0.5,
                2,
                True,
            ),
            chart(
                "Microsoft",
                "Microsoft annual forecast error",
                "basis points",
                ("FY2022\u201326. Absolute error relative to Q3 shares, averaged over five years."),
                "What changes with a new issuer?",
                (
                    "The pace estimate has the smallest average error. A "
                    "precision check asks the stricter question of how often its "
                    "advantage can be resolved in individual years."
                ),
                compare(m),
                5,
                0.5,
                2,
                True,
            ),
            chart(
                "Release timing",
                "Microsoft current-pace error by forecast quarter",
                "million shares",
                ("Eleven fiscal years. Each year contributes one forecast to each horizon."),
                "Does the reporting date matter?",
                (
                    "The later release has more information about the same annual"
                    " target. Compare methods at a common horizon and avoid "
                    "treating the three forecasts as independent."
                ),
                [
                    row(
                        "Quarter " + str(t["q"]),
                        t["mae_m"][1],
                        f"{t['precision_counts']['pace']} clear wins over holding · "
                        f"{t['precision_counts']['unclear']} unclear",
                    )
                    for t in [q1, q2, q3]
                ],
                8,
                0.5,
                2,
                True,
            ),
        ],
    )


HERE = Path(__file__).resolve().parent
MODEL = {
    "name": "FinReplay OS",
    "key": "fin",
    "ink": "#38562a",
    "pale": "#eef5e5",
    "bg": "#142820",
    "accent": "#d4f64c",
    "headline": "How many wins survive rounding?",
    "context": "FY2022\u201326  /  Q3 forecasts",
    "cap": "Current pace versus holding the balance",
    "nav": "Issuer check",
    "repo": "https://github.com/limingrui679-design/finreplay-os/tree/main/product/validation",
}


def payload():
    base = json.loads((HERE / "results.json").read_text())
    return dict(**MODEL, **build(base))


if __name__ == "__main__":
    data = payload()
    out = HERE / "evidence.json"
    if "--check" in sys.argv:
        if data != json.loads(out.read_text()):
            raise SystemExit("Public view differs from the study")
    else:
        out.write_text(json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False) + "\n")
    print(data["key"], len(data["views"]), "comparisons")
