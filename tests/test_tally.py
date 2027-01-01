"""`dw.py tally`: the same counts and sums on both sides of a step."""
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

ORDERS = [{"ts": f"2026-{1 + i % 4:02}-{1 + i % 27:02} 10:15:00", "amount": f"{(i * 37 % 900) / 7:.2f}", "shop": "AB"[i % 2]} for i in range(400)]


def month(rows, places=2, factor=1.0):
    t = {}
    for r in rows:
        x = t.setdefault(r["ts"][:7], [0.0, 0]); x[0] += float(r["amount"]) * factor; x[1] += 1
    return [{"month": m, "total": f"{v:.{places}f}", "n": n} for m, (v, n) in sorted(t.items())]


class Tally(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)

    def run_it(self, a, b, *args):
        paths = []
        for name, rows in (("a.csv", a), ("b.csv", b)):
            paths.append(str(Path(self.tmp.name) / name))
            with open(paths[-1], "w", newline="", encoding="utf-8") as f:
                w = csv.DictWriter(f, list(rows[0]) if rows else ["ts", "amount"]); w.writeheader(); w.writerows(rows)
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = dw.main(["tally", *paths, *args])
        return code, out.getvalue(), err.getvalue()

    SUMMARY = ("--by", "ts=month", "--per", "month", "--sum", "amount=total", "--count", "n")

    def test_a_right_summary_agrees_whatever_its_rounding(self):
        for places in (2, 1, 0, 4):
            code, out, _ = self.run_it(ORDERS, month(ORDERS, places), *self.SUMMARY)
            self.assertEqual(code, 0, out); self.assertIn("every month agrees (4)", out)

    def test_each_fault_names_its_month_alone(self):
        march = [r for r in ORDERS if r["ts"].startswith("2026-03")]
        third = [r for r in ORDERS if r not in march[::3]]
        for rows, text in ((third, "2026-03: rows 100 -> 66"), (ORDERS + march, "2026-03: rows 100 -> 200 (+100.00%)")):
            code, out, _ = self.run_it(ORDERS, month(rows), *self.SUMMARY)
            self.assertEqual(code, 1); self.assertIn("1 of 4 in both files differ", out); self.assertIn(text, out)
        code, out, _ = self.run_it(ORDERS, month([r for r in ORDERS if r not in march]), *self.SUMMARY)
        self.assertEqual(code, 1); self.assertIn("only in A: 1 (2026-03), rows 100", out); self.assertIn("0 of 3 in both files differ\n", out)

    def test_a_cent_is_seen_and_a_rounded_total_is_not_blamed(self):
        b = month(ORDERS); b[1]["total"] = f"{float(b[1]['total']) + 0.01:.2f}"
        self.assertEqual(self.run_it(ORDERS, b, *self.SUMMARY)[0], 1)
        b = month(ORDERS); b[1]["total"] += "0000000001"; self.assertEqual(self.run_it(ORDERS, b, *self.SUMMARY)[0], 0)
        b[1]["total"] = f"{float(b[1]['total']) + 0.05:.12f}"; self.assertEqual(self.run_it(ORDERS, b, *self.SUMMARY)[0], 1)   # the source is no rounded copy of its sum
        b = month(ORDERS, 0); b[1]["total"] = str(int(b[1]["total"]) + 1)
        self.assertEqual(self.run_it(ORDERS, b, *self.SUMMARY)[0], 1)

    def test_a_cent_is_seen_in_ten_million_too(self):
        rows = [{"shop": "A", "amount": f"{7_000_000 + i}.37"} for i in range(40)] + [{"shop": "B", "amount": "1.10"}]
        total = [{"shop": "A", "total": "280000794.80"}, {"shop": "B", "total": "1.10"}]
        ask = ("--by", "shop", "--sum", "amount=total")
        self.assertEqual(self.run_it(rows, total, *ask)[0], 0)
        code, out, _ = self.run_it(rows, [{"shop": "A", "total": "280000794.81"}, total[1]], *ask); self.assertEqual(code, 1); self.assertIn("1 of 2", out)
        self.assertEqual(self.run_it(rows, [{"shop": "A", "total": "280000794.80000007"}, total[1]], *ask)[0], 0)           # what a float type leaves
        self.assertEqual(self.run_it(rows, [{"shop": "A", "total": "2.8000079480001e+08"}, total[1]], *ask)[0], 0)

    def test_a_total_that_ends_in_zeros_is_not_a_rounded_one(self):
        rows = [{"shop": "A", "amount": v} for v in ("1.25", "2.25", "0.50")]
        ask = ("--by", "shop", "--sum", "amount=total")
        self.assertEqual(self.run_it(rows, [{"shop": "A", "total": "4.00"}], *ask)[0], 0)
        self.assertEqual(self.run_it(rows, [{"shop": "A", "total": "4.10"}], *ask)[0], 1)
        rows[2]["amount"] = "0.61"
        self.assertEqual(self.run_it(rows, [{"shop": "A", "total": "4.00"}], *ask)[0], 1)
        self.assertEqual(self.run_it(rows, [{"shop": "A", "total": "4.0"}], *ask)[0], 0)                                  # a float column rounded to whole numbers
        self.assertEqual(self.run_it([{"shop": "A", "v": "3.4"}, {"shop": "A", "v": "1.5"}], [{"shop": "A", "v": "3.40"}, {"shop": "A", "v": "1.52"}], "--by", "shop", "--sum", "v")[0], 0)

    def test_another_unit_is_said_once(self):
        out = self.run_it(ORDERS, month(ORDERS, 0, 100), *self.SUMMARY)[1]
        self.assertIn("B is 100 times A in every month", out)

    def test_rows_of_a_summary_are_not_held_against_its_source(self):
        code, out, _ = self.run_it(ORDERS, month(ORDERS), "--by", "ts=month", "--per", "month", "--sum", "amount=total")
        self.assertEqual(code, 0); self.assertIn("their rows were not counted", out)

    def test_two_pulls_and_the_newest_month(self):
        new = [dict(r) for r in ORDERS]
        for r in new:
            if r["ts"].startswith("2026-02"):
                r["amount"] = f"{float(r['amount']) * 1.3:.2f}"
        new += [{"ts": "2026-04-28", "amount": "5.00", "shop": "A"}]
        code, out, _ = self.run_it(ORDERS, new, "--by", "ts", "--per", "month", "--sum", "amount")
        self.assertEqual(code, 1); self.assertIn("2 of 4", out); self.assertRegex(out, r"2026-02: amount .*\(\+30\.\d\d%\)\n"); self.assertRegex(out, r"2026-04: rows 100 -> 101 .*newest of A")
        code, out, _ = self.run_it(ORDERS, new, "--by", "ts", "--per", "month", "--sum", "amount", "--limit", "0.02")
        self.assertIn("1 of 4", out); self.assertIn("1 more moved by less than 0.02", out)
        code, out, _ = self.run_it(ORDERS, ORDERS[::-1], "--by", "ts,shop", "--per", "week", "--sum", "amount"); self.assertEqual(code, 0, out)

    def test_the_newest_month_when_the_date_is_not_the_first_column(self):
        new = [{**r, "amount": "900"} if r["ts"][:7] == "2026-02" and r["shop"] == "B" else r for r in ORDERS]
        code, out, _ = self.run_it(ORDERS, new, "--by", "shop,ts", "--per", "month", "--sum", "amount")
        self.assertEqual(code, 1); self.assertIn("B,2026-02", out); self.assertNotIn("newest of A", out)
        last = max(r["ts"][:7] for r in ORDERS)
        new = [{**r, "amount": "900"} if r["ts"][:7] == last and r["shop"] == "B" else r for r in ORDERS]
        self.assertIn("newest of A", self.run_it(ORDERS, new, "--by", "shop,ts", "--per", "month", "--sum", "amount")[1])
        self.assertNotIn("newest of A", self.run_it(ORDERS, new, "--by", "shop", "--per", "month", "--sum", "amount")[1])

    def test_a_summary_that_kept_the_column_names(self):
        rows = [{"shop": s, "amount": v} for s, v in (("A", "1.5"), ("A", "2.5"), ("B", "3"), ("B", "4"), ("C", "5"))]
        total = [{"shop": "A", "amount": "4"}, {"shop": "B", "amount": "7"}, {"shop": "C", "amount": "5"}]
        code, out, _ = self.run_it(rows, total, "--by", "shop", "--sum", "amount"); self.assertEqual(code, 0, out); self.assertIn("looks like a summary", out)
        code, out, _ = self.run_it(total, rows, "--by", "shop", "--sum", "amount"); self.assertEqual(code, 0, out)
        code, out, _ = self.run_it(rows, [{**total[0], "amount": "4.1"}, *total[1:]], "--by", "shop", "--sum", "amount"); self.assertIn("1 of 3", out)
        code, out, _ = self.run_it(total, [*total, {"shop": "A", "amount": "0"}], "--by", "shop", "--sum", "amount")      # one line given twice is no source of a summary
        self.assertEqual(code, 1); self.assertIn("rows 1 -> 2", out)

    def test_a_pull_with_fewer_places(self):
        new = [{**r, "amount": f"{float(r['amount']):.0f}"} for r in ORDERS]
        self.assertEqual(self.run_it(ORDERS, new, "--by", "shop", "--sum", "amount")[0], 0)
        self.assertEqual(self.run_it(new, ORDERS, "--by", "shop", "--sum", "amount")[0], 0)

    def test_periods_in_any_spelling(self):
        for text, per, want in (("2026-03", "month", "2026-03"), ("20260309", "month", "2026-03"), ("3/9/2026 10:15", "quarter", "2026-Q1"), ("2026", "year", "2026"), ("2026-03-11", "week", "2026-03-09"),
                                ("2026-03-11T00:00:00", "day", "2026-03-11"), ("n.a. yet", "month", "n.a. yet"), ("", "month", ""), ("2026-03-11T00:00:00", None, "2026-03-11"), ("007", None, "7"), ("3E1", None, "3E1"), ("3.0E1", None, "30")):
            self.assertEqual(dw.tally_group(text, per), want, text)
        self.assertEqual(dw.tally_group("09/03/2026", "month", True), "2026-03")
        a = [{"d": f"{d:02}/03/2026", "v": 1} for d in range(1, 29)]
        self.assertEqual(self.run_it(a, [{"d": "2026-03", "v": 29}], "--by", "d", "--per", "month", "--sum", "v")[1].count("2026-03"), 1)  # day first: one month, its sum differs

    def test_large_parts_that_cancel(self):
        a = [{"g": "x", "v": v} for v in ("1e9", "0.1", "-1e9", "0.2")]
        self.assertEqual(self.run_it(a, [{"g": "x", "t": "0.30000001192"}], "--by", "g", "--sum", "v=t")[0], 0)
        self.assertEqual(self.run_it(a, [{"g": "x", "t": "0.35"}], "--by", "g", "--sum", "v=t")[0], 1)

    def test_what_is_left_out_and_what_cannot_be_asked(self):
        a = [dict(r) for r in ORDERS]; a[0]["amount"] = "n/a"; a[1]["amount"] = "soon"
        self.assertIn("A: 2 rows without a number in amount", self.run_it(a, month(ORDERS), *self.SUMMARY)[1])
        for args, text in ((("--by", "nope"), "nope not in the columns of A"), (("--by", ","), "--by needs a column"), (("--by", "ts", "--limit", "1"), "--limit"), (("--by", "ts", "--count", "zz"), "no such column"),
                           (("--by", "ts=month", "--count", "n,m"), "--count takes one")):
            code, _, err = self.run_it(ORDERS, month(ORDERS), *args); self.assertEqual(code, 2, args); self.assertIn(text, err)
        code, out, _ = self.run_it(ORDERS, month(ORDERS), "--by", "shop=month", "--sum", "amount=total"); self.assertEqual(code, 1); self.assertIn("stands in both files: A has A, B; B has 2026-01", out)
        code, out, _ = self.run_it([], [], "--by", "ts"); self.assertEqual(code, 1); self.assertIn("A has none; B has none", out)

    def test_order_note_and_a_group_worth_nothing(self):
        b = month(ORDERS); b[0]["total"] = f"{float(b[0]['total']) + 1:.2f}"; b[2]["total"] = f"{float(b[2]['total']) + 900:.2f}"; b[3]["total"] = f"{float(b[3]['total']) - 3:.2f}"
        out = self.run_it(ORDERS, b, *self.SUMMARY)[1]
        self.assertLess(out.index("  2026-03:"), out.index("  2026-04:")); self.assertLess(out.index("  2026-04:"), out.index("  2026-01:"))   # the largest first
        self.assertNotIn("still filling", out); self.assertNotIn("another unit", out)              # a summary is no pull, and three ratios are no unit
        b = month(ORDERS) + [{"month": "2026-05", "total": "0.00", "n": 0}]
        code, out, _ = self.run_it(ORDERS, b, *self.SUMMARY); self.assertEqual(code, 1); self.assertIn("only in B: 1 (2026-05), rows 0", out)

    def test_whole_numbers_written_with_a_point(self):
        b = [{**r, "total": r["total"] + ".0"} for r in month(ORDERS, 0)]                       # 6289.0, as pandas writes it
        self.assertEqual(self.run_it(ORDERS, b, *self.SUMMARY)[0], 0)

    def test_days_written_day_first(self):
        a = [{"d": f"{d:02}/{m:02}/2026", "v": d} for m in (3, 4) for d in range(1, 31)]
        code, out, _ = self.run_it(a, [{"d": f"2026-{m:02}", "t": 465} for m in (3, 4)], "--by", "d", "--per", "month", "--sum", "v=t")
        self.assertEqual(code, 0, out)

    def test_infinity_is_no_number_to_add(self):
        a = [dict(r) for r in ORDERS]; a[1]["amount"] = "inf"
        code, out, _ = self.run_it(a, month(ORDERS), *self.SUMMARY)
        self.assertEqual(code, 1); self.assertIn("A: 1 rows without a number in amount", out); self.assertIn("1 of 4 in both files differ", out)

    def test_json(self):
        r = json.loads(self.run_it(ORDERS, month(ORDERS[1:]), *self.SUMMARY, "--json")[1])
        self.assertEqual((r["agree"], r["both"], r["differ"][0]["group"], r["differ"][0]["rows"]), (False, 4, ["2026-01"], [100, 99]))


if __name__ == "__main__":
    unittest.main()
