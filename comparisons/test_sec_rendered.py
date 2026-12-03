import csv
import unittest

from .sec_rendered import OBSERVATIONS, check


class SecRenderedTests(unittest.TestCase):
    def test_rejects_wrong_date_sign_unit_and_omission(self):
        with OBSERVATIONS.open() as source:
            rows = list(csv.DictReader(source))
        assert check(rows) == 8
        for field, value in [
            ("period_end", "2025-09-27"),
            ("display_unit", "USD"),
            ("displayed_value", "86,390"),
            ("report", "R3.htm"),
            ("missing", ""),
        ]:
            with self.subTest(field=field):
                invalid = [row.copy() for row in rows]
                if field == "missing":
                    invalid.pop()
                else:
                    invalid[-1][field] = value
                with self.assertRaises(ValueError):  # noqa: PT027 - stdlib-only reference test
                    check(invalid)
