import csv
import io
import json
import random
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from importlib import util
from itertools import product
from pathlib import Path

spec = util.spec_from_file_location("dw", Path(__file__).resolve().parent.parent / "skills" / "datawright" / "scripts" / "dw.py")
dw = util.module_from_spec(spec)
spec.loader.exec_module(dw)


def cells(*axes, seed=1, low=50, high=5000):
    """A made-up table: axes are (column, levels); the amounts are random whole numbers."""
    rnd = random.Random(seed)
    names = [n for n, _ in axes]
    return [{**dict(zip(names, k)), "n": rnd.randrange(low, high)} for k in product(*(v for _, v in axes))]


def add(rows, column, level, parts=None):
    """rows and, for each slice, one more row that holds the sum over the parts (all levels when None)."""
    rest = [c for c in rows[0] if c not in (column, "n")]
    sums = {}
    for r in rows:
        if parts is None or r[column] in parts:
            k = tuple(r[c] for c in rest)
            sums[k] = sums.get(k, 0) + r["n"]
    return rows + [{**dict(zip(rest, k)), column: level, "n": v} for k, v in sums.items()]


YEARS = ("year", ["2019", "2020", "2021"])
TOWNS = ("town", ["Ash", "Birch", "Cedar", "Dell", "Elm"])
SEX = ("sex", ["F", "M"])


class Totals(unittest.TestCase):
    def found(self, rows, **k):
        return {(f["column"], f["level"]): f["kind"] for f in dw.total_rows(rows, **k)["found"]}

    def run_it(self, rows, *more, raw=None):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "t.csv"
            with open(f, "w", newline="", encoding="utf-8") as h:
                if raw is None:
                    w = csv.DictWriter(h, list(rows[0]))
                    w.writeheader()
                    w.writerows(rows)
                else:
                    h.write(raw)
            out, err = io.StringIO(), io.StringIO()
            with redirect_stdout(out), redirect_stderr(err):
                code = dw.main(["totals", str(f), *more])
            return code, out.getvalue(), err.getvalue()

    def test_two_columns_with_totals_one_of_them_with_the_name_of_a_place(self):
        rows = add(add(cells(YEARS, TOWNS, SEX), "town", "Woodshire"), "sex", "T")
        self.assertEqual(self.found(rows), {("town", "Woodshire"): "whole", ("sex", "T"): "whole"})
        code, out, _ = self.run_it(rows)
        self.assertEqual(code, 1)
        self.assertIn(", 4 times the ", out)

    def test_none(self):
        for seed in range(20):
            rows = cells(YEARS, TOWNS, SEX, seed=seed)
            self.assertEqual(self.found(rows), {}, seed)
        code, out, _ = self.run_it(rows)
        self.assertEqual((code, out.splitlines()[-1]), (0, "no level holds the sum of others"))

    def test_equal_numbers_are_no_total(self):
        self.assertEqual(self.found([{**r, "n": 700} for r in cells(YEARS, TOWNS)]), {})
        self.assertEqual(self.found([{**r, "n": 1400 if r["town"] == "Ash" else 700} for r in cells(YEARS, ("town", ["Ash", "Birch", "Cedar"]))]), {})

    def test_blank_level_of_a_rollup(self):
        self.assertEqual(self.found(add(cells(YEARS, TOWNS), "town", "")), {("town", ""): "whole"})

    def test_others_that_split_it_twice(self):
        rows = cells(YEARS, TOWNS)
        rows = add(rows, "town", "All")
        rows += [{**r, "town": "north"} for r in add(cells(YEARS, TOWNS), "town", "x", ["Ash", "Birch"]) if r["town"] == "x"]
        rows += [{**r, "town": "south"} for r in add(cells(YEARS, TOWNS), "town", "x", ["Cedar", "Dell", "Elm"]) if r["town"] == "x"]
        f = dw.total_rows(rows)["found"]
        self.assertEqual((f[0]["level"], f[0]["kind"]), ("All", "whole"))
        self.assertIn("2 times over", f[0]["of"])
        self.assertAlmostEqual(self.sums(rows, f), 3)

    def sums(self, rows, found):
        s, once = dw.without_totals(rows, found, "n")
        return s / once

    def test_codes(self):
        rows = cells(YEARS, ("geo", ["AA1", "AA2", "AA3", "BB1", "BB2", "CC1"]))
        for c in ("AA", "BB", "CC"):
            rows = add(rows, "geo", c, [x for x in ("AA1", "AA2", "AA3", "BB1", "BB2", "CC1") if x.startswith(c)])
        self.assertEqual(self.found(rows), {("geo", c): "part" for c in ("AA", "BB", "CC")})
        self.assertAlmostEqual(self.sums(rows, dw.total_rows(rows)["found"]), 2)

    def test_subtotals_after_their_parts_and_a_total_of_the_subtotals(self):
        rows = []
        for y in YEARS[1]:
            one = cells(("town", ["Ash", "Birch", "Cedar"]), seed=int(y)); two = cells(("town", ["Dell", "Elm"]), seed=int(y) + 9)
            a, b = sum(r["n"] for r in one), sum(r["n"] for r in two)
            rows += [{**r, "year": y} for r in [*one, {"town": "Northern part", "n": a}, *two, {"town": "Southern part", "n": b}, {"town": "Woodshire", "n": a + b}]]
        self.assertEqual(self.found(rows), {("town", "Northern part"): "part", ("town", "Southern part"): "part", ("town", "Woodshire"): "whole"})
        self.assertAlmostEqual(self.sums(rows, dw.total_rows(rows)["found"]), 3)

    def test_subtotals_before_their_parts(self):
        rows = []
        for y in YEARS[1]:
            one = cells(("town", ["Ash", "Birch", "Cedar"]), seed=int(y)); two = cells(("town", ["Dell", "Elm"]), seed=int(y) + 9)
            rows += [{**r, "year": y} for r in [{"town": "North", "n": sum(r["n"] for r in one)}, *one, {"town": "South", "n": sum(r["n"] for r in two)}, *two]]
        self.assertEqual(self.found(rows), {("town", "North"): "part", ("town", "South"): "part"})

    def test_rounded_codes(self):
        geo = ("geo", ["AA1", "AA2", "AA3", "BB1", "BB2", "BB3"])
        rows = add(add(cells(("year", list("abcdef")), geo), "geo", "AA", geo[1][:3]), "geo", "BB", geo[1][3:])
        self.assertEqual(self.found([{**r, "n": 5 * round(r["n"] / 5)} for r in rows]), {("geo", "AA"): "part", ("geo", "BB"): "part"})

    def test_two_equal_parts_prove_nothing(self):
        rnd = random.Random(2)
        rows = []
        for y in "abcdefgh":
            x, z = rnd.randrange(500, 900), rnd.randrange(3000, 9000)
            rows += [{"year": y, "geo": g, "n": n} for g, n in (("AA", 2 * x), ("AA1", x), ("AA2", x), ("BB", z), ("CC", z + 77))]
        self.assertEqual(self.found(rows), {})

    def test_holds_in_too_few_places(self):
        years = ("year", list("abcdefghij"))
        rows = add(cells(years, TOWNS), "town", "Woodshire")
        self.assertEqual(self.found([{**r, "n": round(1.1 * r["n"])} if r["town"] == "Woodshire" and r["year"] > "f" else r for r in rows]), {})
        some = [r for r in rows if not (r["town"] == "Elm" and r["year"] > "f")]
        self.assertEqual(self.found(some), {("town", "Woodshire"): "whole"})
        self.assertEqual(self.found([r for r in rows if not (r["town"] == "Elm" and r["year"] > "d")]), {})

    def test_three_numbers_that_are_nearly_the_same(self):
        rnd = random.Random(6)
        rows = []
        for y in "abcdefgh":
            x, c, d = rnd.randrange(50000, 90000), rnd.randrange(9000, 20000), rnd.randrange(9000, 20000)
            rows += [{"year": y, "town": t, "n": n} for t, n in (("Ash", x), ("Birch", x - 5), ("Cedar", c), ("Dell", d), ("Elm", x + 5 - c - d))]
        self.assertEqual(self.found(rows), {})

    def test_only_what_is_proved_leaves_the_sum(self):
        rows = [{**r, "n": round(r["n"] * 1.3) if r["sex"] == "Total" else r["n"]} for r in add(cells(YEARS, TOWNS, SEX), "sex", "Total")]
        self.assertEqual(self.sums(rows, dw.total_rows(rows)["found"]), 1)

    def test_rounded_numbers(self):
        rows = [{**r, "n": 5 * round(r["n"] / 5)} for r in add(cells(YEARS, TOWNS, SEX), "town", "Woodshire")]
        self.assertEqual(self.found(rows), {("town", "Woodshire"): "whole"})
        rows = [{**r, "n": f"{r['n'] / 1000:.1f}"} for r in add(cells(YEARS, TOWNS, SEX, low=20000, high=90000), "town", "Woodshire")]
        self.assertEqual(self.found(rows), {("town", "Woodshire"): "whole"})

    def test_parts_left_out_of_the_table(self):
        rows = [r for r in add(cells(YEARS, TOWNS, SEX), "sex", "Total") if not (r["sex"] == "F" and r["n"] < 800)]
        self.assertEqual(self.found(rows), {("sex", "Total"): "whole"})
        rows = [{**r, "n": round(r["n"] * 1.01) if r["sex"] == "Total" else r["n"]} for r in add(cells(YEARS, TOWNS, SEX), "sex", "Total")]
        self.assertEqual(self.found(rows), {("sex", "Total"): "named"})
        rows = [{**r, "n": round(r["n"] * 1.3) if r["sex"] == "Total" else r["n"]} for r in add(cells(YEARS, TOWNS, SEX), "sex", "Total")]
        self.assertEqual(self.found(rows), {("sex", "Total"): "unproved"})
        code, out, _ = self.run_it(rows)
        self.assertEqual(code, 0)
        self.assertIn("?      sex = Total", out)
        self.assertIn("no level is proved", out)

    def test_names_that_only_sound_like_a_total(self):
        rows = [{**r, "n": 60} if r["town"] in ("All Saints", "Total Coliform") else r for r in cells(YEARS, ("town", ["Ash", "All Saints", "Total Coliform", "Dell"]), low=900)]
        self.assertEqual(self.found(rows), {})

    def test_one_row_at_the_foot_of_a_table_with_many_amounts(self):
        rnd = random.Random(3)
        rows = [{"school": s, "boys": rnd.randrange(100, 900), "girls": rnd.randrange(100, 900), "staff": rnd.randrange(10, 90)} for s in "ABCDEFGH"]
        rows.append({"school": "Woodshire", **{c: sum(r[c] for r in rows) for c in ("boys", "girls", "staff")}})
        self.assertEqual(self.found(rows), {("school", "Woodshire"): "whole"})

    def test_foot_of_a_pivot_table_whose_label_stands_in_another_column(self):
        rnd = random.Random(5)
        rows = [{"region": g, "county": c, **{k: rnd.randrange(100, 900) for k in ("hives", "visits", "ill")}} for g, c in zip(["North", "", "", "South", ""], "ABCAD")]
        rows.append({"region": "Everything", "county": "", **{k: sum(r[k] for r in rows) for k in ("hives", "visits", "ill")}})
        f = dw.total_rows(rows)["found"]
        self.assertEqual([(x["column"], x["level"], x["kind"]) for x in f], [("(row)", "Everything (row 6)", "whole")])
        s, once = dw.without_totals(rows, f, "hives")
        self.assertAlmostEqual(s / once, 2)

    def test_ages_and_their_total_are_levels(self):
        rows = [{"year": y, "age": a, "n": n} for (y, a), n in zip(product([1, 2, 3], range(30)), random.Random(4).sample(range(100, 9000), 90))]
        rows += [{"year": y, "age": "Total", "n": sum(r["n"] for r in rows if r["year"] == y)} for y in (1, 2, 3)]
        self.assertEqual(self.found(rows), {("age", "Total"): "whole"})

    def test_one_salary_that_is_twice_another(self):
        rows = [{"post": p, "low": a, "high": b} for p, a, b in (("A", 118000, 122000), ("B", 59000, 61000), ("C", 59000, 61000), ("D", 40100, 47500), ("E", 33000, 39100))]
        self.assertEqual(self.found(rows), {})

    def test_more_than_six_amounts(self):
        rnd = random.Random(8)
        rows = [{"school": s, **{f"grade {g}": rnd.randrange(20, 90) for g in range(9)}} for s in "ABCDEFGH"]
        r = dw.total_rows(rows)
        self.assertEqual((len(r["values"]), r["key"]), (6, ["school"]))

    def test_rates_beside_the_counts_do_not_hide_it(self):
        rows = [{**r, "rate": round(r["n"] / 7919, 4) if r["town"] != "Woodshire" else 0.31} for r in add(cells(YEARS, TOWNS, SEX), "town", "Woodshire")]
        f = dw.total_rows(rows)["found"]
        self.assertEqual([(x["level"], x["values"]) for x in f], [("Woodshire", ["n"])])

    def test_name_beside_the_code_is_left_out_of_the_key(self):
        rows = [{**r, "town name": r["town"] + " upon the water"} for r in add(cells(YEARS, TOWNS), "town", "W")]
        r = dw.total_rows(rows)
        self.assertEqual(r["key"], ["year", "town"])
        self.assertEqual(len(r["found"]), 1)

    def test_numbers_that_name_a_thing_are_not_amounts(self):
        for name in ("DISTRICT_NUMBER", "School Number", "ORG_NBR", "zip", "schoolId"):
            self.assertTrue(dw.NO_AMOUNT.search(name), name)
        for name in ("total_number", "number", "Number of Deaths", "cases"):
            self.assertFalse(dw.NO_AMOUNT.search(name), name)

    def test_words_and_blanks_among_the_numbers(self):
        rows = add(cells(YEARS, TOWNS, SEX), "town", "Woodshire")
        rows[3]["n"], rows[7]["n"] = "", "nan"
        self.assertEqual(self.found(rows), {("town", "Woodshire"): "whole"})

    def test_amounts_below_zero(self):
        code, out, _ = self.run_it([{**r, "n": -r["n"]} for r in add(cells(YEARS, TOWNS), "town", "Woodshire")])
        self.assertEqual(code, 1)
        self.assertIn(", 2 times the -", out)

    def test_choice_of_columns(self):
        rows = [{**r, "store id": i} for i, r in enumerate(add(cells(YEARS, TOWNS), "town", "Woodshire"))]
        self.assertEqual(dw.total_rows(rows)["values"], ["n"])
        self.assertEqual(self.found(rows, values=["n"], by=["town", "year"]), {("town", "Woodshire"): "whole"})
        self.assertEqual(self.run_it(rows, "--value", "n", "--by", "n")[0], 2)

    def test_json_and_show(self):
        rows = add(add(cells(YEARS, TOWNS, SEX), "town", "Woodshire"), "sex", "T")
        code, out, _ = self.run_it(rows, "--json")
        r = json.loads(out)
        self.assertEqual((code, len(r["found"]), round(r["sums"]["n"]["times"], 6)), (1, 2, 4))
        self.assertIn("and 1 more", self.run_it(rows, "--show", "1")[1])

    def test_profile_warns(self):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "t.json"
            for rows, warned in ((add(cells(YEARS, TOWNS, SEX), "town", "Woodshire"), True), (cells(YEARS, TOWNS, SEX), False)):
                f.write_text(json.dumps(rows), encoding="utf-8")
                out = io.StringIO()
                with redirect_stdout(out):
                    dw.main(["profile", str(f)])
                self.assertEqual("town = Woodshire holds the sum of other rows" in out.getvalue(), warned)

    def test_two_records_whose_numbers_begin_alike(self):
        rows = [{"case": c, "area": a, "size": a * 7} for i in range(12) for c, a in ((f"{i}-05-BZ", 4001 + i), (f"{i}-05-BZII", 4001 + i))]
        self.assertEqual(self.found(rows), {})

    def test_number_of_a_thing_repeated_on_its_rows(self):
        rnd = random.Random(3)
        rows = [{"service": f"s{i % 6}", "clinic": rnd.choice("ABC"), "day": str(d), "item": 870000 + 1013 * (i % 6), "n": rnd.randrange(50, 900)} for d in range(20) for i in range(6)]
        self.assertEqual(dw.total_rows(rows)["values"], ["n"])

    def test_total_in_half_of_the_places_by_small_numbers(self):
        rows = [{"kind": str(i), "clinic": c, "n": n} for i in range(12) for c, n in (("A", 3 + i % 4), ("B", 20 + i), ("C", 23 + i + i % 4 + i % 2 * 5))]
        self.assertEqual(self.found(rows), {})

    def test_company_named_like_a_total(self):
        rows = [{"state": f"s{i}", "firm": f, "n": n} for i in range(20) for f, n in ((f"x{i}", 510 + i), (f"y{i}", 490 - 2 * i), (f"z{i}", 30))]
        rows += [{"state": "s0", "firm": "World Trading", "n": 1030}]
        self.assertNotEqual(self.found(rows).get(("firm", "World Trading")), "named")

    def test_codes_of_the_statistical_exchange_format(self):
        rows = add(cells(YEARS, TOWNS, ("ACTIVITY", ["A", "B", "C"])), "ACTIVITY", "_T")
        for r in rows:
            r.update(UNIT_MULT=3 if r["year"] == "2019" else 6, DECIMALS=2)
        r = dw.total_rows(rows)
        self.assertEqual((r["values"], [f["level"] for f in r["found"]]), (["n"], ["_T"]))
        self.assertTrue(dw.TOTAL_NAME.match("_T"))

    def test_sum_says_when_unproved_rows_are_in_it(self):
        rows = add(cells(YEARS, TOWNS, SEX), "sex", "Both sexes")
        rows += [{"year": y, "town": "All of them", "sex": s, "n": n} for y in YEARS[1] for s, n in (("F", 14001), ("M", 16001), ("Both sexes", 30002))]
        self.assertIn("marked ? are still in it", self.run_it(rows)[1])

    def test_round_prices_and_time_stamps_prove_nothing(self):
        prices = [200000, 300000, 500000, 150000, 350000, 250000, 600000, 100000, 450000, 87250]
        rows = [{"year": str(y), "project": f"p{y}{i}", "price": prices[(i * y) % 10], "stamp": 1479173964274 + 5003 * (i + y)} for y in range(1, 9) for i in range(9)]
        r = dw.total_rows(rows)
        self.assertEqual((r["values"], r["found"]), (["price"], []))

    def test_month_that_was_loaded_twice(self):
        rows = [r for r in cells(TOWNS, ("month", ["Sep", "Oct", "Nov"])) for _ in range(2 if r["month"] == "Oct" else 1)]
        for r in rows:
            r["n"] = 1013 * (1, 3, 7, 13, 29)[TOWNS[1].index(r["town"])] + {"Sep": -1, "Oct": 0, "Nov": 1}[r["month"]]
        self.assertEqual(self.found(rows, by=["town", "month"]), {})

    def test_name_with_total_beside_equal_numbers(self):
        rows = [{"case": f"c{i}", "owner": o, "size": 1037 * (1 + i)} for i in range(9) for o in (f"a{i}", f"b{i}", "Total Spine LLC")]
        self.assertEqual(self.found(rows).get(("owner", "Total Spine LLC")), None)

    def test_wrong_input(self):
        rows = cells(YEARS, TOWNS)
        for more in (["--value", "town"], ["--value", "x"], ["--by", "x"], ["--show", "-1"]):
            self.assertEqual(self.run_it(rows, *more)[0], 2, more)
        self.assertEqual(self.run_it(None, raw="")[0], 2)
        self.assertEqual(self.run_it(None, raw="a,b\n")[0], 2)
        self.assertEqual(self.run_it(None, raw="a,b\nx,y\nz,w\n")[0], 2)
        self.assertEqual(self.run_it(None, raw="n\n1\n2\n")[0], 2)


if __name__ == "__main__":
    unittest.main()
