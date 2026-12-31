"""Rules between columns: `check` reads them, `dw.py rules` finds them."""
import contextlib
import csv
import importlib.util
import io
import json
import random
import tempfile
import unittest
from pathlib import Path

spec = importlib.util.spec_from_file_location("dw_rules", Path(__file__).resolve().parents[1] / "skills" / "datawright" / "scripts" / "dw.py")
dw = importlib.util.module_from_spec(spec)
spec.loader.exec_module(dw)


def broken(rows, rule):
    return dw.run_rules(rows, [rule])[0]["broken"]


def orders(n=400, seed=5):
    r, out = random.Random(seed), []
    for i in range(n):
        qty, price, ship = r.randrange(1, 40), r.randrange(100, 9000) / 100, r.randrange(0, 900) / 100
        day = r.randrange(300)
        out.append({"id": str(i), "qty": str(qty), "unit price": f"{price:.2f}", "goods": f"{qty * price:.2f}", "shipping": f"{ship:.2f}", "total": f"{qty * price + ship:.2f}",
                    "share": f"{100 * ship / (qty * price + ship):.1f}", "order_date": dw.date.fromordinal(739000 + day).isoformat(), "ship_date": dw.date.fromordinal(739000 + day + r.randrange(9)).isoformat(),
                    "refund": f"{r.randrange(100, 900) / 100:.2f}" if i % 4 == 0 else "", "refund_reason": r.choice("ab") if i % 4 == 0 else "", "noise": str(r.randrange(10 ** 6))})
    return out


class Language(unittest.TestCase):
    ROWS = [{"a": "1", "b": "2", "c d": "3", "t": "x", "s": "2026-01-31", "e": "02/01/2026"},
            {"a": "5", "b": "2", "c d": "", "t": "y", "s": "2026-03-01", "e": "2026-02-01"},
            {"a": "0", "b": "0", "c d": "7", "t": "X", "s": "", "e": "2026-02-01"}]

    def test_comparisons(self):
        for rule, bad in (("a <= b", [1]), ("a < b", [1, 2]), ("a >= b", [0]), ("a > b", [0, 2]), ("a = b", [0, 1]), ("a == b", [0, 1]), ("a != b", [2]), ("s <= e", [1]), ("s < '2026-02-15'", [1]),
                          ("t = 'x'", [1, 2]), ("t != \"x\"", [0]), ("a + b * 2 = 5", [1, 2]), ("(a + b) * 2 = 6", [1, 2]), ("-a <= -5", [0, 2]), ("a - b - 1 = 2", [0, 2]), ("a / b = 2.5", [0]), ("e - s = 1", [1])):
            with self.subTest(rule=rule):
                self.assertEqual(broken(self.ROWS, rule), bad)

    def test_a_blank_cell_and_a_zero_divisor_say_nothing(self):
        r = dw.run_rules(self.ROWS, ["a < `c d`", "b / a > 0", "`c d` = blank when a = 5", "`c d` != blank", "sum(a, `c d`) = 4", "sum(`c d`) > 0"])
        self.assertEqual([(x["tested"], x["broken"]) for x in r], [(2, []), (2, []), (1, []), (3, [1]), (3, [1, 2]), (2, [])])

    def test_when_and_within(self):
        self.assertEqual(broken(self.ROWS, "b = 2 when a > 0"), []); self.assertEqual(broken(self.ROWS, "b = 3 when a > 0 and t = 'y'"), [1])
        self.assertEqual(broken(self.ROWS, "a = b within 1"), [1]); self.assertEqual(broken(self.ROWS, "a = b within 1%"), [0, 1]); self.assertEqual(broken(self.ROWS, "a = b within 150%"), []); self.assertEqual(broken(self.ROWS, "a <= b within 3"), []); self.assertEqual(broken(self.ROWS, "a >= b within 0.5"), [0])

    def test_a_cent_in_ten_million_counts_and_the_noise_of_floats_does_not(self):
        rows = [{"x": "10000000.10", "y": "0.20", "z": "10000000.30"}, {"x": "10000000.10", "y": "0.20", "z": "10000000.31"}, {"x": "0.1", "y": "0.2", "z": "0.3"}]
        self.assertEqual(broken(rows, "z = x + y"), [1]); self.assertEqual(broken(rows, "y = z - x"), [1])

    def test_two_ids_that_differ_in_the_last_digit_are_two(self):
        for n in (1234567890123, 9007199254740990, 100000000000000001):
            rows = [{"a": str(n), "b": str(n)}, {"a": str(n), "b": str(n + 1)}, {"a": n + 1, "b": n}, {"a": f"-{n}", "b": f"-{n + 1}"}]
            with self.subTest(n=n):
                self.assertEqual(broken(rows, "a = b"), [1, 2, 3]); self.assertEqual(broken(rows, "a <= b"), [2, 3]); self.assertEqual(broken(rows, "a = b within 1"), [])
        self.assertEqual(broken([{"x": "0.1", "y": "30000000000000", "z": "3000000000000"}], "z = x * y"), [])

    def test_hours_count_within_a_day(self):
        rows = [{"s": "2026-01-02 09:30", "e": "2026-01-02T10:00:00"}, {"s": "2026-01-02 11:30", "e": "2026-01-02 10:00"}, {"s": "1/2/2026 11:30 AM", "e": "1/2/2026 1:00 PM"}, {"s": "1/2/2026 12:10 AM", "e": "1/2/2026 1:00 AM"}]
        self.assertEqual(broken(rows, "s <= e"), [1])

    def test_a_day_written_day_first(self):
        self.assertEqual(broken([{"s": "28/09/2025", "e": "01/10/2025"}, {"s": "02/10/2025", "e": "01/10/2025"}, {"s": "03/01/2025", "e": "13/01/2025"}], "s <= e"), [1])

    def test_a_cell_that_does_not_fit_is_counted_and_is_not_blank(self):
        rows = [{"a": str(i), "b": str(i + 1)} for i in range(99)] + [{"a": "??", "b": "4"}]
        r = dw.run_rules(rows, ["a <= b", "a != blank"]); self.assertEqual([(x["broken"], x["odd"]) for x in r], [([], 1), ([], 1)]); self.assertEqual(r[0]["tested"], 99)

    def test_what_cannot_be_read_is_said(self):
        for rule in ("a", "a <", "a <= ", "a <= b c", "a ? b", "(a = b", "a = b within", "a = b when", "blank = a", "a < blank", "sum a = 1", "a <= b b", "t < 'z'", "t + a = 1", "a = 'x'", "a + 1 = blank", "= 3"):
            with self.subTest(rule=rule), self.assertRaises(ValueError):
                broken(self.ROWS, rule)
        for bad in ("a <= b", [1], [""], {"a": 1}):
            with self.subTest(rows=bad), self.assertRaises(ValueError):
                dw.run_rules(self.ROWS, bad)

    def test_in_check(self):
        sch = {"columns": {"a": {"type": "number"}}, "rows": ["a <= b", "a >= 0", "gone = a", "a = b when b = 77"]}
        r = dw.check(self.ROWS, sch, min_rows=1, key=["t"])
        self.assertEqual([(f["rule"], f["count"], f["sample"]) for f in r["failed"]], [("a <= b", 1, ["y"]), ("gone = a", 3, ["no column gone"])])
        self.assertEqual(r["rules_passed"], 2); self.assertTrue(any("b = 77" in w and "nothing" in w for w in r["warnings"]), r["warnings"])
        self.assertNotIn("rules_passed", dw.check(self.ROWS, {"columns": {}}, min_rows=1))
        self.assertFalse([f for f in dw.check([], sch)["failed"] if f["column"] == "(rows)"])

    def test_schema_diff_sees_the_rules(self):
        d = dw.schema_diff({"rows": ["a <= b", "a > 0"]}, {"rows": ["a <= b", "a = 1"]})
        self.assertEqual([(c["level"], c["change"]) for c in d["changes"]], [("minor", "rule 'a > 0' removed"), ("major", "rule 'a = 1' added")])


class Finding(unittest.TestCase):
    def found(self, rows, **kw):
        return {r["rule"]: r["broken"] for r in dw.find_rules(rows, **kw)}

    def test_the_bookkeeping_of_a_table_is_found(self):
        got = self.found(orders())
        for rule in ("goods = qty * `unit price`", "total = goods + shipping", "share = 100 * shipping / total within 0.05", "order_date <= ship_date", "refund, refund_reason are blank together"):
            self.assertEqual(got.get(rule), [], (rule, list(got)))
        self.assertFalse([r for r in got if "noise" in r or "id" in r.split()], got)

    def test_each_fault_names_its_row(self):
        for col, val in (("goods", "1.00"), ("qty", "77"), ("total", "3"), ("ship_date", "2020-01-01"), ("refund_reason", "a"), ("share", "99.9"), ("share", "12.3456789"), ("goods", "123.4567890123")):
            rows = orders(); rows[7 if col != "refund_reason" else 5][col] = val; n = 7 if col != "refund_reason" else 5
            with self.subTest(col=col):
                self.assertTrue(any(b == [n] for b in self.found(rows).values()), self.found(rows))

    def test_a_total_of_neighbours_with_blank_parts(self):
        r = random.Random(1)
        rows = [{"region": "x", **{f"q{i}": str(r.randrange(1, 500)) if r.random() > 0.2 else "" for i in range(4)}} for _ in range(90)]
        for x in rows:
            x["all"] = str(sum(int(x[f"q{i}"] or 0) for i in range(4)))
        rows[3]["all"] = "7"
        self.assertEqual(self.found(rows).get("all = sum(q0, q1, q2, q3)"), [3])

    def test_a_fact_stored_twice(self):
        rows = [{"depth": f"{i * 7 % 131}.5", "sample_depth": f"{i * 7 % 131}.5"} for i in range(200)]; rows[9]["depth"] = "4000"
        self.assertEqual(self.found(rows), {"sample_depth = depth": [9]})

    def test_a_spread_that_runs_on_across_zero_is_no_rule(self):
        r = random.Random(3); rows = []
        for _ in range(3000):
            a = r.lognormvariate(5, 0.5); rows.append({"low_price": f"{a:.0f}", "high_price": f"{a * r.gauss(1.2, 0.09):.0f}"})
        self.assertEqual(self.found(rows), {})

    def test_columns_that_have_nothing_to_do_with_each_other(self):
        r = random.Random(4)
        rows = [{"width_a": str(r.randrange(100)), "width_b": str(r.randrange(100)), "height": str(1000 + r.randrange(100)), "text": r.choice("abc"), "gap": "" if r.random() < 0.3 else "1", "hole": "" if r.random() < 0.3 else "1"} for _ in range(500)]
        self.assertEqual(self.found(rows), {})

    def test_two_scales_far_apart_make_no_rule(self):
        r = random.Random(7)
        self.assertEqual(self.found([{"low_load": str(r.randrange(100)), "high_load": str(1000 + r.randrange(100))} for _ in range(300)]), {})

    def test_a_shared_word_needs_rows_where_both_are_equal(self):
        r = random.Random(8); rows = []
        for _ in range(400):
            a = r.randrange(500); rows.append({"asthma_rate": str(a), "sleep_rate": str(a + r.randrange(3, 60))})
        self.assertEqual(self.found(rows), {})
        for i in range(0, 400, 20):
            rows[i]["sleep_rate"] = rows[i]["asthma_rate"]
        self.assertEqual(self.found(rows), {"asthma_rate <= sleep_rate": []})

    def test_a_percentage_is_not_held_against_its_count(self):
        r = random.Random(11); rows = [{"foster (%)": f"{k / 9:.1f}", "foster": str(k), "foster_max": str(k + r.randrange(9))} for k in (r.randrange(300) for _ in range(400))]
        self.assertEqual({k for k in self.found(rows) if "<=" in k}, {"foster <= foster_max"})

    def test_a_long_id_stored_twice(self):
        rows = [{"ref": str(10 ** 17 + 7919 * i), "copy": str(10 ** 17 + 7919 * i + (i in (5, 90)))} for i in range(200)]
        self.assertEqual(self.found(rows), {"copy = ref": [5, 90]})

    def test_a_word_that_many_columns_share_says_nothing(self):
        r = random.Random(9); rows = []
        for _ in range(400):
            a = r.randrange(300); rows.append({f"adult_{c}": str(a + k * r.randrange(40)) for k, c in enumerate("fiction poetry travel cooking history science music".split())})
        self.assertEqual({k for k in self.found(rows)}, set())
        self.assertIn("adult_fiction <= adult_travel", self.found([{k: v for k, v in x.items() if "music" not in k} for x in rows]))

    def test_the_middle_of_three_is_enough(self):
        r = random.Random(10); rows = []
        for _ in range(300):
            a = r.randrange(400); b = a + r.randrange(20); rows.append({"start_day": str(a), "mid_day": str(b), "end_day": str(b + r.randrange(20))})
        self.assertEqual(set(self.found(rows)), {"start_day <= mid_day", "mid_day <= end_day"})

    def test_a_blank_beside_a_zero_is_no_break(self):
        r = random.Random(11); rows = [{"cars": "0" if i % 3 == 0 else str(r.randrange(1, 9)), "speed": "0" if i % 3 == 0 else str(r.randrange(20, 70))} for i in range(300)]
        rows[3]["speed"] = ""; rows[6]["speed"] = "44"
        self.assertEqual(self.found(rows), {"cars, speed are 0 together": [6]})

    def test_quotients_near_zero_are_no_rule(self):
        r = random.Random(12)
        rows = [{"fips": str(r.randrange(1, 90)), "traffic": str(r.randrange(5000, 90000)), "curves": str(r.choice([0] * 80 + [1, 2, 3, 4, 5, 6, 7]))} for _ in range(900)]
        self.assertEqual(self.found(rows), {})

    def test_a_formula_that_would_fit_another_row_as_well_is_none(self):
        r = random.Random(13); rows = []
        for _ in range(900):
            c = "0" if r.random() < 0.75 else f"{r.randrange(1, 900) / 100:.2f}"; rows.append({"curves": c, "grades": c, "piece": f"{r.random() * 0.004:.11f}"})
        self.assertEqual(self.found(rows), {"curves, grades are 0 together": []})

    def test_start_and_end_need_no_equal_rows(self):
        r = random.Random(6); rows = []
        for _ in range(300):
            a = r.randrange(500); rows.append({"start_mile": str(a), "end_mile": str(a + r.randrange(5, 50)), "other": str(r.randrange(9000))})
        self.assertEqual(self.found(rows), {"start_mile <= end_mile": []})
        rows[4]["end_mile"] = "0"; rows[4]["start_mile"] = "44"; self.assertEqual(self.found(rows), {"start_mile <= end_mile": [4]})

    def test_most(self):
        rows = orders()
        for i in range(12):
            rows[i * 9]["ship_date"] = "2001-01-01"
        self.assertNotIn("order_date <= ship_date", self.found(rows)); self.assertEqual(len(self.found(rows, most=0.04)["order_date <= ship_date"]), 12)

    def test_small_and_odd_tables(self):
        for rows in ([], [{}], [{"a": "1"}], [{"a": "", "b": ""}] * 50, [{"a": "1", "b": "1", "c": "1"}] * 50, [{"a`b": str(i), "": str(i), "c": str(i * i)} for i in range(60)], [{"a": i, "b": [i], "c": None, "d": True} for i in range(60)]):
            self.assertIsInstance(dw.find_rules(rows), list)

    def test_every_rule_found_is_one_that_check_reads(self):
        rows = orders(); rows[7]["goods"] = "1"; rows[5]["refund_reason"] = "a"
        for r in dw.find_rules(rows):
            for text in r.get("rules", [r["rule"]]):
                got = broken(rows, text); self.assertTrue(set(got) <= set(r["broken"]), text)
                if "rules" not in r:
                    self.assertEqual(got, r["broken"], text)


class Command(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.csv, self.schema = (str(Path(self.tmp.name) / n) for n in ("o.csv", "s.json"))
        self.rows = orders(); self.rows[7]["total"] = "3"; self.write(self.rows)

    def write(self, rows):
        with open(self.csv, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, list(rows[0])); w.writeheader(); w.writerows(rows)

    def run_it(self, *args):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = dw.main(list(args))
        return code, out.getvalue(), err.getvalue()

    def test_output(self):
        code, out, _ = self.run_it("rules", self.csv, "--key", "id")
        self.assertEqual(code, 0); self.assertIn("total = goods + shipping: broken by 1 of 400", out); self.assertIn("    7: total 3, goods ", out); self.assertNotIn("order_date", out)
        self.assertIn("order_date <= ship_date (400)", self.run_it("rules", self.csv, "--all")[1]); self.assertIn("row 8: ", self.run_it("rules", self.csv)[1])
        out = self.run_it("rules", self.csv, "--all", "--cols", "ship_date")[1]; self.assertIn("order_date <=", out); self.assertNotIn("goods", out)
        self.assertIn("more (--show)", self.run_it("rules", self.csv, "--show", "1")[1])
        got = json.loads(self.run_it("rules", self.csv, "--json")[1]); self.assertIn([8], [r["broken"] for r in got])

    def test_from_rules_to_check(self):
        Path(self.schema).write_text(json.dumps({"version": "1.0.0", "columns": {"qty": {"type": "number"}}, "rows": ["qty > 0"]}), encoding="utf-8")
        self.run_it("rules", self.csv, "--schema", self.schema); self.run_it("rules", self.csv, "--schema", self.schema)
        s = json.loads(Path(self.schema).read_text(encoding="utf-8")); self.assertEqual(s["version"], "1.0.0"); self.assertEqual(s["rows"][0], "qty > 0"); self.assertEqual(len(s["rows"]), len(set(s["rows"]))); self.assertIn("refund = blank when refund_reason = blank", s["rows"])
        code, out, _ = self.run_it("check", self.csv, "--schema", self.schema); self.assertEqual(code, 1); self.assertIn("FAIL total = goods + shipping: 1 rows, e.g. 8", out)
        self.write(orders(300, seed=8)); code, out, _ = self.run_it("check", self.csv, "--schema", self.schema); self.assertEqual(code, 0, out); self.assertIn("rules between columns pass", out)

    def test_a_schema_without_rules_and_a_file_that_is_none(self):
        Path(self.schema).write_text('{"columns": {}, "rows": null}', encoding="utf-8")
        self.assertEqual(self.run_it("rules", self.csv, "--schema", self.schema)[0], 0); self.assertIn("order_date <= ship_date", json.loads(Path(self.schema).read_text(encoding="utf-8"))["rows"])
        for text in ("[1, 2]", '{"rows": "a <= b"}'):
            Path(self.schema).write_text(text, encoding="utf-8"); code, _, err = self.run_it("rules", self.csv, "--schema", self.schema)
            self.assertEqual(code, 2); self.assertIn("is no schema", err); self.assertEqual(Path(self.schema).read_text(encoding="utf-8"), text)

    def test_refusals(self):
        for args in (("--most", "0.5"), ("--most", "-1"), ("--cols", "nope")):
            code, _, err = self.run_it("rules", self.csv, *args); self.assertEqual(code, 2, args); self.assertTrue(err.startswith("error:"), err)


if __name__ == "__main__":
    unittest.main()
