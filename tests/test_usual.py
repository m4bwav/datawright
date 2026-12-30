"""dw.py usual: the newest value of a series against the misses of a simple forecast before it."""
import contextlib
import csv
import importlib.util
import io
import json
import math
import random
import tempfile
import unittest
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("dw_usual", ROOT / "skills" / "datawright" / "scripts" / "dw.py")
dw = importlib.util.module_from_spec(spec)
spec.loader.exec_module(dw)


def months(n, start=2015):
    return [f"{start + i // 12}-{i % 12 + 1:02d}" for i in range(n)]


def seasonal(n, seed=1, level=1000):
    rnd = random.Random(seed)
    return [round(level * (1 + i / 200) * (1 + 0.5 * math.sin(i * math.pi / 6)) * rnd.gauss(1, 0.03)) for i in range(n)]


class UsualTests(unittest.TestCase):
    def run_it(self, rows, *more, head=("t", "v")):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "x.csv"
            with open(f, "w", newline="", encoding="utf-8") as h:
                csv.writer(h).writerows([head, *rows])
            out, err = io.StringIO(), io.StringIO()
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                code = dw.main(["usual", str(f), "--time", "t", "--value", "v", *more])
        return code, out.getvalue(), err.getvalue()

    def test_season_and_trend_are_ordinary(self):
        v = seasonal(90)
        code, out, _ = self.run_it(zip(months(90), v))
        self.assertEqual(code, 0, out)
        self.assertIn("usual    2022-06", out)
        self.assertIn("from the season before", out)
        for change, way in ((1.3, "up"), (0.7, "down")):
            code, out, _ = self.run_it(zip(months(90), v[:-1] + [round(v[-1] * change)]))
            self.assertEqual(code, 1, way)
            self.assertIn("UNUSUAL  2022-06", out)
            self.assertIn("none of the 60 months before it", out)

    def test_the_band_is_the_verdict(self):
        v = seasonal(90)
        r = dw.usual(v, 12)
        self.assertEqual(r["past"], 60)
        self.assertLess(r["low"], r["expected"])
        for end, odd in ((r["low"] * 0.999, True), (r["low"] * 1.001, False), (r["high"] * 0.999, False), (r["high"] * 1.001, True)):
            self.assertEqual(dw.usual(v[:-1] + [end], 12)["unusual"], odd, end)
        self.assertAlmostEqual(r["by_chance"], 2 / 61)

    def test_how_often_nothing_is_called(self):
        """Noise without any change: called as often as the note says, 2 in 61."""
        rnd = random.Random(5)
        hit = sum(dw.usual([rnd.gauss(100, 10) for _ in range(80)], 1)["unusual"] for _ in range(600))
        self.assertTrue(8 <= hit <= 34, hit)

    def test_short_history(self):
        code, _, err = self.run_it(zip(months(20), seasonal(20)))
        self.assertEqual(code, 2)
        self.assertIn("at least 20 months", err)
        self.assertIsNone(dw.usual(list(range(1, 24)), 1))  # 20 misses, the newest among them
        self.assertEqual(dw.usual(list(range(1, 25)), 1)["past"], 20)
        self.assertIsNone(dw.usual([5] * 4 + [None] * 12 + [6] * 14, 1))  # long enough, but mostly empty

    def test_groups(self):
        rows = [(m, v, s) for s, seed in (("a", 1), ("b", 2), ("c", 3)) for m, v in zip(months(90), seasonal(90, seed))]
        rows[89] = (*rows[89][:1], 50, "a")
        code, out, _ = self.run_it(rows + [("2022-06", 5, "new")], "--by", "s", head=("t", "v", "s"))
        self.assertEqual(code, 1)
        self.assertIn("UNUSUAL  a: 2022-06 50", out)
        self.assertIn("1 of 3 judged values", out)
        self.assertIn("about 0.1 would be by chance", out)
        self.assertIn("1 series not judged", out)
        code, _, err = self.run_it(rows, head=("t", "v", "s"))
        self.assertEqual(code, 2)
        self.assertIn("180 rows share a month with another row (first: 2015-01)", err)
        out = json.loads(self.run_it(rows[:-3], "--by", "s", "--json", head=("t", "v", "s"))[1])
        self.assertEqual((out["judged"], out["end_early"], out["season"], out["every"]), (3, 1, 12, "month"))

    def test_last(self):
        v = seasonal(90)
        v[80] *= 2
        code, out, _ = self.run_it(zip(months(90), v), "--last", "12")
        self.assertEqual(code, 1)
        self.assertIn("UNUSUAL  2021-09", out)
        self.assertIn("of 12 judged values", out)
        self.assertEqual(self.run_it(zip(months(90), v), "--last", "0")[0], 2)

    def test_per(self):
        v = seasonal(90)
        rows = [(m, a * 3 if i > 60 else a, 300 if i > 60 else 100) for i, (m, a) in enumerate(zip(months(90), v))]
        self.assertEqual(self.run_it(rows, "--per", "beds", head=("t", "v", "beds"))[0], 0)
        rows[-1] = (rows[-1][0], rows[-1][1] / 10, 30)
        self.assertIn("base is under half", self.run_it(rows, "--per", "beds", head=("t", "v", "beds"))[1])
        rows[-1] = (rows[-1][0], 5, 0)
        self.assertEqual(self.run_it(rows, "--per", "beds", head=("t", "v", "beds"))[0], 2)

    def test_holes_and_blanks(self):
        rows = [r for i, r in enumerate(zip(months(90), seasonal(90))) if i not in (40, 41, 70)]
        rows[50] = (rows[50][0], "NA")
        code, out, _ = self.run_it(rows)
        self.assertEqual(code, 0)
        self.assertIn("3 months have no row", out)
        code, _, err = self.run_it(rows[:-1] + [(rows[-1][0], "")])
        self.assertEqual(code, 2)
        self.assertIn("a value for its newest month", err)

    def test_values_below_zero_and_no_change_at_all(self):
        rnd = random.Random(3)
        v = [rnd.gauss(0, 5) for _ in range(60)]
        self.assertFalse(dw.usual(v + [1], 1)["unusual"])
        self.assertTrue(dw.usual(v + [-60], 1)["unusual"])
        self.assertFalse(dw.usual([7] * 40, 12)["unusual"])
        self.assertTrue(dw.usual([7] * 40 + [8], 12)["unusual"])
        self.assertFalse(dw.usual([0] * 40, 12)["unusual"])
        json.loads(self.run_it(zip(months(41), [7] * 40 + [8]), "--json")[1], parse_constant=self.fail)

    def test_periods(self):
        d = date(2024, 1, 1)
        for texts, step, per in ((months(5), "month", 12), (["2020", "2021"], "year", 1), (["2020-Q3", "2020 Q4", "2021Q1"], "quarter", 4),
                                 ([str(d + timedelta(7 * i)) for i in range(5)], "week", 52), ([str(d + timedelta(i)) for i in range(9)], "day", 7),
                                 ([str(d + timedelta(i)) for i in range(12) if i % 7 < 5], "working day", 5), (["20240131", "20240229", "20240331"], "month", 12),
                                 (["2020-12-31", "2021-12-31", "2022-12-31"], "year", 1), (["2024-03-31", "2024-06-30", "2024-09-30"], "quarter", 4),
                                 (["2020-W52", "2020-W53", "2021-W01"], "week", 52), (["2024W08", "2024W09"], "week", 52)):
            at, name, season = dw.step_of(texts)
            self.assertEqual((name, season), (step, per), texts)
            self.assertEqual([b - a for a, b in zip(at, at[1:])], [1] * (len(at) - 1), texts)
        for bad in (["2020", "2020-01"], ["31/01/2024"], ["2024-01-01", "2024-01-15"], ["2024-02-30", "2024-03-01"], ["2024-12", "2024-13"], ["2024-00"], ["2021-W53"]):
            with self.assertRaises(ValueError, msg=bad):
                dw.step_of(bad)

    def test_months_that_end_on_other_days(self):
        rows = [(m + ("-01" if s == "a" else "-28"), v, s) for s in "ab" for m, v in zip(months(90), seasonal(90))]
        code, out, _ = self.run_it(rows, "--by", "s", head=("t", "v", "s"))
        self.assertEqual(code, 0)
        self.assertIn("0 of 2 judged values", out)

    def test_the_three_forecasts(self):
        x = [10, 20, 30, 40, 50, 60, 70, 80, None]
        g = dw.guesses(x, 8, 4)
        self.assertEqual((g["the last value"], g["the median of the last 6"]), (80, 55))
        self.assertAlmostEqual(g["the season before"], 50 * (60 + 70 + 80) / (20 + 30 + 40))
        self.assertNotIn("the season before", dw.guesses(x, 8, 1))
        self.assertIsNone(dw.guesses([10, None, None, None, 50, 60, 70, 80, None], 8, 4)["the season before"])

    def test_what_is_printed_first(self):
        rows = [(m, round(v * by) if m == "2022-06" else v, s) for s, by in (("a", 1.5), ("b", 5), ("c", 1)) for m, v in zip(months(90), seasonal(90))]
        code, out, _ = self.run_it(rows, "--by", "s", "--show", "1", head=("t", "v", "s"))
        self.assertTrue(out.startswith("UNUSUAL  b: "), out)
        self.assertNotIn("a: ", out)
        self.assertIn("and 1 more", out)
        r = json.loads(self.run_it(rows[:90], "--per", "v", "--season", "1", "--json", head=("t", "v", "s"))[1])
        self.assertEqual((r["season"], r["results"][0]["value"], r["results"][0]["forecast"]), (1, 1.0, "the last value"))

    def test_words_among_the_numbers_are_counted(self):
        rows = [[m, v] for m, v in zip(months(90), seasonal(90))]
        rows[20][1], rows[30][1], rows[40][1] = "<10", "suppressed", ""
        _, out, _ = self.run_it(rows)
        self.assertIn("2 values are no number (first: '<10')", out)
        code, _, err = self.run_it([(m, "4.5%") for m in months(40)])
        self.assertEqual(code, 2)
        self.assertIn("40 values are no number (first: '4.5%')", err)

    def test_wrong_columns_and_empty_files(self):
        self.assertEqual(self.run_it(zip(months(40), range(40)), "--show", "-1")[0], 2)
        self.assertEqual(self.run_it([])[0], 2)
        self.assertEqual(self.run_it([("", 1)])[0], 2)
        self.assertEqual(self.run_it([("2024-01", 1)], "--by", "nope")[0], 2)
        self.assertEqual(self.run_it([("2024-01", 1)], "--season", "0")[0], 2)
        self.assertEqual(self.run_it([("2024-01", 1)])[0], 2)


if __name__ == "__main__":
    unittest.main()
