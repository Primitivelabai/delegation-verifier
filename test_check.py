"""Tests of the comparison and the small example. All inputs are synthetic."""

import csv
import io
import subprocess
import sys
import unittest

import check


class Review(unittest.TestCase):
    def setUp(self):
        with (check.HERE / "expected.csv").open(encoding="utf-8-sig", newline="") as f:
            self.rows = list(csv.reader(f))

    def compare(self):
        stream = io.StringIO()
        csv.writer(stream).writerows(self.rows)
        stream.seek(0)
        return check.compare(stream)

    def alter(self, grant, result, used):
        for row in self.rows:
            if row[0] == "withdraw_P" and row[2] == grant:
                row[3:] = [result, used]
                return
        self.fail("missing test case")

    def test_matches_reordered_records(self):
        self.rows[1:] = reversed(self.rows[1:])
        self.assertEqual(self.compare(), 20)

    def test_account_wide_stop_is_different(self):
        self.alter("I", "refuse", "-")
        self.alter("D", "refuse", "-")
        with self.assertRaises(ValueError):
            self.compare()

    def test_disabled_helper_is_different(self):
        self.alter("D", "refuse", "-")
        with self.assertRaises(ValueError):
            self.compare()

    def test_inherited_permission_must_end(self):
        self.alter("H", "allow", "H")
        with self.assertRaises(ValueError):
            self.compare()

    def test_wrong_grant_even_with_same_decision(self):
        self.alter("D", "allow", "H")
        with self.assertRaises(ValueError):
            self.compare()

    def test_missing(self):
        self.rows.pop()
        with self.assertRaises(ValueError):
            self.compare()

    def test_duplicate(self):
        self.rows.append(self.rows[1])
        with self.assertRaises(ValueError):
            self.compare()

    def test_unknown(self):
        self.alter("H", "unknown", "-")
        with self.assertRaises(ValueError):
            self.compare()

    def test_wrong_holder(self):
        self.rows[1][1] = "helper"
        with self.assertRaises(ValueError):
            self.compare()

    def test_example_matches_reference(self):
        output = subprocess.check_output(
            [sys.executable, str(check.HERE / "example.py")], text=True
        )
        answers = [
            check.permitted(check.PARENT, {"P"}, g) for g in ("P", "H", "D", "I")
        ]
        self.assertEqual(output.strip(), str(answers))
        self.assertEqual(answers, [False, False, True, True])


if __name__ == "__main__":
    unittest.main()
