import csv
import math
import unittest
from collections import defaultdict

from .forecast_updates import ROOT, measure


class ForecastUpdateTests(unittest.TestCase):
    def test_pair_errors_against_original_filed_targets(self):
        pairs = defaultdict(dict)
        with (ROOT / "examples/issuer_equity/results/forecasts.csv").open() as fp:
            for row in csv.DictReader(fp):
                pairs[row["target"]][row["horizon"]] = row
        results = list(measure())
        assert [r["target_fy"] for r in results] == [str(y) for y in range(2022, 2027)]
        for row in results:
            pair = pairs[row["target_fy"]]
            annual, q3 = pair["One fiscal year"], pair["Q3 to year end"]
            actual = float(annual["actual_k"])
            for vintage, field, measured in [
                (annual, "bridge", "annual_error_million"),
                (q3, "hold", "q3_hold_error_million"),
                (q3, "bridge", "q3_bridge_error_million"),
            ]:
                assert math.isclose(
                    abs(actual - float(vintage[field])) / 1000, float(row[measured]), abs_tol=1e-5
                )
            assert math.isclose(
                float(row["anchor_gain_million"]) + float(row["pace_gain_million"]),
                float(row["total_gain_million"]),
                abs_tol=1e-5,
            )
