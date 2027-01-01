"""`dw.py same`: a rewritten query must give the old rows; and ids that a float cannot tell apart."""
import csv
import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from importlib import util
from pathlib import Path

spec = util.spec_from_file_location("dw", Path(__file__).resolve().parent.parent / "skills" / "datawright" / "scripts" / "dw.py")
dw = util.module_from_spec(spec)
spec.loader.exec_module(dw)

OLD = [{"g": f"g{i}", "n": str(i + 3), "mean": repr((i + 1) / 3), "ok": str(i % 2 == 0), "day": f"2026-01-{i + 1:02d}"} for i in range(31)]


def but(rows, i, **cells):
    return [{**r, **(cells if j == i else {})} for j, r in enumerate(rows)]


class Same(unittest.TestCase):
    def run_it(self, old, new, *args):
        with tempfile.TemporaryDirectory() as t:
            paths = []
            for name, rows in (("old", old), ("new", new)):
                paths.append(str(Path(t) / f"{name}.csv"))
                with open(paths[-1], "w", newline="", encoding="utf-8") as f:
                    w = csv.DictWriter(f, list(rows[0]) if rows else ["g", "n"]); w.writeheader(); w.writerows(rows)
            out, err = io.StringIO(), io.StringIO()
            with redirect_stdout(out), redirect_stderr(err):
                code = dw.main(["same", *paths, "--key", "g", *args])
            return code, out.getvalue(), err.getvalue()

    def test_other_spelling_order_and_last_digits_are_no_difference(self):
        new = [{**r, "n": r["n"] + ".0", "mean": repr(float(r["mean"]) * (1 + 1e-13)), "ok": r["ok"].lower(), "day": r["day"] + " 00:00:00"} for r in reversed(OLD)]
        code, out, _ = self.run_it(OLD, new)
        self.assertEqual(code, 0, out); self.assertIn("same result: 31 rows and 4 columns agree by g", out); self.assertNotIn("few:", out)

    def test_every_kind_of_difference_is_named(self):
        for new, says in ((OLD[:-1], "rows missing from NEW: 1, such as g30"), (OLD + [{**OLD[0], "g": ""}], "rows only in NEW: 1, such as (blank)"),
                          (OLD + [OLD[4]], "holds more than once (a join with several partners?): 1, such as g4"), (but(OLD, 2, n=""), "n: 1 blank in NEW only"),
                          (but(OLD, 2, n="6"), "n: 1 differ, by up to 17% of the value"), (but(OLD, 2, day="2026-01-03 05:00"), "day: 1 differ"),
                          ([{k: v for k, v in r.items() if k != "ok"} for r in OLD], "columns only in OLD: ok"), ([{**r, "x": 1} for r in OLD], "columns only in NEW: x")):
            with self.subTest(says=says):
                code, out, _ = self.run_it(OLD, new)
                self.assertEqual(code, 1); self.assertIn(says, out); self.assertIn("not the same: OLD 31 rows", out)
        self.assertIn("n: 2 differ, by up to 50% of the value", self.run_it(OLD, but(but(OLD, 2, n="10"), 9, n="13"))[1])   # the larger gap comes first
        self.assertIn("mean: 1 blank in OLD only", self.run_it(but(OLD, 3, mean=""), OLD)[1])

    def test_tol_is_for_measures_and_never_for_whole_numbers(self):
        new = but(OLD, 5, mean="2.0000001")
        self.assertEqual(self.run_it(OLD, new)[0], 1)
        code, out, _ = self.run_it(OLD, new, "--tol", "1e-6"); self.assertEqual(code, 0); self.assertIn("numbers differ by 5e-08 of their size at most", out)
        ids = [{"g": str(i), "home": str(9000000001 + i)} for i in range(3)]
        self.assertEqual(self.run_it(ids, but(ids, 1, home="9000000003"), "--tol", "1e-3")[0], 1)
        self.assertEqual(self.run_it(OLD, new, "--tol", "2")[0], 2)

    def test_a_code_that_became_a_number_is_a_difference(self):
        rows = [{"g": "007", "zip": "02139"}, {"g": "7", "zip": "2139"}, {"g": "x", "zip": "10001"}, {"g": "x ", "zip": "$5"}]
        self.assertEqual(self.run_it(rows, rows)[0], 0)                                        # 007 and 7, "x" and "x " are four keys
        for i, v in ((0, "2139"), (3, "5"), (2, "10001 ")):
            self.assertEqual(self.run_it(rows, but(rows, i, zip=v))[0], 1, v)
        self.assertEqual(self.run_it(rows, but(rows, 2, zip="10001.0"))[0], 0)

    def test_a_sum_that_cancels_to_nothing(self):
        rows = [{"g": str(i), "v": v} for i, v in enumerate(("1000.5", "0", "-3.25"))]
        self.assertEqual(self.run_it(rows, but(rows, 1, v="-1.1368683772161603e-13"))[0], 0)
        self.assertEqual(self.run_it(rows, but(rows, 1, v="0.001"))[0], 1)

    def test_a_small_value_beside_a_huge_one_is_named(self):
        rows = [{"g": str(i), "v": v} for i, v in enumerate(("1000000000000", "1.5", "7.25"))]
        code, out, _ = self.run_it(rows, but(rows, 1, v="1.9")); self.assertEqual(code, 0); self.assertIn("v: 1 small values lie up to 0.4 apart, such as 1.5 and 1.9", out)
        code, out, _ = self.run_it(rows, but(rows, 1, v="4.5")); self.assertEqual(code, 1)

    def test_a_column_the_first_row_lacks(self):
        rows = [{"g": "a"}] + [{"g": str(i), "x": i} for i in range(40)]
        r = dw.same_result(rows, but(rows, 5, x=99), ["g"])
        self.assertEqual((r["same"], r["compared"], r["columns"]["x"]["differ"]), (False, 1, 1))

    def test_a_nested_value_in_another_order(self):
        self.assertEqual(dw.exact({"p": 1, "q": [1, 2]}), dw.exact({"q": [1, 2], "p": 1})); self.assertNotEqual(dw.exact({"q": [1, 2]}), dw.exact({"q": [2, 1]}))

    def test_what_proves_nothing_or_cannot_be_asked(self):
        code, out, _ = self.run_it([], []); self.assertEqual(code, 1); self.assertIn("both results are empty", out)
        self.assertEqual(self.run_it(OLD, [])[0], 1)
        code, out, _ = self.run_it(OLD[:5], OLD[:5]); self.assertEqual(code, 0); self.assertIn("few: with 5 rows", out)
        code, _, err = self.run_it(OLD + [OLD[0]], OLD); self.assertEqual(code, 2); self.assertIn("does not name one row in OLD: 1 of 31 keys repeat", err)
        code, _, err = self.run_it(OLD, OLD, "--fields", "nope"); self.assertEqual(code, 2); self.assertIn("nope not in the columns of OLD", err)

    def test_fields_and_json(self):
        new = but(OLD, 2, n="6")
        self.assertEqual(self.run_it(OLD, new, "--fields", "mean,ok")[0], 0)
        code, out, _ = self.run_it(OLD, new, "--json"); r = json.loads(out)
        self.assertEqual((code, r["same"], r["rows_that_differ"], r["columns"]["n"]["differ"]), (1, False, 1, 1)); self.assertEqual(r["examples"][0]["key"], ["g2"])

    def test_one_spelling(self):
        for a, b in (("TRUE", "true"), ("2026-01-02T00:00:00Z", "2026-01-02"), ("2026-01-02 05:30:00.000", "2026-01-02 05:30"), ("2026-01-02T05:30:10.250+00:00", "2026-01-02 05:30:10.25"),
                     ("2026-01-02 00:00:10", "2026-01-02 00:00:10"), ("2026-01-02 00:00+05:00", "2026-01-02 00:00+05"), ("2026-01-02T10:00:00+0530", "2026-01-02 10:00+0530"), ("Infinity", "inf"), ("-Infinity", "-inf"), ("true story", "true story")):
            self.assertEqual(dw.one_spelling(a), b)


class LongIds(unittest.TestCase):
    def test_norm_keeps_every_digit(self):
        for a, b in (("1234567890123456781", "1234567890123456782"), ("10_1", "101"), ("-1234567890123456781", "-1234567890123456782"), ("-1234567890123456781", "1234567890123456781"), ("1,234,567,890,123,456,781", "1,234,567,890,123,456,782")):
            self.assertNotEqual(dw.norm(a), dw.norm(b))
        for a, b in (("007", "7"), ("101.0", "101"), ("1,234", "1234"), ("1234567890123456781.0", "1234567890123456781"), ("$1,234,567,890,123,456,781", "1234567890123456781"), (1234567890123456781, "1234567890123456781"), ("0", "-0"), ("000", "0"), ("1e3", "1000")):
            self.assertEqual(dw.norm(a), dw.norm(b))
        self.assertIsNone(dw.num("10_1")); self.assertEqual([dw.norm(x) for x in ("1e400", "2026122514756e7127", "inf", "Infinity")], ["1e400", "2026122514756e7127", "inf", "inf"])

    def test_a_change_behind_a_long_id_is_seen(self):
        for ids in (["1234567890123456781", "1234567890123456782"], ["10_1", "101"]):
            old = [{"id": i, "v": "a"} for i in ids]; r = dw.diff(old, but(old, 0, v="b"), ["id"], None)
            self.assertEqual((r["old_rows"], [c["key"] for c in r["changed"]]), (2, [[ids[0]]]))


if __name__ == "__main__":
    unittest.main()
