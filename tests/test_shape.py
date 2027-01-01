"""corr --shape and corr --to: curves that turn and categories, which Pearson and Spearman do not see."""
import contextlib
import csv
import io
import json
import math
import random
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills" / "datawright" / "scripts"))
import dw  # noqa: E402


def table(n=400, seed=1):
    g = random.Random(seed)
    rows = []
    for i in range(n):
        x, kind = g.gauss(0, 1), g.choice("ABCDE")
        rows.append({"id": str(1000 + i), "x": f"{x:.3f}", "u": f"{x * x + g.gauss(0, .5):.3f}", "line": f"{2 * x + g.gauss(0, .5):.3f}", "kind": kind,
                     "cost": f"{'ABCDE'.index(kind) % 3 * 2 + g.gauss(0, 1):.3f}", "twin": kind.lower() if g.random() < .8 else "z",
                     "noise": f"{g.gauss(0, 1):.3f}", "name": f"n{i % 173}", "same": "1"})
    return rows


def names(r):
    return {frozenset((t["a"], t["b"])): t for t in r["found"]}


class Shape(unittest.TestCase):
    def test_finds_what_corr_does_not_show(self):
        rows = table()
        r = dw.shape(rows)
        got = names(r)
        self.assertEqual(set(got), {frozenset(p) for p in (("x", "u"), ("u", "line"), ("kind", "cost"), ("kind", "twin"), ("twin", "cost"))})
        curve, cost, twin = got[frozenset(("x", "u"))], got[frozenset(("kind", "cost"))], got[frozenset(("kind", "twin"))]
        self.assertEqual((curve["kind"], curve["x"], curve["y"], curve["in_order"]), ("curve", "x", "u", False))
        self.assertGreater(curve["size"], 0.5)
        self.assertLess(curve["line"] ** 2, 0.05)
        self.assertEqual((cost["kind"], cost["x"], cost["y"]), ("category and number", "kind", "cost"))
        self.assertEqual(twin["kind"], "two categories")
        self.assertEqual(r["left_out"], {"id": "a row number or id", "name": "a name or text", "same": "one value"})
        self.assertNotIn("u", {c for p in dw.corr(rows)["high"] for c in (p["a"], p["b"])})
        self.assertIsNone(r["nothing"])

    def test_sizes_by_hand(self):
        rows = [{"a": "p" if i < 50 else "q", "b": "r" if i < 50 else "s", "v": float(i)} for i in range(100)]
        r = names(dw.shape(rows, ["a", "b"]))[frozenset("ab")]
        self.assertAlmostEqual(r["bits"], 1.0)                              # one yes or no fully known
        self.assertAlmostEqual(r["size"], 1.0)
        v = [float(i * 37 % 100) for i in range(100)]                       # not in order
        r = names(dw.shape([{"a": "p" if x < 50 else "q", "v": x + .5} for x in v]))[frozenset("av")]
        mse = 2 * sum((x - 24.5) ** 2 for x in range(50)) / 98              # omega squared of two halves
        between, total = 100 * 25 ** 2, sum((x - 49.5) ** 2 for x in range(100))
        self.assertAlmostEqual(r["size"], (between - mse) / (total + mse))

    def test_unrelated_columns_are_left_alone(self):
        g = random.Random(5)
        hits = 0
        for n in (60, 150, 800):
            for _ in range(40):
                hits += bool(dw.shape([{"a": g.gauss(0, 1), "b": math.exp(2 * g.gauss(0, 1)), "c": g.choice("abcd"), "d": float(int(g.expovariate(.1)))} for _ in range(n)])["found"])
        self.assertLessEqual(hits, 3, "of 120 tables")

    def test_to_ranks_every_column(self):
        r = dw.shape(table(), to="u")
        self.assertEqual([t["a"] if t["b"] == "u" else t["b"] for t in r["found"]], ["x", "line"])
        self.assertEqual(r["nothing"], ["kind", "cost", "twin", "noise"])
        r = dw.shape(table(), to="line")
        best = r["found"][0]
        self.assertFalse(best["curve"], "a straight line counts with --to")
        self.assertAlmostEqual(best["size"], best["line"] ** 2)
        self.assertEqual(dw.shape(table(), to="kind")["found"][0]["size"] > .4, True)
        self.assertEqual({t["y"] for t in dw.shape(table(), ["x"], to="u")["found"]}, {"u"}, "--to joins the list of --cols")
        for c, why in (("name", "a name"), ("same", "one value")):
            with self.assertRaisesRegex(ValueError, why):
                dw.shape(table(), to=c)

    def test_row_numbers_and_ids(self):
        run = [float(i) for i in range(100)]
        far = [v * 977 for v in run]
        self.assertTrue(dw.is_row_id("stop", run))
        for name in ("OBJECTID", "parcel_id", "tripID", "id", "Port No", "FIPS code"):
            self.assertTrue(dw.is_row_id(name, far), name)
        for name in ("paid", "price", "people", "grid", "AVID_COUNT"):
            self.assertFalse(dw.is_row_id(name, far), name)
        self.assertFalse(dw.is_row_id("id", far + far[:1]), "a value twice")
        self.assertFalse(dw.is_row_id("id", [v + .5 for v in run]))

    def test_rows_in_order_are_marked(self):
        g, found, mixed = random.Random(8), [], []
        for _ in range(8):
            a, b, rows = 0.0, 0.0, []
            for _ in range(600):
                a, b = a + g.gauss(0, 1), b + g.gauss(0, 1)
                rows.append({"a": a, "b": b, "c": g.gauss(0, 1)})
            found += dw.shape(rows)["found"]
            g.shuffle(rows)
            mixed += dw.shape(rows)["found"]
        self.assertTrue(found and all(t["in_order"] for t in found), "two walks that know nothing of each other")
        self.assertFalse(any(t["in_order"] for t in mixed))

    def test_chance_and_size_of_a_weak_pair_by_hand(self):
        rows = [{"a": a, "b": b} for a, b, k in (("p", "r", 35), ("p", "s", 15), ("q", "r", 15), ("q", "s", 35)) for _ in range(k)]
        r = names(dw.shape(rows))[frozenset("ab")]
        x2 = 4 * 10 ** 2 / 25                                               # G is 16.46, the smaller one counts
        self.assertAlmostEqual(r["p"], math.erfc(math.sqrt(x2 / 2)))        # chi-square with one degree of freedom
        self.assertAlmostEqual(r["size"], math.sqrt((0.16 - 1 / 99) / (1 - 1 / 99)))

    def test_what_counts_as_a_category(self):
        g = random.Random(3)
        rows = [{"many": f"m{i % 60}", "thin": f"t{i % 50}" if i < 200 else "", "rare": f"r{i}" if i < 9 else "ab"[i % 2],
                 "stars": str(g.randint(1, 5)), "v": g.gauss(0, 1), "half": g.gauss(0, 1) if i < 40 or i >= 580 else ""} for i in range(600)]
        for r in rows:
            r["v2"] = r["v"] + float(r["stars"])
        r = dw.shape(rows)
        self.assertEqual(r["left_out"], {"many": "a name or text", "thin": "a name or text"})
        self.assertEqual(names(r)[frozenset(("stars", "v2"))]["kind"], "category and number")
        self.assertEqual(names(dw.shape(rows, to="stars"))[frozenset(("stars", "v2"))]["kind"], "curve", "with --to five steps are a number")
        few = [{"a": g.gauss(0, 1) if i < 100 else "", "b": g.gauss(0, 1) if i >= 50 else ""} for i in range(150)]
        self.assertEqual(dw.shape(few)["tested"], 0, "only 50 rows have both")

    def test_to_is_about_that_column(self):
        size = {to: dw.shape(table(), ["x", "u"], to=to)["found"][0]["size"] for to in "xu"}
        self.assertTrue(size["x"] < 0.05 < 0.5 < size["u"], "x sets u, but u does not say which x")
        rows = [{"step": i, "v": i + random.Random(i).gauss(0, 50)} for i in range(300)]
        self.assertEqual(len(dw.shape(rows, to="step")["found"]), 1, "a running number may be asked for by name")
        g = random.Random(4)
        weak = [{"a": a, "b": .3 * a + g.gauss(0, 1)} for a in (g.gauss(0, 1) for _ in range(2000))]
        self.assertEqual((len(dw.shape(weak)["found"]), len(dw.shape(weak, to="b")["found"])), (0, 1))

    def test_sure_but_small_is_left_out(self):
        g, rows = random.Random(7), []
        for _ in range(3000):
            k = g.choice("ABC")
            rows.append({"k": k, "twin": k if g.random() < .12 else g.choice("ABC"), "v": g.gauss(0, 1) + .25 * "ABC".index(k)})
        r = dw.shape(rows)
        self.assertEqual(r["found"], [])
        self.assertEqual(len(dw.shape(rows, to="k")["found"]), 2, "they are there")

    def test_to_with_many_unrelated_columns(self):
        g = random.Random(6)
        hits = sum(len(dw.shape([{f"c{k}": g.gauss(0, 1) for k in range(21)} for _ in range(100)], to="c0")["found"]) for _ in range(10))
        self.assertLessEqual(hits, 2, "of 200 columns")

    def test_one_column_in_order_is_no_warning(self):
        g, a, rows = random.Random(9), 0.0, []
        for _ in range(600):
            a = .9 * a + g.gauss(0, 1)
            rows.append({"a": a, "b": a + g.gauss(0, 3)})
        self.assertEqual([t["in_order"] for t in dw.shape(rows, to="b")["found"]], [False])

    def test_many_small_classes_are_no_find(self):
        g, hits = random.Random(11), 0
        for _ in range(60):     # G alone called 25 of 60 such tables related
            rows = [dict({f"a{j}": f"x{g.randrange(40)}" for j in range(10)}, y=g.random()) for _ in range(400)]
            hits += bool(dw.shape(rows, to="y")["found"])
        self.assertLessEqual(hits, 8)

    def test_category_in_blocks_is_marked(self):
        g, x, rows = random.Random(4), 0.0, []
        for i in range(500):
            x += g.gauss(0, 1)
            rows.append({"state": "ABCDEFGH"[i * 8 // 500], "walk": round(x, 3)})
        self.assertEqual([t["in_order"] for t in dw.shape(rows)["found"]], [True])
        g.shuffle(rows)
        self.assertEqual([t["in_order"] for t in dw.shape(rows)["found"]], [False])
        one = [{"c": "a" if i % 50 else "b", "y": i + g.random()} for i in range(500)]
        self.assertFalse(any(t["in_order"] for t in dw.shape(one)["found"]), "one big class is no block")

    def test_huge_values(self):
        rows = [{"a": 1e308 * (-1) ** i, "b": i % 7 * (-1) ** i, "c": 1e200 * (i % 7)} for i in range(200)]
        self.assertTrue(dw.shape(rows)["tested"])
        self.assertAlmostEqual(dw.pearson([1e308, -1e308, 1e308], [1, -1, 1]), 1.0)
        self.assertAlmostEqual(dw.pearson([1e200, 2e200, 3e200], [3, 2, 1]), -1.0)

    def test_to_a_category_names_the_other_column(self):
        g = random.Random(2)
        for turn in (1, -1):
            rows = [dict([("x", i % 2 + g.gauss(0, .3)), ("k", "pq"[i % 2]), ("k2", "uv"[i % 2])][::turn]) for i in range(200)]
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                dw.print_shape(dw.shape(rows, to="k"), "k", 10)
            lines = out.getvalue().splitlines()
            self.assertEqual({ln.split(":")[0].strip() for ln in lines if ", n 200" in ln}, {"x", "k2"})
            self.assertIn("how far each goes with k", out.getvalue())

    def test_odd_input(self):
        self.assertEqual(dw.shape([])["found"], [])
        self.assertEqual(dw.shape(table(59))["tested"], 0)
        self.assertEqual(dw.shape(table(59))["left_out"]["x"], "too few values")
        rows = table(100)
        for i, r in enumerate(rows):
            r.update(x="" if i % 2 else r["x"], u=r["u"] if i % 2 else "", cost="inf" if i == 0 else r["cost"], noise=None)
        r = dw.shape(rows)
        self.assertNotIn(frozenset(("x", "u")), names(r), "no row has both")
        self.assertEqual(r["left_out"]["noise"], "too few values")
        json.dumps(r, allow_nan=False)

    def test_many_rows_are_sampled(self):
        rows = table(6000)
        r = dw.shape(rows, ["x", "u"])
        self.assertEqual((r["rows"], r["used"], r["found"][0]["n"]), (6000, 5000, 5000))
        self.assertEqual(r, dw.shape(rows, ["x", "u"]))
        self.assertNotEqual(r, dw.shape(rows, ["x", "u"], seed=1))

    def test_command(self):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d, "t.csv")
            with f.open("w", newline="", encoding="utf-8") as h:
                w = csv.DictWriter(h, list(table(1)[0]))
                w.writeheader()
                w.writerows(table())

            def run(*args):
                out, err = io.StringIO(), io.StringIO()
                with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                    code = dw.main(["corr", str(f), *args])
                return code, out.getvalue() + err.getvalue()
            code, text = run("--shape")
            self.assertEqual(code, 1)
            for part in ("7 columns, 21 pairs tested: 5 go together", "x -> u: ", ", a line 2%", "Cramer's V", "id (a row number or id)", 'dw.py bins FILE --x "x" --y "u"'):
                self.assertIn(part, text)
            self.assertNotIn("drift down", text)
            self.assertIn("and 1 more (--show N)", run("--shape", "--show", "1")[1])
            code, text = run("--to", "u")
            self.assertEqual(code, 1)
            self.assertIn("2 say something about u", text)
            self.assertIn("nothing found for: kind, cost, twin, noise", text)
            self.assertEqual(run("--shape", "--cols", "x,noise")[0], 0)
            self.assertEqual(json.loads(run("--to", "u", "--json")[1])["found"][0]["kind"], "curve")
            for bad in (("--to", "nope"), ("--shape", "--cols", "x,nope"), ("--to", "u", "--show", "0"), ("--to", "same")):
                self.assertEqual(run(*bad)[0], 2, bad)


if __name__ == "__main__":
    unittest.main()
