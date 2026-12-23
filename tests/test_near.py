# harvestwright: ishandutta2007-vishnu https://github.com/ishandutta2007/Vishnu tier - 2026-12-23
"""`dw.py near`: spellings that may name one thing, and how normalize applies the ones a person confirmed."""
import contextlib
import io
import itertools
import json
import math
import random
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills" / "datawright" / "scripts"))
import dw  # noqa: E402

FIRMS = ["Meridian Holdings Ltd"] * 3 + ["Meridian Holdings Limited", "MERIDIAN HOLDINGS, LTD.", "Crescent Shipping LLC",
                                         "Cresent Shipping LLC", "Harbour Trust LLC", "Caf\u00e9 Nord Ltd", "Cafe Nord Ltd", "Ural Mining Corp"]


def pairs(names, **kw):
    return {(p["from"], p["to"]) for p in dw.near([{"n": n} for n in names], ["n"], **kw)["pairs"]}


class NearTests(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)

    def path(self, name, rows=None):
        p = Path(self.dir.name, name)
        if rows is not None:
            dw.write_rows(str(p), rows)
        return str(p)

    def run_dw(self, *args):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            return dw.main(list(args)), out.getvalue(), err.getvalue()

    def test_finds_variants_and_leaves_shared_legal_forms_alone(self):
        got = pairs(FIRMS)
        self.assertIn(("Meridian Holdings Limited", "Meridian Holdings Ltd"), got)
        self.assertIn(("MERIDIAN HOLDINGS, LTD.", "Meridian Holdings Ltd"), got)
        self.assertIn(("Cresent Shipping LLC", "Crescent Shipping LLC"), got)
        self.assertEqual({frozenset(p) for p in got if "Nord" in p[0]}, {frozenset(("Caf\u00e9 Nord Ltd", "Cafe Nord Ltd"))})
        self.assertFalse([p for p in got if "Harbour" in p[0] + p[1] or "Ural" in p[0] + p[1]])

    def test_same_pairs_as_comparing_everything(self):
        rng, words = random.Random(7), ["north", "stone", "school", "group", "ltd", "amber", "ridge", "nora", "lake"]
        names = sorted({" ".join(rng.sample(words, 3)) + rng.choice(["", "s", " 2"]) for _ in range(150)})
        r = dw.near([{"n": n} for n in names], ["n"], 0.5)
        bags = [dw.Counter(w[i:i + 4] for w in (f" {x} " for x in n.split()) for i in range(max(1, len(w) - 3))) for n in names]
        held = dw.Counter(g for b in bags for g in b)
        vecs = [{g: (1 + math.log(c)) * math.log(1 + len(names) / held[g]) for g, c in b.items()} for b in bags]
        size = [math.sqrt(sum(x * x for x in v.values())) for v in vecs]
        close = sum(sum(x * v.get(g, 0) for g, x in u.items()) / (s * t) >= 0.5
                    for (u, s), (v, t) in itertools.combinations(list(zip(vecs, size)), 2))
        self.assertGreater(close, 100)
        self.assertEqual(len(r["pairs"]) + r["implied"], close)

    def test_a_pair_that_follows_from_closer_ones_is_counted_not_listed(self):
        names = [f"Koninklijke Philips Electronics{s}" for s in ("", " NV", " N.V.", " B.V.", " NV.", ", N.V")]
        r = dw.near([{"n": n} for n in names], ["n"], 0.5)
        self.assertEqual((len(r["pairs"]), r["implied"]), (5, 10))

    def test_several_columns_and_empty_cells(self):
        rows = [{"n": "Palm", "a": "837 Second Ave"}, {"n": "The Palm", "a": "837 Second Ave."}, {"n": "Palm", "a": "9001 Santa Monica Blvd"},
                {"n": "", "a": None}, {"n": "--", "a": ""}]
        r = dw.near(rows, ["n", "a"])
        self.assertEqual([(p["from"], p["to"], p["line_from"]) for p in r["pairs"]], [("The Palm | 837 Second Ave.", "Palm | 837 Second Ave", 3)])
        self.assertEqual(r["spellings"], 3)
        self.assertEqual(dw.near([], ["n"])["pairs"], [])

    def test_the_example_in_the_skill_works_on_a_list_that_short(self):
        got = pairs(["Meridian Holdings Ltd", "MERIDIAN HOLDINGS, Limited", "Meridain Holdings Ltd"], least=0.3)
        self.assertEqual(len(got), 2)

    def test_only_confirmed_pairs_are_applied_and_chains_end_on_one_spelling(self):
        f, p, o, m = self.path("a.csv", [{"id": i, "n": n} for i, n in enumerate(FIRMS)]), self.path("p.csv"), self.path("o.csv"), self.path("m.csv")
        self.assertEqual(self.run_dw("near", f, "--cols", "n", "--out", p)[0], 1)
        code, _, err = self.run_dw("normalize", f, "--cols", "n", "--map", p, "--out", o)
        self.assertEqual(code, 0, "nothing confirmed, nothing changed")
        self.assertIn("0 spellings to change", err)
        found = dw.load(p)
        for r in found:
            r["ok"] = "Yes" if "eridian" in r["from"].lower() else "no" if "Cres" in r["from"] else ""
        dw.write_rows(p, found)
        self.assertEqual(self.run_dw("normalize", f, "--cols", "n", "--map", p, "--out", o, "--map-out", m)[0], 1)
        self.assertEqual([r["n"] for r in dw.load(o)], ["Meridian Holdings Ltd"] * 5 + FIRMS[5:])
        later = self.path("later.csv", [{"id": 1, "n": "MERIDIAN HOLDINGS LIMITED"}, {"id": 2, "n": "Ural Mining Corp"}])
        self.run_dw("normalize", later, "--cols", "n", "--map", m, "--out", o)
        self.assertEqual([r["n"] for r in dw.load(o)], ["Meridian Holdings Ltd", "Ural Mining Corp"])

    def test_confirmed_prefers_the_name_nothing_moves_away_from(self):
        def row(a, b, ok="yes", ra=1, rb=1):
            return {"column": "n", "from": a, "to": b, "rows_from": ra, "rows_to": rb, "ok": ok}
        got = dw.confirmed([row("a", "b"), row("b", "c", rb=2), row("d", "c", "no"), row("x", "My Own Name", ra=9)])
        self.assertEqual({(m["from"], m["to"]) for m in got}, {("a", "c"), ("b", "c"), ("x", "My Own Name")})
        loop = dw.confirmed([row("a", "b", ra=5), row("b", "a", rb=5)])
        self.assertEqual([(m["from"], m["to"]) for m in loop], [("b", "a")])

    def test_cli_input_errors_and_empty_result(self):
        f, p, o = self.path("a.csv", [{"n": "alpha", "b": "x"}, {"n": "omega", "b": "y"}]), self.path("p.csv"), self.path("o.csv")
        for bad in ("0", "-1", "nan", "1.5"):
            self.assertEqual(self.run_dw("near", f, "--cols", "n", "--min", bad)[0], 2, bad)
        self.assertEqual(self.run_dw("near", f, "--cols", "zz")[0], 2)
        self.assertEqual(self.run_dw("near", f, "--cols", ",")[0], 2)
        self.assertEqual(self.run_dw("near", f, "--cols", "n", "--show", "-3")[0], 2)
        self.assertEqual(self.run_dw("near", f, "--cols", "n", "--out", p)[0], 0)
        code, _, err = self.run_dw("normalize", f, "--cols", "n", "--map", p, "--out", o)
        self.assertEqual((code, err), (0, f"{p}: 0 pairs, 0 spellings to change by its yes rows\n"))
        dw.write_rows(p, [{"column": "n,b", "from": "alpha | x", "to": "omega | y", "ok": "yes"}])
        code, _, err = self.run_dw("normalize", f, "--cols", "n", "--map", p, "--out", o)
        self.assertEqual(code, 2)
        self.assertIn("not one of --cols", err)
        self.assertEqual(json.loads(self.run_dw("near", f, "--cols", "n", "--json")[1])["pairs"], [])


if __name__ == "__main__":
    unittest.main()
