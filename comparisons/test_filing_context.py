import csv
import tempfile
import unittest
from pathlib import Path

from .benchmark import measure


class FilingContextTests(unittest.TestCase):
    def test_wrong_context_and_missing_fact_rejected_with_unchanged_dollar_amount(self):
        with Path(__file__).with_name("xbrl.csv").open() as f:
            source = list(csv.DictReader(f))
        for key, value in [
            ("start", "2021-03-28"),
            ("accession", "later-restatement"),
            ("gaap_tag", "Other"),
            ("scale", "1"),
            ("xbrl_unit", "shares"),
            ("missing", ""),
        ]:
            with self.subTest(key=key), tempfile.TemporaryDirectory() as directory:
                rows = [dict(r) for r in source]
                if key == "missing":
                    rows.pop(0)
                else:
                    rows[0][key] = value
                path = Path(directory) / "input.csv"
                with path.open("w", newline="") as f:
                    writer = csv.DictWriter(f, fieldnames=source[0])
                    writer.writeheader()
                    writer.writerows(rows)
                with self.assertRaises(ValueError):  # noqa: PT027 - stdlib-only reference test
                    measure(path)
