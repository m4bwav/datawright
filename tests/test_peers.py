# harvestwright: synvia-corp-awesome-ai-video-models https://github.com/synvia-corp/Awesome-AI-Video-Models tier - 2026-12-23
"""dw.py peers: the source that writes its numbers in another unit. All prices are made up."""
import contextlib
import io
import json
import random
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills" / "datawright" / "scripts"))
import dw  # noqa: E402


def shop_rows(factors, items=6, seed=1, noise=0.1):
    """Every shop sells every item within 10% of its price, times the shop's factor."""
    rng = random.Random(seed)
    return [{"item": f"i{i}", "shop": s, "price": round((i + 1) * 3 * rng.uniform(1 - noise, 1 + noise) * f, 6)}
            for i in range(items) for s, f in factors.items()]


def named(rows, **kw):
    return {n["source"]: n for n in dw.peers(rows, ["item"], "shop", "price", **kw)["named"]}


def run(rows, *extra):
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / "f.json"
        p.write_text(json.dumps(rows), encoding="utf-8")
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = dw.main(["peers", str(p), "--by", "item", "--source", "shop", "--value", "price", *extra])
        return code, out.getvalue(), err.getvalue()


class PeersTests(unittest.TestCase):
    def test_a_slipped_decimal_is_named_with_its_factor(self):
        got = named(shop_rows({"a": 1, "b": 1, "c": 10, "d": 1}))
        self.assertEqual(["c"], list(got))
        self.assertAlmostEqual(10, got["c"]["factor"], delta=1.5)
        self.assertEqual((6, True, []), (got["c"]["groups"], got["c"]["majority"], got["c"]["or"]))

    def test_the_factor_is_against_the_middle_of_the_others(self):
        """A dear shop does not pull it, exactly --far counts, repeats of a row weigh in by their middle one."""
        rows = shop_rows({"a": 1, "b": 1, "dear": 4.5, "c": 10}, noise=0)
        self.assertAlmostEqual(10, named(rows)["c"]["factor"])
        self.assertEqual(["c"], list(named(shop_rows({"a": 1, "b": 1, "c": 5}, noise=0))))
        again = [dict(r, price=r["price"] * x) for r in rows if r["shop"] == "c" for x in (1, 0.1)]
        self.assertAlmostEqual(10, named(rows + again)["c"]["factor"])

    def test_the_example_is_a_group_with_the_middle_factor(self):
        rows = [{"item": i, "shop": s, "price": p} for i, x in (("i0", 20), ("i1", 10), ("i2", 6)) for s, p in (("a", 1), ("b", 1), ("c", x))]
        self.assertEqual(["i1"], named(rows)["c"]["example"])

    def test_a_dear_shop_is_not_a_unit_unless_asked(self):
        rows = shop_rows({"a": 1, "b": 1, "dear": 3.5, "d": 1})
        self.assertEqual({}, named(rows))
        self.assertEqual(["dear"], list(named(rows, far=3)))

    def test_several_bad_sources_and_no_good_one_blamed(self):
        """Beside a price a thousand times too high the honest shop of a three-shop item looks 30 times too low."""
        self.assertEqual({"cents", "milli"}, set(named(shop_rows({"a": 1, "b": 1, "c": 1, "cents": 100, "milli": 0.001}))))
        self.assertEqual({"x"}, set(named(shop_rows({"a": 1, "b": 1, "x": 1000}))))

    def test_two_that_only_disagree_with_each_other_are_named_together(self):
        rows = shop_rows({"a": 1, "b": 10}) + [dict(r, item="z" + r["item"]) for r in shop_rows({"y": 1, "z": 1, "w": 1})]
        got = named(rows)
        self.assertEqual({"a", "b"}, set(got))
        self.assertEqual((["b"], ["a"]), (got["a"]["or"], got["b"]["or"]))
        self.assertIn("or b off instead, no majority says which", run(rows)[1])

    def test_two_separate_pairs_are_not_mixed_up(self):
        one, two = shop_rows({"a": 1, "d": 10}, noise=0), shop_rows({"b": 10, "c": 1}, noise=0)
        got = named(one + [dict(r, item="z" + r["item"]) for r in two])
        self.assertEqual({"a": ["d"], "d": ["a"], "b": ["c"], "c": ["b"]}, {s: n["or"] for s, n in got.items()})

    def test_a_tie_among_faulty_sources_is_no_doubt_where_the_others_agree(self):
        for faulty in ({"x": 10, "y": 10}, {"x": 100, "y": 0.01}):
            got = named(shop_rows({"a": 1, "b": 1, "c": 1, **faulty}, items=4, noise=0))
            self.assertEqual({"x": (True, []), "y": (True, [])}, {s: (n["majority"], n["or"]) for s, n in got.items()})

    def test_without_a_majority_the_finding_says_so(self):
        for noise in (0, 0.1):
            got = named(shop_rows({"a": 1, "b": 1, "x": 100, "y": 100}, noise=noise))
            self.assertEqual(2, len(got))
            self.assertEqual([False, False], [n["majority"] for n in got.values()])
        self.assertIn("the others do not agree either", run(shop_rows({"a": 1, "x": 100, "y": 0.001}))[1])

    def test_one_wrong_row_and_a_source_with_few_groups_are_not_judged(self):
        rows = shop_rows({"a": 1, "b": 1, "c": 1})
        rows[0]["price"] *= 10
        self.assertEqual({}, named(rows))
        few = shop_rows({"a": 1, "b": 1, "c": 1}) + [{"item": f"i{i}", "shop": "new", "price": 5000} for i in range(2)]
        r = dw.peers(few, ["item"], "shop", "price")
        self.assertEqual(([], ["new"]), (r["named"], r["thin"]))
        self.assertEqual(["new"], list(named(few, min_groups=2)))

    def test_the_order_of_the_rows_does_not_matter(self):
        rows = shop_rows({"a": 1, "b": 10, "c": 1, "d": 0.01})
        want = dw.peers(rows, ["item"], "shop", "price")
        random.Random(3).shuffle(rows)
        self.assertEqual(want, dw.peers(rows, ["item"], "shop", "price"))

    def test_rows_without_a_usable_number_are_counted(self):
        rows = shop_rows({"a": 1, "b": 1, "c": 10})
        odd = [{"item": "i0", "shop": "a", "price": v} for v in (0, -3, None, "", "nan", "inf", "n/a", True)]
        r = dw.peers(rows + odd + [{"item": None, "shop": "a", "price": 1}, {"item": "i0", "shop": "", "price": 1}], ["item"], "shop", "price")
        self.assertEqual((10, ["c"]), (r["skipped"], [n["source"] for n in r["named"]]))
        euro = rows + [dict(r, shop="euro", price="€30.00") for r in rows[:6]]
        r = dw.peers(euro, ["item"], "shop", "price")
        self.assertEqual((["euro"], ["euro"], 4), (r["thin"], r["unread"], r["sources"]))
        self.assertIn("no usable price at all from 1: euro", run(euro)[1])

    def test_exit_codes_and_json(self):
        good, bad = shop_rows({"a": 1, "b": 1, "c": 1}), shop_rows({"a": 1, "b": 1, "c": 10})
        self.assertEqual(0, run(good)[0])
        code, out, _ = run(bad)
        self.assertEqual(1, code)
        self.assertRegex(out, r"c: x\d+(\.\d+)? the others over 6 groups")
        code, out, _ = run(bad, "--json")
        self.assertEqual((1, "c"), (code, json.loads(out)["named"][0]["source"]))

    def test_wrong_input_stops_with_a_reason(self):
        good = shop_rows({"a": 1, "b": 1})
        for extra, word in ((["--far", "1"], "--far"), (["--far", "nan"], "--far"), (["--min-groups", "0"], "--min-groups"),
                            (["--value", "cost"], "cost"), (["--by", ","], "--by"), (["--by", "item,shop"], "--by")):
            with self.subTest(extra=extra):
                code, _, err = run(good, *extra)
                self.assertEqual(2, code)
                self.assertIn(word, err)
        self.assertEqual(2, run([r for r in good if r["shop"] == "a"])[0])
        code, out, err = run(shop_rows({"a": 1, "b": 1, "c": 1000}, items=2))
        self.assertEqual((2, ""), (code, out))
        self.assertIn("nothing was judged", err)
        self.assertEqual(2, run([])[0])


if __name__ == "__main__":
    unittest.main()
