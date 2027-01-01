# harvestwright: ap-pandera https://github.com/unionai-oss/pandera tier - 2026-12-04
# harvestwright: book joe-reis-matt-housley-fundamentals-of (Fundamentals of Data Engineering, Reis and Housley; dw.py late) - 2026-12-22
# harvestwright: paper atl-fha-race-nn https://doi.org/10.1108/03074350010766503 (Non-linearity in race and FHA mortgage lending, dw.py bins) - 2026-12-20
import contextlib
import csv
import datetime
import io
import random
import json
import math
import statistics
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills" / "datawright" / "scripts"))
import dw  # noqa: E402

OLD = [{"id": str(i), "price": str(100 + i), "owner": "a"} for i in range(40)]


class DiffTests(unittest.TestCase):
    def test_no_change_rerun_has_zero_false_positives(self):
        same = [dict(r, price=r["price"] + ".0") for r in OLD]  # 101 vs 101.0
        r = dw.diff(OLD, same, ["id"], None)
        self.assertEqual((r["new"], r["dropped"], r["changed"]), ([], [], []))
        self.assertEqual(r["unchanged"], 40)

    def test_planted_changes_are_found(self):
        new = [dict(r) for r in OLD[1:]] + [{"id": "99", "price": "5", "owner": "b"}]
        new[0]["owner"] = "z"
        new[1]["price"] = ""
        r = dw.diff(OLD, new, ["id"], None)
        self.assertEqual(r["new"], [["99"]])
        self.assertEqual(r["dropped"], [["0"]])
        self.assertEqual(len(r["changed"]), 2)
        self.assertEqual(r["gone"]["price"], 1)
        self.assertEqual(r["moved"]["owner"], 1)

    def test_fields_limit_and_move_threshold(self):
        new = [dict(r) for r in OLD]
        new[0]["owner"] = "ignored"
        new[1]["price"] = "102"   # 101 -> 102, under 10 percent
        new[2]["price"] = "200"   # 102 -> 200
        r = dw.diff(OLD, new, ["id"], ["price"], move=0.10)
        self.assertEqual([c["key"] for c in r["changed"]], [["2"]])

    def test_appeared(self):
        old = [{"id": "1", "zone": ""}]
        r = dw.diff(old, [{"id": "1", "zone": "R1"}], ["id"], None)
        self.assertEqual(r["appeared"]["zone"], 1)

    def test_cli_csv_and_json(self):
        with tempfile.TemporaryDirectory() as d:
            a, b = Path(d, "a.csv"), Path(d, "b.json")
            a.write_text("id,price\n1,10\n2,20\n", encoding="utf-8")
            b.write_text(json.dumps([{"id": 1, "price": 10}, {"id": 2, "price": 25}]), encoding="utf-8")
            self.assertEqual(dw.main(["diff", str(a), str(b), "--key", "id", "--json"]), 1)
            self.assertEqual(dw.main(["diff", str(a), str(a), "--key", "id"]), 0)
            self.assertEqual(dw.main(["diff", str(a), str(a), "--key", "nope"]), 2)


class ProfileTests(unittest.TestCase):
    def test_profile_and_thin(self):
        rows = [{"n": str(i), "t": "x" if i < 5 else ""} for i in range(31)]
        p = dw.profile(rows, min_rows=30)
        self.assertEqual(p["rows"], 31)
        self.assertEqual(p["columns"]["n"]["median"], 15)
        self.assertEqual(p["columns"]["n"]["status"], "ok")
        self.assertEqual(p["columns"]["t"]["nulls"], 26)
        self.assertEqual(p["columns"]["t"]["status"], "thin")


class UpsertTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db = str(Path(self.tmp.name) / "t.db")

    def tearDown(self):
        self.tmp.cleanup()

    def test_rerun_is_idempotent_and_updates_by_key(self):
        r = dw.upsert(OLD, self.db, "items", ["id"])
        self.assertEqual((r["inserted"], r["updated"], r["unchanged"]), (40, 0, 0))
        r = dw.upsert(OLD, self.db, "items", ["id"])
        self.assertEqual((r["inserted"], r["updated"], r["unchanged"]), (0, 0, 40))
        new = [dict(OLD[0], price="1", note="x"), {"id": "77", "price": "2", "owner": "b"}]
        r = dw.upsert(new, self.db, "items", ["id"])
        self.assertEqual((r["inserted"], r["updated"]), (1, 1))
        self.assertEqual(r["added_columns"], ["note"])
        import sqlite3
        con = sqlite3.connect(self.db)
        self.assertEqual(con.execute("select count(*) from items").fetchone()[0], 41)
        self.assertEqual(con.execute("select price, note from items where id='0'").fetchone(), ("1", "x"))
        con.close()

    def test_duplicate_key_is_refused(self):
        with self.assertRaises(ValueError):
            dw.upsert([{"id": "1"}, {"id": "1"}], self.db, "t", ["id"])

    def table(self):
        import sqlite3
        con = sqlite3.connect(self.db)
        rows = con.execute("select id, name, price from t order by id").fetchall()
        con.close()
        return rows

    def test_a_blank_over_a_value_is_counted_and_can_be_left_out(self):
        full = [{"id": "1", "name": "apple", "price": "10"}, {"id": "2", "name": "pear", "price": "20"}, {"id": "3", "name": "", "price": " "}]
        change = [{"id": "1", "name": "apple", "price": ""}, {"id": "2", "name": None, "price": "25"}, {"id": "3", "name": " ", "price": None}, {"id": "4", "name": "", "price": "1"}]
        dw.upsert(full, self.db, "t", ["id"])
        r = dw.upsert(change, self.db, "t", ["id"], keep_filled=True)
        self.assertEqual((r["kept"], r["blanked"]), ({"price": 1, "name": 1}, {}))
        self.assertEqual((r["inserted"], r["updated"], r["unchanged"]), (1, 2, 1))  # 1 is as it was; 3 had nothing to keep
        self.assertEqual(self.table(), [("1", "apple", "10"), ("2", "pear", "25"), ("3", " ", None), ("4", "", "1")])
        self.assertEqual(dw.upsert(change, self.db, "t", ["id"], keep_filled=True)["unchanged"], 4)
        r = dw.upsert(change, self.db, "t", ["id"])
        self.assertEqual((r["blanked"], r["kept"], r["updated"]), ({"price": 1, "name": 1}, {}, 2))
        self.assertEqual(self.table()[0], ("1", "apple", ""))
        self.assertEqual(dw.upsert(change, self.db, "t", ["id"])["blanked"], {})  # nothing left to lose

    def test_a_blank_is_named_on_the_command_line(self):
        def go(name, text, *more):
            f = Path(self.tmp.name) / name
            f.write_text(text, encoding="utf-8")
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                self.assertEqual(dw.main(["upsert", str(f), self.db, "--table", "t", "--key", "id", *more]), 0)
            return out.getvalue()
        first = "id,name,price\n1,EU,10\n2,US,20\n3,US,30\n"
        self.assertNotIn("blank", go("a.csv", first))
        out = go("b.csv", "id,name,price\n1,EU,\n2,NA,\n", "--keep-filled")
        self.assertIn("kept, the file has a blank there: price 2\n", out)
        self.assertIn('over a value of name: "NA" 1.', out)
        self.assertEqual(self.table(), [("1", "EU", "10"), ("2", "NA", "20"), ("3", "US", "30")])  # NA may be a region: never held back
        go("a.csv", first)
        out = go("b.csv", "id,name,price\n1,EU,\n2,NA,\n")
        self.assertIn("in the file: price 2.", out)
        self.assertIn('over a value of name: "NA" 1.', out)
        self.assertNotIn("over a value", go("b.csv", "id,name,price\n1,EU,\n2,NA,\n"))
        self.assertIn("name 1", go("b.csv", "id,name,price\n2,,\n"))  # and a region lost is a value lost
        self.assertIn("--keep-filled", out)
        go("a.csv", first)
        self.assertIn("name 1", go("c.json", '[{"id": "1", "price": "11"}, {"id": "2", "name": "US", "price": "20"}]'))  # a field one row lacks

    def test_kept_values_in_a_table_with_types(self):
        import sqlite3
        con = sqlite3.connect(self.db)
        con.execute("create table t (id integer primary key, name text, price real)")
        con.execute("insert into t values (7, 'x', 1.5)")
        con.commit(); con.close()
        self.assertEqual(dw.upsert([{"id": "7", "name": "", "price": ""}], self.db, "t", ["id"], keep_filled=True)["kept"], {"name": 1, "price": 1})
        self.assertEqual(self.table(), [(7, "x", 1.5)])

    def test_cli_exit_codes(self):
        f = Path(self.tmp.name) / "a.json"
        f.write_text(json.dumps(OLD), encoding="utf-8")
        self.assertEqual(dw.main(["upsert", str(f), self.db, "--table", "t", "--key", "id"]), 0)
        self.assertEqual(dw.main(["upsert", str(f), self.db, "--table", "t", "--key", "nope"]), 2)

class BookHarvestTests(unittest.TestCase):
    """Kohavi, Bruce, Kuhn, Walker round: profile warnings, max_null_share, compare."""

    def warns(self, rows, col):
        return [w.split(":")[0] for w in dw.profile(rows)["columns"][col]["warnings"]]

    def test_profile_flags_planted_problems(self):
        rows = [{"amt": str(i), "state": "TX", "flag": "0", "sqft": str(1000 + i)} for i in range(60)]
        rows[0]["amt"] = "12k"           # numeric stored as text
        rows[1]["amt"] = "-"             # placeholder
        rows[2]["state"] = "tx "         # spelling variant
        rows[3]["flag"] = "1"            # near-zero variance
        rows[4]["sqft"] = "90000"        # outlier
        self.assertIn("numeric-as-text", self.warns(rows, "amt"))
        self.assertIn("placeholder", self.warns(rows, "amt"))
        self.assertIn("spelling", self.warns(rows, "state"))
        self.assertIn("near-zero-variance", self.warns(rows, "flag"))
        self.assertIn("outliers", self.warns(rows, "sqft"))

    def test_clean_columns_have_no_warnings(self):
        rows = [{"id": str(i), "cat": "abc"[i % 3]} for i in range(60)]
        self.assertEqual(self.warns(rows, "id"), [])
        self.assertEqual(self.warns(rows, "cat"), [])

    def test_max_null_share(self):
        rows = [{"x": "" if i < 10 else "1"} for i in range(40)]
        r = dw.check(rows, {"columns": {"x": {"max_null_share": 0.1}}})
        self.assertEqual([f["rule"] for f in r["failed"]], ["max_null_share"])
        self.assertEqual(dw.check(rows, {"columns": {"x": {"max_null_share": 0.3}}})["failed"], [])

    def test_compare_srm_and_keys_and_effect(self):
        rows = [{"u": str(i), "g": "a", "v": str(10 + i % 5)} for i in range(100)]
        rows += [{"u": str(1000 + i), "g": "b", "v": str(13 + i % 5)} for i in range(100)]
        r = dw.compare(rows, "g", "v", key=["u"], perm=500, boot=500)
        self.assertFalse(r["srm"])
        self.assertEqual(r["keys_in_both"], 0)
        self.assertLess(r["perm_p"], 0.01)
        self.assertGreater(r["ci95"][0], 0)
        skew = rows + [{"u": str(5000 + i), "g": "b", "v": "13"} for i in range(60)]
        self.assertTrue(dw.compare(skew, "g", "v", perm=200, boot=200)["srm"])
        same = [{"g": "ab"[i % 2], "v": str(i % 7)} for i in range(200)]
        self.assertTrue(dw.compare(same, "g", "v", perm=500, boot=500)["verdict"].startswith("inconclusive"))

    def test_chi2_sf_known_value(self):
        self.assertAlmostEqual(dw.chi2_sf(3.841, 1), 0.05, places=3)


if __name__ == "__main__":
    unittest.main()


class SchemaCheckTests(unittest.TestCase):
    ROWS = [{"id": str(i), "price": str(10 + i), "cat": "abc"[i % 3]} for i in range(40)]

    def test_profile_schema_out_then_check_passes(self):
        with tempfile.TemporaryDirectory() as d:
            src = Path(d) / "a.csv"
            src.write_text("id,price,cat\n" + "".join(f"{r['id']},{r['price']},{r['cat']}\n" for r in self.ROWS))
            sch = Path(d) / "s.json"
            self.assertEqual(dw.main(["profile", str(src), "--schema-out", str(sch)]), 0)
            s = json.loads(sch.read_text())
            self.assertTrue(s["columns"]["id"]["unique"])
            self.assertEqual(s["columns"]["cat"]["allowed"], ["a", "b", "c"])
            self.assertEqual(dw.main(["check", str(src), "--schema", str(sch)]), 0)

    def test_planted_negative_and_new_category_fail_exactly(self):
        s = dw.make_schema(self.ROWS)
        s["columns"]["price"]["min"] = 0
        s["columns"]["price"]["max"] = None
        bad = [dict(r) for r in self.ROWS]
        bad[3]["price"] = "-5"
        bad[7]["cat"] = "z"
        r = dw.check(bad, s, key=["id"])
        got = sorted((f["column"], f["rule"], f["count"]) for f in r["failed"])
        self.assertEqual(got, [("cat", "allowed", 1), ("price", "min", 1)])
        self.assertEqual([f["sample"] for f in r["failed"] if f["rule"] == "min"], [["3"]])

    def test_thin_column_reports_thin_not_pass(self):
        rows = self.ROWS[:5]
        r = dw.check(rows, dw.make_schema(rows), min_rows=30)
        self.assertEqual(r["passed"], 0)
        self.assertEqual(sorted(r["thin"]), ["cat", "id", "price"])


class GroupsJoinTests(unittest.TestCase):
    def test_bh_and_sign_test(self):
        self.assertAlmostEqual(dw.sign_test_p(5, 5), 1.0)
        self.assertLess(dw.sign_test_p(20, 0), 1e-5)
        self.assertEqual(dw.bh_adjust([0.01, 0.04, 0.03]), [0.03, 0.04, 0.04])

    def test_groups_flags_planted_and_keeps_thin_untested(self):
        import random
        r = random.Random(3)
        rows = [{"g": f"z{i}", "v": r.lognormvariate(0, 0.2)} for i in range(10) for _ in range(50)]
        rows += [{"g": "hot", "v": r.lognormvariate(0, 0.2) * 1.5} for _ in range(50)]
        rows += [{"g": "tiny", "v": 9.0} for _ in range(4)]
        out = dw.groups(rows, "g", "v", min_rows=30)
        self.assertIn("hot", out["flagged"])
        self.assertLessEqual(len(out["flagged"]), 2)  # FDR 0.10 allows a rare false hit
        self.assertEqual([x["status"] for x in out["groups"] if x["group"] == "tiny"], ["thin"])

    @staticmethod
    def nested(areas, spread, per, seed=1):
        import random
        r = random.Random(seed)
        out = []
        for c in range(4):
            for a in range(areas):
                mid = 100 + 20 * c + r.gauss(0, spread)
                out += [{"id": f"{c}-{a}-{i}", "city": f"c{c}", "area": f"a{c}-{a}", "v": round(mid + r.gauss(0, 5), 3)} for i in range(per)]
        return out

    def test_level_names_the_level_that_predicts(self):
        full = dw.level(self.nested(5, 15, 25), "v", ["city", "area"])
        self.assertEqual((full["use"], [x["groups"] for x in full["levels"]]), ("area", [1, 4, 20]))
        self.assertGreater(full["min_rows_error"], 1.2 * full["levels"][2]["error"])  # 25 rows each: the 30-row rule never uses them
        self.assertEqual(dw.level(self.nested(30, 0, 5), "v", ["city", "area"])["use"], "city")
        thin = dw.level(self.nested(60, 5, 3), "v", ["city", "area"])
        self.assertEqual(thin["use"], "blend")
        self.assertLess(thin["blend_error"], min(x["error"] for x in thin["levels"]))
        import random
        r = random.Random(0)
        noise = [{**x, "v": r.gauss(100, 5)} for x in self.nested(20, 0, 8)]
        self.assertEqual(dw.level(noise, "v", ["city", "area"])["use"], "overall")

    def test_level_expects_from_other_rows_only(self):
        rows = self.nested(5, 15, 25)
        a = dw.level(rows, "v", ["city", "area"])["expected"][7]
        b = dw.level([{**r, "v": 104.5} if i == 7 else r for i, r in enumerate(rows)], "v", ["city", "area"])["expected"][7]
        self.assertEqual(a, b)
        self.assertEqual(a["expected_from"], "area")
        twice = dw.level(rows + rows, "v", ["city", "area", "id"], key=["id"])
        self.assertEqual(twice["levels"][3]["reached"], 0)  # the copy is held out with its row
        self.assertTrue(any("not tested" in w for w in twice["warnings"]))

    def test_level_says_what_is_wrong_with_the_input(self):
        rows, lv = self.nested(5, 15, 10), ["city", "area"]
        warned = lambda rs, cols=lv: " ".join(dw.level(rs, "v", cols)["warnings"])
        self.assertEqual(warned(rows), "")
        self.assertIn("repeat another row", warned(rows + rows))
        self.assertIn("broad to fine", warned([{**r, "one": "x"} for r in rows], ["city", "one"]))
        self.assertIn("empty level", warned([{**r, "area": ""} if i % 4 == 0 else r for i, r in enumerate(rows)]))
        self.assertIn("empty level", warned([{**r, "area": float("nan")} if i % 4 == 0 else r for i, r in enumerate(rows)]))
        self.assertIn("empty id", " ".join(dw.level([{**r, "id": ""} for r in rows], "v", lv, key=["id"])["warnings"]))
        self.assertIn("repeat another row", " ".join(dw.level([{**r, "k": ""} for r in rows + rows], "v", lv, key=["k"])["warnings"]))
        self.assertIn("more cells than the header", warned([{**r, None: ["z"]} if i == 3 else r for i, r in enumerate(rows)]))
        local = [{**r, "area": r["area"][3:]} for r in rows]  # areas 0 to 4 in each city
        self.assertIn("names occur under more than one 'city'", warned(local))
        self.assertNotIn("broad to fine", warned(local))
        self.assertIn("broad to fine", warned(local, ["area", "city"]))
        self.assertIn("without a number", warned([{**r, "v": ["nan", "inf", "x"][i % 3]} if i < 9 else r for i, r in enumerate(rows)]))
        self.assertIn("typing errors", warned([{**r, "v": r["v"] * 1000} if i == 5 else r for i, r in enumerate(rows)]))
        self.assertIn("differ only by", warned([{**r, "area": f"{'0' * (i % 2)}{i % 5}"} for i, r in enumerate(rows)]))
        for bad, a, k in ((rows[:20], lv, {}), ([], lv, {}), ([{**r, "v": 5} for r in rows], lv, {}), (rows, ["city", "zip"], {}),
                          (rows, ["city", "city"], {}), (rows, ["city", "v"], {}), (rows, [], {}), (rows, lv, {"min_rows": 0}),
                          (rows, lv, {"key": ["city"]}), ([{**r, "v": 0} for r in rows], lv, {"relative": True}),
                          ([{**r, "v": 1.7e308 * (-1) ** i} for i, r in enumerate(rows)], lv, {})):
            with self.assertRaises(ValueError):
                dw.level(bad, "v", a, **k)

    def test_level_few_uneven_groups_keep_the_better_level(self):
        for seed in range(5):
            r = random.Random(seed)
            rows = [{"city": c, "v": r.gauss(m, 10)} for c, m, n in (("X", 100, 600), ("Y", 400, 400)) for _ in range(n)]
            out = dw.level(rows, "v", ["city"])
            self.assertEqual(out["use"], "city")
            self.assertIn("a few groups carry the lead of 'city' over 'overall'", " ".join(out["warnings"]))
            rows += [{"city": f"s{i}", "v": r.gauss(100, 10)} for i in range(25) for _ in range(4)]  # many groups, two that matter
            self.assertNotEqual(dw.level(rows, "v", ["city"])["use"], "overall")

    def test_level_command_writes_every_row(self):
        rows = self.nested(5, 15, 10) + [{"id": "x", "city": "c0", "area": "a0", "v": ""}]
        with tempfile.TemporaryDirectory() as d:
            f, out = str(Path(d) / "a.csv"), str(Path(d) / "b.csv")
            dw.write_rows(f, rows)
            args = ["level", f, "--value", "v", "--levels", "city,area", "--key", "id", "--relative"]
            self.assertEqual(dw.main([*args, "--out", out]), 0)
            back = dw.load(out)
            self.assertEqual(([r["id"] for r in back], back[-1]["expected"]), ([r["id"] for r in rows], ""))
            self.assertTrue(80 < float(back[0]["expected"]) < 220)
            before = Path(f).read_bytes()
            self.assertEqual(dw.main([*args, "--out", str(Path(d) / "." / "a.csv")]), 2)  # never writes over its input
            self.assertEqual(Path(f).read_bytes(), before)
            Path(f).write_text("city,area,v\n" + "".join(f"c{i % 2},a{i % 4},{i % 7}{',z' if i == 3 else ''}\n" for i in range(60)))
            self.assertEqual(dw.main(["level", f, "--value", "v", "--levels", "city,area", "--out", str(Path(d) / "c.csv")]), 0)
            self.assertEqual(list(dw.load(str(Path(d) / "c.csv"))[3]), ["city", "area", "v", "expected", "expected_from", "expected_rows"])
            self.assertEqual(dw.main(["level", out, *args[2:], "--out", f]), 2)  # never writes over columns of those names

    def test_join_counts_and_expectation(self):
        left = [{"k": "a"}, {"k": "a"}, {"k": "b"}, {"k": ""}]
        right = [{"k": "a"}, {"k": "b"}, {"k": "b"}, {"k": "c"}]
        r = dw.join_report(left, right, ["k"], ["k"], "many-to-one")
        self.assertEqual((r["inner_join_rows"], r["left_join_rows"]), (4, 5))
        self.assertEqual((r["left_empty_keys"], r["right_only"]), (1, 1))
        self.assertTrue(r["problems"])
        self.assertFalse(dw.join_report(left, [{"k": "a"}, {"k": "b"}], ["k"], ["k"], "many-to-one")["problems"])

    def test_encoding_error_names_byte(self):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "x.csv"
            f.write_bytes(bytes([110, 97, 109, 101, 10, 99, 97, 102, 0xE9, 10]))
            with self.assertRaisesRegex(ValueError, "byte 8"):
                dw.load(str(f))
            try:
                self.assertEqual(dw.main(["--encoding", "cp1252", "profile", str(f)]), 0)
            finally:
                dw.ENCODING = "utf-8-sig"


def messy_series():
    """Held-out fixture: hourly readings with a duplicate stamp, a 5-hour gap, one row out of order,
    a correlated pair (x, x2), and a NEW file with an unseen category and an out-of-range value."""
    import random as _r
    rng = _r.Random(7)
    hours = [h for h in range(64) if not 30 <= h < 35]           # gap
    hours.insert(20, 19)                                         # duplicate of hour 19
    hours[40], hours[41] = hours[41], hours[40]                  # out of order
    train = []
    for i, h in enumerate(hours):
        x = rng.uniform(0, 100)
        train.append({"ts": f"2026-03-{1 + h // 24:02d}T{h % 24:02d}:00:00Z", "x": f"{x:.2f}",
                      "x2": f"{2 * x + rng.gauss(0, 3):.2f}", "noise": f"{rng.gauss(0, 1):.3f}",
                      "zone": rng.choice("ABC"), "id": str(i)})
    new = [dict(r, id=f"n{i}") for i, r in enumerate(train[:10])]
    new[3]["zone"] = "Z"
    new[5]["x"] = "250"
    return train, new


class BooksTenTests(unittest.TestCase):
    """Downey, Kuhn and Johnson, Masis, Atwan round: series, corr, range, Cohen's d."""

    def test_series_finds_planted_time_problems(self):
        train, _ = messy_series()
        s = dw.series(train, "ts")["series"][""]
        self.assertEqual((s["duplicates"], s["out_of_order"], s["unparsed"]), (1, 1, 0))
        self.assertEqual(s["median_interval_s"], 3600)
        self.assertEqual((s["gaps_over_2x"], s["largest_gap_s"]), (1, 6 * 3600))
        self.assertFalse(s["mixed_offsets"])
        self.assertFalse(any(x["warn"] for x in s["runs"].values()))

    def test_series_clean_keys_offsets_epochs_and_runs(self):
        rows = [{"k": k, "t": str(1_700_000_000_000 + i * 60_000), "v": "5" if i < 8 else str(i)}
                for k in "ab" for i in range(20)]
        r = dw.series(rows, "t", ["k"])
        self.assertFalse(r["problems"])
        self.assertEqual(r["series"]["a"]["epoch_unit"], "ms")
        self.assertEqual(r["series"]["a"]["median_interval_s"], 60)
        self.assertTrue(r["series"]["b"]["runs"]["v"]["warn"])
        mixed = [{"t": "2026-01-01T00:00:00+00:00"}, {"t": "2026-01-01T02:00:00+01:00"}, {"t": "junk"}]
        m = dw.series(mixed, "t")["series"][""]
        self.assertTrue(m["mixed_offsets"])
        self.assertEqual(m["unparsed"], 1)

    def test_corr_lists_pair_names_drop_and_nonlinear(self):
        train, _ = messy_series()
        r = dw.corr(train, min_r=0.9, perm=99)
        self.assertEqual([(p["a"], p["b"]) for p in r["high"]], [("x", "x2")])
        self.assertIn(r["high"][0]["drop"], ("x", "x2"))
        self.assertLess(r["high"][0]["perm_p"], 0.05)
        curve = [{"a": str(i), "b": str(math.exp(i / 3))} for i in range(30)]
        self.assertTrue(dw.corr(curve)["nonlinear"])
        self.assertAlmostEqual(dw.corr(curve)["pairs"][0]["spearman"], 1.0)

    def test_bins_flags_rise_then_fall_a_slope_hides(self):
        # inverted U: rate climbs to the middle of x then falls; the straight line is near flat
        rows = [{"x": str(i), "y": str(1 if (i * 7919) % 100 < (80 - abs(i - 500) * 0.15) else 0)} for i in range(1000)]
        r = dw.bins(rows, "x", "y", n_bins=10)["groups"]["all"]
        self.assertTrue(r["binary"])
        self.assertEqual(len(r["bins"]), 10)
        self.assertGreater(r["reversal_count"], 0)
        self.assertIn(r["peak_bin"], (4, 5))
        line = [{"x": str(i), "y": str(2 * i + (i % 3))} for i in range(300)]
        flat = dw.bins(line, "x", "y", n_bins=5)["groups"]["all"]
        self.assertEqual(flat["reversal_count"], 0)
        self.assertFalse(flat["binary"])
        g = dw.bins([dict(r, k="a" if int(r["x"]) % 2 else "b") for r in line], "x", "y", n_bins=5, by="k")
        self.assertEqual(sorted(g["groups"]), ["a", "b"])

    def test_range_flags_unseen_and_out_of_range(self):
        train, new = messy_series()
        r = dw.range_check(train, new, ["x", "zone"], ["id"])
        self.assertEqual(r["columns"]["x"]["above"], 1)
        self.assertEqual(r["columns"]["x"]["sample"], ["n5"])
        self.assertEqual(r["columns"]["zone"]["unseen_values"], ["Z"])
        self.assertEqual(r["problems"], 2)
        self.assertEqual(dw.range_check(train, train[:10], ["x", "zone"])["problems"], 0)

    def test_compare_cohens_d(self):
        rows = [{"g": "a", "v": str(v)} for v in (1, 2, 3, 4, 5)] + [{"g": "b", "v": str(v)} for v in (3, 4, 5, 6, 7)]
        r = dw.compare(rows, "g", "v", perm=50, boot=50)
        self.assertAlmostEqual(r["cohens_d"], 2 / math.sqrt(2.5))
        self.assertIn("perm_hits", r)

    def test_parse_time_fractional_epoch_and_compact_date(self):
        self.assertEqual(dw.parse_time("1700000000.5")[0], 1700000000.5)
        self.assertEqual(dw.parse_time("20240102")[0] - dw.parse_time("20240101")[0], 86400)
        self.assertEqual(dw.parse_time("1700000000")[2], "s")

    def test_cli_rejects_negative_perm_and_empty_train(self):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "e.csv"
            f.write_text("x,y\n", encoding="utf-8")
            g = Path(d) / "x.csv"
            g.write_text("x,y\n1,2\n2,4\n3,5\n", encoding="utf-8")
            self.assertEqual(dw.main(["corr", str(g), "--perm", "-2"]), 2)
            self.assertEqual(dw.main(["range", str(f), str(g)]), 2)

    def test_cli_exit_codes_new_commands(self):
        train, new = messy_series()
        with tempfile.TemporaryDirectory() as d:
            def w(name, rows):
                f = Path(d) / name
                f.write_text(json.dumps(rows), encoding="utf-8")
                return str(f)
            tr, nw = w("train.json", train), w("new.json", new)
            self.assertEqual(dw.main(["series", tr, "--time", "ts"]), 1)
            self.assertEqual(dw.main(["series", w("ok.json", train[:15]), "--time", "ts"]), 0)
            self.assertEqual(dw.main(["corr", tr, "--min", "0.9"]), 1)
            self.assertEqual(dw.main(["range", tr, nw, "--key", "id", "--json"]), 1)
            self.assertEqual(dw.main(["series", tr, "--time", "nope"]), 2)


SCORED = [(0.9, 1), (0.8, 1), (0.7, 0), (0.6, 1), (0.5, 0), (0.4, 1), (0.3, 0), (0.2, 0), (0.1, 0), (0.05, 0)]


def scored_rows(pairs=SCORED):
    return [{"id": str(i), "score": str(s), "bought": str(y)} for i, (s, y) in enumerate(pairs)]


class Books11Tests(unittest.TestCase):
    def test_lift_planted_auc_and_best_cutoff(self):
        r = dw.lift(scored_rows(), "score", "bought", [0.2], [10, -2, 0, 0], budget=4)
        self.assertAlmostEqual(r["auc"], 21 / 24)
        self.assertAlmostEqual(r["base_rate"], 0.4)
        self.assertAlmostEqual(r["majority_accuracy"], 0.6)
        self.assertEqual(r["depths"][0]["hits"], 2)
        self.assertAlmostEqual(r["depths"][0]["lift"], 2.5)
        self.assertEqual(r["best"]["cutoff"], 0.4)            # 4 hits, 2 false alarms: 36 / 10 rows
        self.assertAlmostEqual(r["best"]["profit_per_row"], 3.6)
        self.assertEqual(r["budget_cut"]["cutoff"], 0.6)      # best with at most 4 rows targeted
        self.assertEqual(r["warnings"], [])

    def test_lift_ties_cutoff_deploy_rate_and_double_count(self):
        r = dw.lift(scored_rows([(0.3, 1), (0.3, 0), (0.1, 0), (0.2, 1)]), "score", "bought",
                    benefit=[10, -2, -10, 0], deploy_rate=0.05)
        self.assertAlmostEqual(r["auc"], (0.5 + 1 + 0 + 1) / 4)  # tie counts half
        kinds = {w.split(":")[0] for w in r["warnings"]}
        self.assertEqual(kinds, {"cutoff-0.5", "deploy-rate", "double-count"})
        self.assertAlmostEqual(r["rate_used"], 0.05)

    def test_drift_fixture(self):
        old = [{"x": str(i), "y": str(i % 50), "c": "ab"[i % 2], "e": str(i)} for i in range(200)]
        new = [{"x": str(i + 60), "y": str(i % 50), "c": "abz"[i % 3], "e": "" if i % 3 == 0 else str(i)}
               for i in range(200)]
        r = dw.drift(old, new)
        cols = r["columns"]
        self.assertGreater(cols["x"]["psi"], 0.2)
        self.assertAlmostEqual(cols["x"]["shift_sd"], 60 / statistics.pstdev(range(200)))
        self.assertLess(cols["y"]["psi"], 0.01)
        self.assertEqual(cols["y"]["warn"], [])
        self.assertEqual(cols["c"]["new_categories"], ["z"])
        self.assertTrue(cols["e"]["warn"])
        self.assertEqual(r["warnings"], 3)

    def test_split_stable_when_rows_added(self):
        rows = [{"id": str(i)} for i in range(500)]
        a = dw.split(rows, ["id"], 0.2, "7")
        b = dw.split(rows + [{"id": str(i)} for i in range(500, 900)] + [{"id": "3"}], ["id"], 0.2, "7")
        before = {r["id"] for r in a["test"]}
        after = {r["id"] for r in b["test"] if int(r["id"]) < 500}
        self.assertEqual(before, after)
        self.assertTrue(80 < len(a["test"]) < 120)
        self.assertEqual(b["duplicate_keys"], 1)
        self.assertNotEqual(before, {r["id"] for r in dw.split(rows, ["id"], 0.2, "8")["test"]})

    def test_profile_pile_up_at_cap(self):
        rows = [{"v": str(min(i * 7 % 101, 90))} for i in range(200)]
        w = dw.profile(rows)["columns"]["v"]["warnings"]
        self.assertTrue(any(x.startswith("pile-up:") and "max 90" in x for x in w), w)
        clean = dw.profile([{"v": str(i)} for i in range(200)])["columns"]["v"]["warnings"]
        self.assertFalse(any(x.startswith("pile-up:") for x in clean))

    def test_cli_exit_codes_books11(self):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "s.csv"
            dw.write_rows(str(f), scored_rows())
            self.assertEqual(dw.main(["lift", str(f), "--score", "score", "--label", "bought",
                                      "--benefit", "10,-2,0,0", "--budget", "4"]), 0)
            self.assertEqual(dw.main(["lift", str(f), "--score", "score", "--label", "bought",
                                      "--benefit", "1,2"]), 2)
            self.assertEqual(dw.main(["drift", str(f), str(f)]), 0)
            tr, te = Path(d) / "tr.csv", Path(d) / "te.csv"
            self.assertEqual(dw.main(["split", str(f), "--key", "id", "--test", "0.3",
                                      "--out-train", str(tr), "--out-test", str(te)]), 0)
            self.assertEqual(len(dw.load(str(tr))) + len(dw.load(str(te))), 10)
            self.assertEqual(dw.main(["split", str(f), "--key", "nope", "--out-train", str(tr),
                                      "--out-test", str(te)]), 2)


class Books11ReviewFixes(unittest.TestCase):
    def test_lift_depth_shares_ties(self):
        rows = scored_rows([(0.3, 1), (0.3, 1), (0.3, 0), (0.3, 0)])
        d = dw.lift(rows, "score", "bought", [0.05])["depths"][0]
        self.assertAlmostEqual(d["hit_rate"], 0.5)
        self.assertAlmostEqual(d["lift"], 1.0)

    def test_lift_rejects_odd_labels_and_inf_scores(self):
        rows = scored_rows() + [{"score": "0.5", "bought": "2"}, {"score": "0.5", "bought": "-1"},
                                {"score": "inf", "bought": "1"}, {"score": "nan", "bought": "0"}]
        r = dw.lift(rows, "score", "bought")
        self.assertEqual((r["rows"], r["skipped"]), (10, 4))
        kinds = {w.split(":")[0] for w in r["warnings"]}
        self.assertTrue({"label", "score"} <= kinds)

    def test_lift_one_class_warns_exit_1(self):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "one.csv"
            dw.write_rows(str(f), scored_rows([(0.9, 1), (0.2, 1)]))
            self.assertEqual(dw.main(["lift", str(f), "--score", "score", "--label", "bought"]), 1)

    def test_drift_unparsed_and_no_shared_columns(self):
        old = [{"x": str(i)} for i in range(100)]
        new = [{"x": "n/k" if i % 5 == 0 else str(i)} for i in range(100)]
        c = dw.drift(old, new)["columns"]["x"]
        self.assertEqual(c["unparsed_new"], 20)
        self.assertTrue(any("do not parse" in w for w in c["warn"]))
        with tempfile.TemporaryDirectory() as d:
            a, b = Path(d) / "a.csv", Path(d) / "b.csv"
            dw.write_rows(str(a), old)
            dw.write_rows(str(b), [{"y": "1"}])
            self.assertEqual(dw.main(["drift", str(a), str(b)]), 2)


# harvestwright: book measure-cybersecurity-risk-2nd (Hubbard and Seiersen) - 2026-12-12
LOGS = [{"name": "x", "dist": "lognormal", "lo": "10", "hi": "100"},
        {"name": "y", "dist": "lognormal", "lo": "2", "hi": "8"}]


class SimTests(unittest.TestCase):
    def test_product_of_lognormals_median_within_2_percent(self):
        r = dw.simulate(LOGS, "x*y", n=20000, seed=0)
        analytic = math.sqrt(10 * 100) * math.sqrt(2 * 8)
        self.assertLess(abs(r["percentiles"]["P50"] / analytic - 1), 0.02)
        self.assertAlmostEqual(r["at_input_medians"], analytic, places=6)
        self.assertIsNotNone(r["flaw_gap"])

    def test_planted_range_puts_5_percent_past_each_bound(self):
        for dist in ("lognormal", "normal"):
            r = dw.simulate([{"name": "x", "dist": dist, "lo": "10", "hi": "100"}], "x", n=40000, seed=1)
            self.assertAlmostEqual(r["percentiles"]["P5"], 10, delta=1.0)
            self.assertAlmostEqual(r["percentiles"]["P95"], 100, delta=4.0)

    def test_held_out_residual_shows_flaw_of_averages(self):
        rows = [{"name": "rent", "dist": "uniform", "lo": "1500", "hi": "2500"},
                {"name": "vacancy", "dist": "beta", "lo": "0.03", "hi": "0.12"},
                {"name": "cap", "dist": "beta", "lo": "0.05", "hi": "0.08"},
                {"name": "cost", "dist": "normal", "lo": "150000", "hi": "250000"}]
        r = dw.simulate(rows, "rent*12*(1-vacancy)/cap - cost", n=20000, seed=0, over=[0])
        self.assertGreater(r["flaw_gap"], 0.02)  # division by cap: value at mean inputs is low
        self.assertGreater(r["exceed"][0]["p"], 0.9)

    def test_expr_rejects_anything_but_arithmetic(self):
        for bad in ("__import__('os')", "x.real", "[x]", "x if y else 1", "z*2", "lambda: 1"):
            with self.assertRaises(ValueError):
                dw.simulate(LOGS, bad, n=100)

    def test_huge_constant_power_fails_fast(self):
        t = __import__("time").time()
        with self.assertRaises(ValueError):
            dw.simulate(LOGS, "10**10**10", n=50)
        self.assertLess(__import__("time").time() - t, 5)

    def test_bad_rows_skipped_and_flags_checked(self):
        rows = LOGS + [{"name": "w", "dist": "lognormal", "lo": "0", "hi": "5"},
                       {"name": "v", "dist": "normal", "lo": "5", "hi": "1"},
                       {"name": "u", "dist": "binary", "p": "1.5"},
                       {"name": "t", "dist": "normal", "lo": "nan", "hi": "1"}]
        r = dw.simulate(rows, "x+y", n=200)
        self.assertEqual(len(r["skipped_rows"]), 4)
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "r.csv"
            dw.write_rows(str(f), LOGS)
            self.assertEqual(dw.main(["sim", str(f), "--expr", "x", "--n", "5"]), 2)
            self.assertEqual(dw.main(["sim", str(f), "--expr", "x", "--tol", "2"]), 2)
            self.assertEqual(dw.main(["sim", str(f), "--expr", "x", "--over", "inf"]), 2)


class CalibrateRateTests(unittest.TestCase):
    def test_narrow_ranges_read_overconfident(self):
        rows = [{"lo": "0", "hi": "10", "actual": str(5 if i < 12 else 50)} for i in range(20)]
        r = dw.calibrate(rows)
        self.assertEqual(r["intervals"]["hits"], 12)
        self.assertTrue(r["intervals"]["label"].startswith("overconfident"))
        good = [{"lo": "0", "hi": "10", "actual": str(5 if i < 18 else 50)} for i in range(20)]
        self.assertTrue(dw.calibrate(good)["intervals"]["label"].startswith("consistent"))

    def test_brier_and_overconfident_probabilities(self):
        rows = [{"p": "0.95", "outcome": str(int(i % 2 == 0))} for i in range(40)] + [{"x": "1"}]
        r = dw.calibrate(rows)
        self.assertAlmostEqual(r["probabilities"]["brier"], (0.05 ** 2 + 0.95 ** 2) / 2)
        self.assertEqual(r["probabilities"]["label"], "overconfident")
        self.assertEqual(r["skipped_rows"], 1)

    def test_binomial_p_is_exact(self):
        self.assertAlmostEqual(dw.binom_two_sided(5, 10, 0.5), 1.0)
        self.assertAlmostEqual(dw.binom_two_sided(0, 10, 0.5), 2 / 1024)

    def test_rate_posterior_and_succession(self):
        r = dw.rate(0, 20)
        self.assertAlmostEqual(r["P95"], 1 - 0.05 ** (1 / 21), places=4)
        self.assertAlmostEqual(r["succession"], 1 / 22)
        self.assertEqual(dw.main(["rate", "--hits", "1", "--misses", "2", "--prior-lo", "0.5", "--prior-hi", "0.2"]), 2)


class ContractTests(unittest.TestCase):
    ROWS = [{"id": str(i), "email": ("bad" if i in (3, 7) else f"u{i}@x.org"), "day": f"2020-01-{1 + i % 28:02d}"}
            for i in range(40)]
    NOW = 1580515200.0  # 2020-02-01 UTC

    def rules(self, r):
        return {(f["column"], f["rule"]) for f in r["failed"]}

    def test_pattern_share_required_min_rows_fresh(self):
        sch = {"columns": {"email": {"type": "text", "pattern": r"[^@\s]+@[^@\s]+\.\w+"},
                           "zip": {"type": "text", "required": True}, "opt": {"required": False}},
               "dataset": {"min_rows": 100, "fresh": {"column": "day", "max_age_days": 2}}}
        r = dw.check(self.ROWS, sch, now=self.NOW)
        self.assertEqual(self.rules(r), {("email", "pattern"), ("zip", "missing"),
                                         ("(dataset)", "min_rows"), ("day", "fresh")})
        sch["columns"]["email"]["max_invalid_share"] = 0.05
        sch["dataset"] = {"min_rows": 40, "fresh": {"column": "day", "max_age_days": 5}}
        del sch["columns"]["zip"]
        r = dw.check(self.ROWS, sch, now=self.NOW)
        self.assertEqual(r["failed"], [])
        self.assertEqual(r["warnings"], [])

    def test_bad_regex_and_share_are_input_errors(self):
        with self.assertRaisesRegex(ValueError, "column email"):
            dw.check(self.ROWS, {"columns": {"email": {"pattern": "(["}}})
        with self.assertRaisesRegex(ValueError, "max_invalid_share"):
            dw.check(self.ROWS, {"columns": {"email": {"pattern": ".*", "max_invalid_share": 2}}})
        with self.assertRaises(ValueError):
            dw.check(self.ROWS, {"columns": {}, "dataset": {"min_rows": -1}})

    def test_header_turns_on_description_warning_and_unreadable_times_warn(self):
        rows = self.ROWS + [{"id": "x", "email": "a@b.co", "day": "soon"}]
        sch = {"columns": {"id": {"description": "row id"}, "email": {}},
               "dataset": {"fresh": {"column": "day", "max_age_days": 30}}}
        self.assertEqual(dw.check(rows, sch, now=self.NOW)["warnings"][-1:],
                         ["fresh: 1 value(s) in day not readable as a time, skipped"])
        sch["version"] = "1.0.0"
        w = dw.check(rows, sch, now=self.NOW)["warnings"]
        self.assertIn("1 column(s) without a description: email", w)

    def test_schema_diff_levels_and_bump(self):
        old = {"version": "1.2.3", "columns": {"a": {"type": "number", "min": 0, "max": 10},
                                               "b": {"type": "text", "allowed": ["x", "y"]}}}
        new = json.loads(json.dumps(old))
        new["columns"]["a"]["description"] = "amount"
        self.assertEqual((dw.schema_diff(old, new)["bump"], dw.schema_diff(old, new)["suggested"]), ("patch", "1.2.4"))
        new["columns"]["c"] = {"type": "text"}
        new["columns"]["a"]["max"] = 20
        self.assertEqual(dw.schema_diff(old, new)["suggested"], "1.3.0")
        new["columns"]["b"]["allowed"] = ["x"]
        r = dw.schema_diff(old, new)
        self.assertEqual((r["bump"], r["suggested"]), ("major", "2.0.0"))
        self.assertEqual(dw.schema_diff(old, old)["bump"], "none")

    def test_schema_diff_names_whom_it_breaks(self):
        num, text = {"type": "number"}, {"type": "text"}
        cases = [({"columns": {"a": dict(old)}} if old is not None else {"columns": {}}, {"columns": {"a": dict(new)}} if new is not None else {"columns": {}}, set(want.split())) for old, new, want in (
            (num, None, "readers"), ({**num, "required": False}, None, ""), (None, num, "files"), (None, {**num, "required": False}, ""),
            (num, text, "readers"), (text, num, "files"), ({"type": "date"}, text, "readers"), (text, {"type": "date"}, "files"), ({}, text, ""), (text, {}, ""), ({}, num, "files"), ({"type": "date"}, num, "files readers"), (num, {"type": "date"}, "readers"),
            ({**num, "min": "9"}, {**num, "min": "10"}, "files"), ({**num, "max": "9"}, {**num, "max": 10}, "readers"), ({**num, "min": 5}, {**num, "min": "5"}, ""), ({**num, "min": 5}, {**num, "min": "five"}, "files readers"),
            ({"type": "date", "min": "2024-12-31"}, {"type": "date", "min": "2025-01-01"}, "files"),
            (num, {**num, "nullable": False}, "files"), ({**num, "nullable": False}, num, "readers"),
            ({**num, "required": False}, num, "files"), (num, {**num, "required": False}, "readers"),
            (num, {**num, "unique": True}, "files"), ({**num, "unique": True}, num, "readers"),
            (num, {**num, "min": 1}, "files"), ({**num, "min": 1}, num, "readers"), ({**num, "max": 5}, {**num, "max": 9}, "readers"), ({**num, "max": 9}, {**num, "max": 5}, "files"),
            ({**num, "max_null_share": .1}, {**num, "max_null_share": .2}, "readers"), (text, {**text, "pattern": "x"}, "files"), ({**text, "pattern": "x"}, text, "readers"),
            ({**text, "pattern": "x"}, {**text, "pattern": "y"}, "files readers"), (text, {**text, "allowed": ["x"]}, "files"), ({**text, "allowed": ["x"]}, text, "readers"),
            ({**text, "allowed": ["x", "y"]}, {**text, "allowed": ["y", "z"]}, "files readers"), (num, {**num, "description": "d"}, ""))]
        cases += [({"rows": ["a < b"]}, {}, {"readers"}), ({}, {"rows": ["a < b"]}, {"files"}), ({"dataset": {"min_rows": 5}}, {"dataset": {"min_rows": 2}}, {"readers"}),
                  ({"dataset": {"fresh": {"column": "a", "max_age_days": 2}}}, {"dataset": {"fresh": {"column": "b", "max_age_days": 2}}}, {"files", "readers"})]
        for old, new, want in cases:
            self.assertEqual({w for x in dw.schema_diff(old, new)["changes"] for w in x["breaks"]}, want, (old, new))
            for side in ("files", "readers"):
                self.assertEqual(dw.schema_diff(old, new, side)["bump"] == "major", side in want, (side, old, new))
            self.assertEqual(dw.schema_diff(old, new, "both")["bump"] == "major", bool(want))
        self.assertEqual(dw.schema_diff({"columns": {"a": num}}, {"columns": {"a": {**num, "description": "d"}}}, "both")["bump"], "patch")

    def test_schema_diff_agrees_with_check(self):
        """A file that one schema takes and the other refuses: the diff must name that side."""
        R = random.Random(5)
        def rule():
            r = {"type": R.choice(["number", "text"])}
            for k, v in (("nullable", R.random() < .5), ("unique", R.random() < .5), ("min", 2), ("max", R.choice([5, 7])), ("allowed", R.sample(["1", "3", "6", "a"], 3)), ("pattern", r"\d"), ("max_null_share", .4)):
                if R.random() < .3:
                    r[k] = v
            return r
        proven = 0
        for _ in range(300):
            a = {"columns": {"x": rule()}}
            b = {"columns": {"x": {**a["columns"]["x"], **rule()} if R.random() < .7 else rule()}}
            named = {w for x in dw.schema_diff(a, b)["changes"] for w in x["breaks"]}
            for _ in range(12):
                rows = [{"x": R.choice(["1", "3", "6", "8", "a", ""])} for _ in range(R.randint(1, 3))]
                fa, fb = (bool(dw.check(rows, s, 1)["failed"]) for s in (a, b))
                if fa != fb:
                    proven += 1
                    self.assertIn("files" if fb else "readers", named, (a, b, rows))
        self.assertGreater(proven, 200)

    def test_schema_diff_cli_says_whom(self):
        with tempfile.TemporaryDirectory() as d:
            o, n = Path(d, "o.json"), Path(d, "n.json")
            o.write_text(json.dumps({"version": "1.0.0", "columns": {"a": {"type": "number", "nullable": False, "min": 1}, "s": {"type": "text", "allowed": ["x"]}}}))  # a loosens twice, and is named once
            n.write_text(json.dumps({"columns": {"a": {"type": "number", "nullable": True}, "s": {"type": "text", "allowed": ["x", "y"]}}}))
            for extra, code, said in (([], 0, "bump: minor (1.0.0 -> 1.1.0)\n"), (["--for", "readers"], 1, "bump: major (1.0.0 -> 2.0.0), judged for readers\n"), (["--for", "files"], 0, "judged for files\n")):
                out = io.StringIO()
                with contextlib.redirect_stdout(out):
                    self.assertEqual(dw.main(["schema-diff", str(o), str(n), *extra]), code)
                self.assertIn(said + "programs written for OLD can meet something it ruled out: a, s\n", out.getvalue())
                self.assertNotIn("files that kept", out.getvalue())

    def test_schema_diff_cli_exit_codes(self):
        with tempfile.TemporaryDirectory() as d:
            o, n = Path(d, "o.json"), Path(d, "n.json")
            o.write_text(json.dumps({"columns": {"a": {"type": "number"}}}))
            n.write_text(json.dumps({"columns": {"a": {"type": "number"}, "b": {}}}))
            self.assertEqual(dw.main(["schema-diff", str(o), str(n), "--json"]), 0)
            self.assertEqual(dw.main(["schema-diff", str(n), str(o)]), 1)
            for odd in ("[1]", '{"columns": {"a": null}}', '{"columns": {"a": "number"}}', '{"columns": {"a": {"allowed": 5}}}', '{"columns": {"a": {"allowed": "abc"}}}', '{"columns": {"a": {"min": [1]}}}',
                        '{"dataset": [1]}', '{"dataset": {"fresh": "a"}}', '{"rows": "a < b"}'):
                n.write_text(odd)
                self.assertEqual(dw.main(["schema-diff", str(o), str(n)]), 2)

    def test_held_out_schema_pair(self):
        # built after the rules were written; not used while building
        old = {"version": "3.0.1", "dataset": {"min_rows": 10, "fresh": {"column": "t", "max_age_days": 7}},
               "columns": {"s": {"type": "text", "nullable": True, "max_null_share": 0.2},
                           "z": {"type": "text", "pattern": r"\d{5}", "max_invalid_share": 0.1, "required": False}}}
        new = json.loads(json.dumps(old))
        new["columns"]["s"]["max_null_share"] = 0.3      # looser: minor
        new["columns"]["z"]["max_invalid_share"] = 0.0   # tighter: major
        new["columns"]["z"]["required"] = True           # major
        new["dataset"]["fresh"]["max_age_days"] = 1      # major
        r = dw.schema_diff(old, new)
        got = sorted((x["where"], x["level"]) for x in r["changes"])
        self.assertEqual(got, [("(dataset)", "major"), ("s", "minor"), ("z", "major"), ("z", "major")])
        self.assertEqual(r["suggested"], "4.0.0")
        rows = [{"s": "", "t": str(int(self.NOW) - 3 * 86400), "z": "7870" + str(i % 10)} for i in range(9)]
        rows.append({"s": "a", "t": "", "z": "ABCDE"})
        f = self.rules(dw.check(rows, new, min_rows=1, now=self.NOW))
        self.assertEqual(f, {("s", "max_null_share"), ("z", "pattern"), ("t", "fresh")})
        self.assertEqual(self.rules(dw.check(rows, old, min_rows=1, now=self.NOW)), {("s", "max_null_share")})


class DedupeNormalizeTests(unittest.TestCase):
    # Schildgen, Python for AI and Data Analysis ch. 5.4.3, 5.4.4, 5.4.6
    def make(self):
        base = [{"d": f"2026-01-{i % 28 + 1:02d}", "loc": f"L{i}", "t": str(i), "n": "x"} for i in range(95)]
        rows = base + [dict(base[i]) for i in (5, 40, 70)]
        rows.append(dict(base[10], t="99"))
        rows.append(dict(base[20], n=""))
        base[20]["n"] = ""
        rows[-1]["n"] = "filled"
        return rows

    def test_exact_vs_conflict_and_rerun(self):
        r = dw.dedupe(self.make(), ["d", "loc"])
        self.assertEqual((r["exact"], r["conflict"], r["out_rows"]), (3, 2, 95))
        cols = sorted((c["key"][1], tuple(c["columns"]), tuple(c["clash"])) for c in r["conflicts"])
        self.assertEqual(cols, [("L10", ("t",), ("t",)), ("L20", ("n",), ())])
        again = dw.dedupe(r["out"], ["d", "loc"])
        self.assertEqual((again["exact"], again["conflict"]), (0, 0))

    def test_keep_last_and_merge_lists_fills(self):
        rows = self.make()
        last = {x["loc"]: x for x in dw.dedupe(rows, ["d", "loc"], "last")["out"]}
        self.assertEqual(last["L10"]["t"], "99")
        m = dw.dedupe(rows, ["d", "loc"], "merge")
        got = {x["loc"]: x for x in m["out"]}
        self.assertEqual((got["L20"]["n"], got["L10"]["t"]), ("filled", "10"))
        self.assertEqual([(f["key"][1], f["column"], f["value"]) for f in m["filled"]], [("L20", "n", "filled")])

    def test_dedupe_cli(self):
        with tempfile.TemporaryDirectory() as d:
            f, o = Path(d, "a.csv"), Path(d, "o.csv")
            f.write_text("id,v\n1,a\n1,a\n2,b\n", encoding="utf-8")
            self.assertEqual(dw.main(["dedupe", str(f), "--key", "id", "--out", str(o)]), 1)
            self.assertEqual(dw.main(["dedupe", str(o), "--key", "id", "--out", str(o)]), 0)
            self.assertEqual(dw.main(["dedupe", str(f), "--key", "nope", "--out", str(o)]), 2)

    def test_fd_heldout_orders(self):
        f = Path(__file__).parent / "fixtures" / "heldout-fd-orders.csv"
        rows = dw.load(str(f))
        r = dw.fd(rows, ["product_id"], "product_name")
        self.assertEqual((r["groups"], r["violations"]), (3, 1))
        self.assertEqual(r["bad"][0]["key"], ["P1"])
        self.assertEqual(dw.fd(rows, ["product_id"], "unit_price")["bad"][0]["key"], ["P2"])
        self.assertEqual(dw.fd(rows, ["customer_id"], "customer_city")["violations"], 1)
        self.assertEqual(dw.fd(rows, ["order_id", "line"], "product_id")["violations"], 0)
        pairs = {(x["lhs"], x["rhs"]) for x in dw.fd_scan(rows, list(rows[0]))}
        self.assertIn(("product_name", "product_id"), pairs)
        self.assertNotIn(("product_id", "product_name"), pairs)
        self.assertEqual(dw.main(["fd", str(f), "--given", "product_id", "--determines", "product_name"]), 1)
        self.assertEqual(dw.main(["fd", str(f), "--given", "order_id,line", "--determines", "product_id"]), 0)
        self.assertEqual(dw.main(["fd", str(f), "--given", "nope", "--determines", "product_id"]), 2)
        nested = [{"a": 1, "b": "x"}, {"a": 1, "b": "y"}, {"a": 2, "b": [1]}, {"a": 2, "b": [1]}]
        self.assertEqual(dw.fd(nested, ["a"], "b")["violations"], 1)

    def test_normalize_folds_and_map_reapplies(self):
        rows = [{"Location": v} for v in ("Chicago", "chicago", "Seattle ", "Seattle")]
        r = dw.normalize(rows, ["Location"])
        c = r["columns"]["Location"]
        self.assertEqual((c["distinct_before"], c["distinct_after"], c["changed_rows"]), (4, 2, 2))
        self.assertEqual(sorted({x["Location"] for x in r["out"]}), ["Chicago", "Seattle"])
        again = dw.normalize(r["out"], ["Location"], c["map"])
        self.assertEqual(again["columns"]["Location"]["changed_rows"], 0)

    def test_normalize_order_independent_and_map_wins(self):
        rows = [{"c": v} for v in ("b", "B", "a ", "A", "a")]
        one = dw.normalize(rows, ["c"])["columns"]["c"]["map"]
        two = dw.normalize(list(reversed(rows)), ["c"])["columns"]["c"]["map"]
        self.assertEqual(one, two)
        saved = [{"column": "c", "from": "a", "to": "A"}]
        r = dw.normalize(rows + [{"c": "A "}], ["c"], saved)
        self.assertEqual({x["c"] for x in r["out"]} >= {"A"}, True)
        self.assertNotIn("a", {x["c"] for x in r["out"]})
        self.assertIn("A ", r["columns"]["c"]["new_spellings"])

    def test_normalize_cli_map_roundtrip(self):
        with tempfile.TemporaryDirectory() as d:
            f, o, m = Path(d, "a.csv"), Path(d, "o.csv"), Path(d, "m.csv")
            f.write_text('id,loc\n1,Chicago\n2,chicago\n3,"Seattle "\n4,Seattle\n', encoding="utf-8")
            self.assertEqual(dw.main(["normalize", str(f), "--cols", "loc", "--out", str(o), "--map-out", str(m)]), 1)
            self.assertIn("code", m.read_text(encoding="utf-8").splitlines()[0])
            self.assertEqual(dw.main(["normalize", str(o), "--cols", "loc", "--map", str(m), "--out", str(o)]), 0)


# harvestwright: paper iaao-ratio-2013 and 2107.07511 - 2026-12-12
IAAO = Path(__file__).resolve().parent / "fixtures" / "iaao-2026-table-10-1.csv"


class RatioConformalTests(unittest.TestCase):
    def test_ratio_matches_iaao_2026_table_10_2(self):
        rows = dw.load(str(IAAO))
        s = dw.ratio_study([(dw.num(r["av"]), dw.num(r["sp"])) for r in rows], trim=0)
        self.assertEqual(s["n"], 54)
        self.assertAlmostEqual(s["median"], 0.8678, places=4)
        self.assertAlmostEqual(s["mean"], 0.8938, places=4)
        self.assertAlmostEqual(s["weighted_mean"], 0.9003, places=4)
        self.assertAlmostEqual(s["cod"], 24.65, places=2)
        self.assertAlmostEqual(s["prd"], 0.993, places=3)
        self.assertAlmostEqual(s["prb"], 0.1871, places=4)
        self.assertAlmostEqual(s["vei"], 48.53, places=2)
        self.assertAlmostEqual(s["vei_ci"][0], 29.52, places=2)
        self.assertAlmostEqual(s["vei_ci"][1], 67.54, places=2)
        # harvestwright: jptaa-cod-interval https://doi.org/10.63642/1357-1419.1115 - 2026-12-23
        for got, want, places in ((s["median_ci"], (0.7867, 0.9840), 4), (s["cod_ci"], (21.878, 28.618), 3), (s["prb_ci_plain"], (0.0864, 0.2878), 3)):
            self.assertAlmostEqual(got[0], want[0], places=places)
            self.assertAlmostEqual(got[1], want[1], places=places)
        missed, unsure = dw.ratio_verdict(s)
        self.assertEqual([m.split(" ")[0] for m in missed], ["uniformity:", "vertical:", "vertical:"])
        self.assertIn("level: median ratio 0.868", unsure[0])  # 0.787 to 0.984 reaches 0.90: an indicator, not proof
        self.assertIn("not proven on 54 sales", unsure[0])

    def test_ratio_fails_a_range_only_when_the_interval_is_outside(self):
        rnd = random.Random(2)

        def homes(n, noise):  # as much random error in the assessed value as in the price: uneven, fair to cheap and dear
            worth = [100_000 * math.exp(rnd.gauss(0, 0.5)) for _ in range(n)]
            return [(w * math.exp(rnd.gauss(0, noise)), w * math.exp(rnd.gauss(0, noise))) for w in worth]
        few, many = homes(25, 0.14), homes(900, 0.21)
        s = dw.ratio_study(few)
        self.assertGreater(s["cod"], 15)
        self.assertLess(s["cod_ci"][0], 15)
        self.assertEqual(dw.ratio_verdict({k: s[k] for k in ("n", "median", "cod", "cod_ci", "conf")})[0], [])
        self.assertIn("COD", " ".join(dw.ratio_verdict(s)[1]))
        self.assertIn("uneven; 90% interval", " ".join(dw.ratio_flags(dw.ratio_study(many))))
        self.assertIn("4 sales are too few", " ".join(dw.ratio_verdict(dw.ratio_study([(50, 100), (60, 100), (90, 100), (70, 100)], trim=0))[1]))
        with tempfile.TemporaryDirectory() as d:
            f = Path(d, "s.csv")
            f.write_text("g,av,sp\n" + "".join(f"few,{a},{b}\n" for a, b in few) + "".join(f"many,{a},{b}\n" for a, b in many), encoding="utf-8")
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                self.assertEqual(dw.main(["ratio", str(f), "--value", "av", "--price", "sp", "--by", "g"]), 1)
            self.assertIn("  ? uniformity: COD", out.getvalue())
            self.assertIn("2 groups: 1 miss a range, 1 not settled, 0 meet all", out.getvalue())
            g = Path(d, "few.csv")
            g.write_text("av,sp\n" + "".join(f"{a},{b}\n" for a, b in few), encoding="utf-8")
            self.assertEqual(dw.main(["ratio", str(g), "--value", "av", "--price", "sp"]), 0)
            self.assertEqual(dw.main(["ratio", str(g), "--value", "av", "--price", "sp", "--conf", "1"]), 2)

    def ratio_run(self, text, *more):
        with tempfile.TemporaryDirectory() as d:
            f, out = Path(d, "s.csv"), io.StringIO()
            f.write_text("g,av,sp\n" + text, encoding="utf-8")
            with contextlib.redirect_stdout(out):
                code = dw.main(["ratio", str(f), "--value", "av", "--price", "sp", *more])
        return code, out.getvalue()

    def test_a_group_with_one_sale_misses_nothing(self):
        fair = "".join(f"fair,{(0.86 + i * 11 % 30 / 100) * 1.03 ** i},{1.03 ** i}\n" for i in range(120))
        code, text = self.ratio_run(fair + "one,90,100\nnone,90,0\n", "--by", "g")
        self.assertEqual(code, 0, text)
        self.assertNotIn("!", text)
        self.assertEqual(text.count("  ? too few sales for a ratio study"), 2)
        self.assertIn("3 groups: 0 miss a range, 0 not settled, 1 meet all, 2 have too few sales", text)
        for rows in ("one,90,100\n", "none,90,0\n"):  # nothing in the file can be judged: neither a pass nor a miss
            code, text = self.ratio_run(rows)
            self.assertEqual(code, 2)
            self.assertIn("nothing to judge", text)
            self.assertEqual(self.ratio_run(rows, "--json")[0], 2)

    def test_no_interval_at_a_high_confidence_is_not_a_miss(self):
        for n, conf in ((6, 0.99), (8, 0.999)):
            s = dw.ratio_study([(p * (1.5 + i / 100), p) for i, p in enumerate(range(100, 100 + 7 * n, 7))], conf=conf)
            self.assertIsNone(s["median_ci"])
            missed, unsure = dw.ratio_verdict(s)
            self.assertNotIn("level", " ".join(missed))
            self.assertIn(f"but {n} sales are too few for a {100 * conf:g}% interval", " ".join(unsure))
        self.assertIn("COD 0.0", " ".join(dw.ratio_flags(dw.ratio_study([(p, p) for p in range(100, 107)]))))  # all alike: a miss

    def test_prb_and_prd_intervals_hold_when_the_spread_changes_with_price(self):
        rnd = random.Random(4)

        def sample(n):  # fair to cheap and dear, but the farther from the middle price the wilder the ratio
            x = [rnd.gauss(0, 0.6) for _ in range(n)]
            return [(2e5 * math.exp(v + (0.03 + 0.5 * v * v) * rnd.gauss(0, 1)), 2e5 * math.exp(v)) for v in x]
        true = dw.ratio_study(sample(40_000), redraws=0)
        held = dict.fromkeys(("prb_ci_plain", "prb_ci", "prd_ci"), 0)
        for _ in range(60):
            s = dw.ratio_study(sample(40))
            for k in held:
                held[k] += s[k][0] <= true[k[:3]] <= s[k][1]
        self.assertLess(held["prb_ci_plain"], 46)
        self.assertGreaterEqual(min(held["prb_ci"], held["prd_ci"]), 50, held)
        few = sample(50)
        self.assertEqual(dw.ratio_study(few)["prb_ci"], dw.ratio_study(few[::-1])["prb_ci"])  # the order of the rows is no matter

    def test_cod_interval_counts_trimmed_sales_but_not_a_dollar_deed(self):
        rnd = random.Random(8)
        clean = [(100 * math.exp(rnd.gauss(0, 0.2)), 100) for _ in range(196)]
        wide = dw.ratio_study(clean + [(260, 100)] * 4)
        self.assertEqual((dw.ratio_study(clean)["trimmed"], wide["trimmed"]), (3, 7))
        kept = sorted(av / sp for av, sp in clean)[:-3]
        self.assertGreater(wide["cod_ci"][1] - wide["cod_ci"][0], 1.1 * (dw.cod_ci(kept)[1] - dw.cod_ci(kept)[0]))
        dollar = dw.ratio_study(clean + [(100, 1)] * 4)
        self.assertLess(dollar["cod_ci"][1] / dollar["cod_ci"][0], 1.5)  # without the cap the width is a factor of 4
        self.assertIsNone(dw.cod_ci([1.0] * 9))
        self.assertIsNone(dw.cod_ci([1.0, 1.1, 0.9]))

    def test_ratio_trim_and_edge_inputs(self):
        pairs = [(100, 100)] * 30 + [(1000, 100), (0, 100), (None, 5), (50, -1)]
        s = dw.ratio_study(pairs, trim=1.5)
        self.assertEqual((s["n_in"], s["trimmed"], s["n"]), (31, 1, 30))
        self.assertEqual(s["cod"], 0)
        self.assertIn("COD 0.0 outside 5 to 15 (suspect sales chasing", " ".join(dw.ratio_flags(s)))
        self.assertEqual(dw.ratio_study([(1, 1)], trim=0)["n"], 1)
        self.assertEqual(dw.ratio_verdict({"n": 1}), ([], ["too few sales for a ratio study"]))

    def test_conformal_quantile_and_small_n(self):
        self.assertEqual(dw.conformal_q([1, 2, 3, 4, 5, 6, 7, 8, 9], 0.1), 9)
        self.assertEqual(dw.conformal_q(list(range(1, 20)), 0.1), 18)
        self.assertTrue(math.isinf(dw.conformal_q([1, 2, 3], 0.1)))

    def test_conformal_cli_flags_undercovered_group(self):
        with tempfile.TemporaryDirectory() as d:
            cal, new = Path(d, "c.csv"), Path(d, "n.csv")
            cal.write_text("price,pred\n" + "".join(f"{100 + (i % 5)},{100}\n" for i in range(40)), encoding="utf-8")
            body = "".join(f"{100 + (i % 3)},100,a\n" for i in range(30)) + "".join(f"{150},100,b\n" for i in range(30))
            new.write_text("price,pred,g\n" + body, encoding="utf-8")
            self.assertEqual(dw.main(["conformal", str(cal), "--new", str(new), "--target", "price",
                                      "--pred", "pred", "--by", "g"]), 1)
            self.assertEqual(dw.main(["conformal", str(cal), "--target", "price", "--pred", "pred"]), 0)

    def test_conformal_near_moves_and_sizes_by_the_neighbours(self):
        rng = random.Random(1)
        def rows(n):
            for _ in range(n):
                x, y = rng.random() * 0.2, rng.random() * 0.2
                east = x > 0.1
                yield f"{math.exp(12 + (0.3 if east else -0.3) + rng.gauss(0, 0.2 if y > 0.1 else 0.05)):.0f},{math.exp(12):.0f},{40 + y:.5f},{-90 + x:.5f},{'loud' if y > 0.1 else 'calm'}"
        head = "price,pred,lat,lon,part\n"
        with tempfile.TemporaryDirectory() as d:
            cal, new, out = Path(d, "c.csv"), Path(d, "n.csv"), Path(d, "o.csv")
            cal.write_text(head + "\n".join(rows(600)) + "\n", encoding="utf-8")
            new.write_text(head + "\n".join(rows(600)) + "\n,,40.1,-89.9,calm\n1,2,,,calm\n", encoding="utf-8")
            args = ["conformal", str(cal), "--new", str(new), "--target", "price", "--pred", "pred", "--relative", "--alpha", "0.2",
                    "--lat", "lat", "--lon", "lon", "--by", "part", "--out", str(out), "--json"]
            def run(*more):
                buf = io.StringIO()
                with contextlib.redirect_stdout(buf):
                    code = dw.main(args + list(more))
                return code, json.loads(buf.getvalue()), list(csv.DictReader(out.open(encoding="utf-8")))
            code, res, got = run("--near")
            self.assertEqual((res["near"], res["n_test"]), (30, 600))
            self.assertLess(res["median_miss_near"], res["median_miss"] / 2)
            self.assertLess(res["q_near_mean"], res["q"])
            size = {p: statistics.median(math.log(float(r["hi"]) / float(r["lo"])) for r in got[:600] if r["part"] == p) for p in ("loud", "calm")}
            self.assertGreater(size["loud"], 1.8 * size["calm"])
            self.assertAlmostEqual(res["coverage"], 0.8, delta=0.07)
            r = got[0]
            self.assertAlmostEqual(float(r["moved"]) ** 2, float(r["lo"]) * float(r["hi"]), delta=1e-6 * float(r["moved"]) ** 2)
            self.assertEqual([(q["lo"], q["moved"]) for q in got[600:]], [("", ""), ("", "")])
            self.assertEqual(run("--near", "5000")[1]["near"], 599)  # more than there are: all the others
            for bad in (["--near", "1"], ["--near", "--date", "part"]):
                self.assertEqual(dw.main(args + bad), 2)
            self.assertEqual(dw.main(["conformal", str(cal), "--target", "price", "--pred", "pred", "--near"]), 2)

    def test_near_errors_never_uses_the_rows_own_error(self):
        pts = [(float(i), 0.0) for i in range(5)]
        left, spread, places = dw.near_errors([0, 0, 100, 0, 0], pts, [(2.0, 0.0)], 4, prior=0)
        self.assertEqual((left[2], places[0][0]), (100, 0))
        self.assertEqual(dw.near_errors([0, 0, 0], pts[:3], [(9.0, 9.0)], 2)[0], [0, 0, 0])  # no spread at all: no division by zero

    def test_conformal_names_a_package_price(self):
        ok, bulk = [f"{100 + i % 7},{100 + i % 5}" for i in range(200)], ["9000,100"] * 12
        def warned(rows):
            with tempfile.TemporaryDirectory() as d:
                Path(d, "c.csv").write_text("price,pred\n" + "\n".join(rows) + "\n", encoding="utf-8")
                buf = io.StringIO()
                with contextlib.redirect_stdout(buf):
                    dw.main(["conformal", str(Path(d, "c.csv")), "--target", "price", "--pred", "pred", "--relative"])
                return "12 calibration rows share the value 9000" in buf.getvalue()
        self.assertTrue(warned(ok + bulk))
        self.assertFalse(warned(ok + bulk[:9]) or warned(ok))  # a round price many homes sell for is no deal

    def test_lead_table_only_falls(self):
        gaps = [i / 100 for i in range(1000)]
        table = dw.lead_table(gaps, [float(i % 2 == 0 and i < 400) for i in range(1000)])
        self.assertEqual(table[0][0], 0.0)
        self.assertEqual([w for _, w in table], sorted((w for _, w in table), reverse=True))
        self.assertAlmostEqual(table[0][1], 0.5, delta=0.05)
        self.assertEqual(table[-1][1], 0.0)
        self.assertEqual(len(dw.lead_table([1.0], [0.5])), 1)

    def test_top_counts_who_belongs(self):
        rng = random.Random(5)
        def run(rows, *more, js=True):
            with tempfile.TemporaryDirectory() as d:
                f, out = Path(d, "t.csv"), Path(d, "o.csv")
                f.write_text("id,v,se,moe,lo,hi\n" + "\n".join(",".join(map(str, r)) for r in rows) + "\n", encoding="utf-8")
                buf, err = io.StringIO(), io.StringIO()
                with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(err):
                    code = dw.main(["top", str(f), "--value", "v", *(["--json"] if js else []), "--out", str(out), *more])
                got = list(csv.DictReader(out.open(encoding="utf-8"))) if out.exists() else []
                return code, json.loads(buf.getvalue()) if js and code < 2 else buf.getvalue() + err.getvalue(), got
        said, true = [], []
        def body(n, spread):
            real, rows = [rng.gauss(0, spread) for _ in range(n)], []
            for i, t in enumerate(real):
                e = math.exp(rng.gauss(0, 0.6)); v = t + rng.gauss(0, e)
                rows.append((i, v, e, e * 1.6448536, v - 1.959964 * e, v + 1.959964 * e))
            return real, rows
        for _ in range(12):  # what it says is what is so
            real, rows = body(300, 1)
            code, res, out = run(rows, "--se", "se", "--size", "30")
            best = set(sorted(range(300), key=lambda i: -real[i])[:30])
            said.append(res["expected_right"] / 30); true.append(sum(int(r["id"]) in best for r in out[:30]) / 30)
            self.assertAlmostEqual(sum(float(r["chance"]) for r in out), 30, delta=0.3)
        self.assertAlmostEqual(sum(said) / 12, sum(true) / 12, delta=0.06)
        self.assertEqual([r["rank"] for r in out[:3]], ["1", "2", "3"]); self.assertEqual(sum(r["on_list"] == "1" for r in out), 30)
        chances = [r["chance"] for r in out]
        for more in (["--margin", "moe", "--level", "90"], ["--low", "lo", "--high", "hi"]):  # the same error, printed another way
            again = [r["chance"] for r in run(rows, *more, "--size", "30")[2]]
            self.assertLess(max(abs(float(a) - float(b)) for a, b in zip(chances, again)), 0.002)
        turned = [(i, -v, e, m, lo, hi) for i, v, e, m, lo, hi in rows]
        self.assertEqual([r["id"] for r in run(turned, "--se", "se", "--size", "30", "--lowest")[2]], [r["id"] for r in out])
        big = [(i, v * 1e6 + 1e9, e * 1e6, m, lo, hi) for i, v, e, m, lo, hi in rows]  # units do not matter
        self.assertEqual([r["chance"] for r in run(big, "--se", "se", "--size", "30")[2]], chances)

        same = [(i, 5, 1, 1, 4, 6) for i in range(20)]
        code, res, _ = run(same, "--se", "se"); self.assertEqual((code, res["told_apart"], res["expected_right"]), (1, False, 0.2))
        self.assertIn("this list says nothing", run(same, "--se", "se", js=False)[1])
        swing = [(i, 3 * (1 if i % 2 else -1) * (1 + i / 40), 10, 0, 0, 0) for i in range(40)]  # they vary less than their errors
        self.assertEqual(run(swing, "--se", "se")[0], 1)
        lean = [(i, i + rng.gauss(0, 1), 1 + i / 10, 0, 0, 0) for i in range(60)]
        self.assertIn("carry the largest errors", run(lean, "--se", "se", js=False)[1])
        self.assertNotIn("carry the largest errors", run(lean, "--se", "se", "--lowest", js=False)[1])
        code, res, _ = run([*rows[:20], ("x", "", 1, 1, 1, 1), ("y", 3, 0, 0, 3, 3), ("z", 3, "", "", "", "")], "--se", "se", "--size", "0.25")
        self.assertEqual((code, res["rows"], res["left_out"], res["list"]), (0, 20, 3, 5))
        for bad, says in ((["--se", "se", "--margin", "moe"], "one way"), ([], "one way"), (["--low", "lo"], "one way"), (["--se", "nope"], "no column"),
                          (["--se", "se", "--size", "300"], "whole list"), (["--se", "se", "--size", "2.5"], "--size"), (["--se", "se", "--size", "0"], "--size"),
                          (["--se", "se", "--size", "nan"], "--size"), (["--margin", "moe", "--level", "0.9"], "--level")):
            code, text, _ = run(rows, *bad); self.assertEqual(code, 2, bad); self.assertIn(says, text)
        code, text, _ = run(rows[:9], "--se", "se"); self.assertEqual(code, 2); self.assertIn("needs 10 rows", text)

    def test_a_rank_column_of_the_file_is_not_lost(self):
        with tempfile.TemporaryDirectory() as d:
            f, cal, out = Path(d, "t.csv"), Path(d, "cal.csv"), Path(d, "o.csv")
            f.write_text("chance,rank,se\n" + "\n".join(f"n{i},{i * 7 + .5},1" for i in range(12)) + "\n", encoding="utf-8")
            cal.write_text("rank,y\n" + "\n".join(f"{i},{i}" for i in range(120)) + "\n", encoding="utf-8")
            for args in (["top", str(f), "--value", "rank", "--se", "se"], ["order", str(cal), "--new", str(f), "--target", "y", "--pred", "rank"]):
                buf = io.StringIO()
                with contextlib.redirect_stdout(buf):
                    self.assertEqual(dw.main([*args, "--key", "chance", "--out", str(out)]), 0)
                first = next(csv.DictReader(out.open(encoding="utf-8")))
                self.assertEqual((first["rank"], first["rank_in"]), ("1", "77.5")); self.assertIn("n11", list(first.values()))
                self.assertRegex(buf.getvalue(), r"\n +1 .*77\.5  n11")

    def test_order_settles_far_pairs_only(self):
        rng = random.Random(2)
        def body(preds):
            return "\n".join(f"{i},{p:.4f},{p + rng.gauss(0, 10):.4f}" for i, p in enumerate(preds)) + "\n"
        with tempfile.TemporaryDirectory() as d:
            cal, new, out = Path(d, "c.csv"), Path(d, "n.csv"), Path(d, "o.csv")
            cal.write_text("id,p,y\n" + body([rng.uniform(0, 200) for _ in range(400)]), encoding="utf-8")
            def run(preds, *more, js=True):
                new.write_text("id,p\n" + "\n".join(f"{i},{p}" for i, p in enumerate(preds)) + "\n", encoding="utf-8")
                buf = io.StringIO()
                with contextlib.redirect_stdout(buf):
                    code = dw.main(["order", str(cal), "--new", str(new), "--target", "y", "--pred", "p", *(["--json"] if js else []), *more])
                return code, json.loads(buf.getvalue()) if js else buf.getvalue()
            code, res = run([50, 150, 100, 101, "", 20], "--out", str(out))
            self.assertEqual((code, res["rows"], res["left_out"], res["pairs"], res["pairs_settled"]), (0, 5, 1, 10, 9))
            self.assertAlmostEqual(res["lead_needed"], 0.84 * math.sqrt(200), delta=5)  # one in five pairs of normal errors is the other way round about that lead
            self.assertEqual([(r["id"], r["rank_best"], r["rank_worst"]) for r in res["order"]], [("1", 1, 1), ("3", 2, 3), ("2", 2, 3), ("0", 4, 4), ("5", 5, 5)])
            got = list(csv.DictReader(out.open(encoding="utf-8")))
            self.assertEqual((got[0]["id"], got[-1]["ahead_of_next"]), ("1", ""))
            self.assertLess(abs(res["order"][1]["ahead_of_next"] - 0.5), 0.15)
            code, res = run([100, 100, 100.5])
            self.assertEqual((code, res["pairs_settled"], res["order"][0]["rank_worst"]), (1, 0, 3))
            self.assertEqual(res["order"][1]["ahead_of_next"], 0.5)
            self.assertIn("no order the predictions can vouch for", run([100, 100, 100.5], js=False)[1])
            self.assertGreater(run([50, 150], "--wrong", "0.05")[1]["lead_needed"], run([50, 150], "--wrong", "0.3")[1]["lead_needed"])
            self.assertIn("at most 5% of such pairs: a lead of", run([50, 150], "--key", "id", js=False)[1])
            self.assertEqual(run([500, 600])[1]["calibration_rows_in_range"], 0)
            self.assertIn("only 0 calibration rows", run([500, 600], js=False)[1])
            for bad in (["--wrong", "0.5"], ["--wrong", "0"]):
                self.assertEqual(dw.main(["order", str(cal), "--new", str(new), "--target", "y", "--pred", "p", *bad]), 2)
            self.assertEqual(dw.main(["order", str(new), "--new", str(new), "--target", "p", "--pred", "p"]), 2)  # two calibration rows
            cal.write_text("id,p,y\n" + "\n".join(f"{i},5,{i}" for i in range(50)) + "\n", encoding="utf-8")
            self.assertEqual(dw.main(["order", str(cal), "--new", str(new), "--target", "y", "--pred", "p"]), 2)  # one prediction for all

    def test_median_ci_order_statistics(self):
        self.assertIsNone(dw.median_ci([1, 2, 3, 4, 5]))
        self.assertEqual(dw.median_ci(list(range(1, 101))), [40, 61])  # n=100: rank 40 from either end
        for n, conf, low in ((10, 0.90, 0.1067 * 2 + 0.8933 * 3), (17, 0.95, 0.9899 * 5 + 0.0101 * 6), (30, 0.90, 0.9876 * 11 + 0.0124 * 12)):
            got = dw.median_ci(list(range(1, n + 1)), conf)  # rows of the standard's tables D.4.1 and D.4.2
            self.assertAlmostEqual(got[0], low, places=3)
            self.assertAlmostEqual(got[1], n + 1 - low, places=3)
        self.assertIsNone(dw.median_ci([1, 2, 3, 4, 5, 6], 0.99))

    def test_tier_relative_separates_regressivity_from_a_local_gap(self):
        # county: ratio falls with price (regressive); "dear" sits on that line, "gap" sits 20% under it
        rnd = random.Random(1)
        rows = []
        for i in range(600):
            sp = 100_000 + 1_900_000 * rnd.random()
            r = (1.1 - 0.2 * (sp - 100_000) / 1_900_000) * (1 + rnd.uniform(-0.05, 0.05))
            g = "dear" if sp > 1_500_000 else "rest"
            if sp > 1_500_000 and i % 4 == 0:
                g, r = "gap", r * 0.8
            rows.append((g, r * sp, sp))
        cuts, base = dw.price_tiers([(av, sp) for _, av, sp in rows], 10)
        dear = dw.tier_relative([(av, sp) for g, av, sp in rows if g == "dear"], cuts, base)
        gap = dw.tier_relative([(av, sp) for g, av, sp in rows if g == "gap"], cuts, base)
        self.assertLess(dw.ratio_study([(av, sp) for g, av, sp in rows if g == "dear"])["median"], 0.97)
        self.assertLess(dear["tier_rel_ci95"][0], 0.02)
        self.assertGreater(dear["tier_rel_ci95"][1], -0.02)  # dear homes: explained by their price tier
        self.assertLess(gap["tier_rel_ci95"][1], -0.10)  # the real gap survives
        with tempfile.TemporaryDirectory() as d:
            f = Path(d, "s.csv")
            f.write_text("g,av,sp\n" + "".join(f"{g},{av:.0f},{sp:.0f}\n" for g, av, sp in rows), encoding="utf-8")
            self.assertEqual(dw.main(["ratio", str(f), "--value", "av", "--price", "sp", "--by", "g", "--tiers", "10"]), 1)

    def test_ratio_cli_empty_file_is_an_error(self):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d, "e.csv"); f.write_text("av,sp\n", encoding="utf-8")
            self.assertEqual(dw.main(["ratio", str(f), "--value", "av", "--price", "sp"]), 2)


# harvestwright: 2502.03012 https://arxiv.org/abs/2502.03012 - 2026-12-22
class ShiftTests(unittest.TestCase):
    def months(self, n, cut=1.0, at=None, rush=1.0, seed=3, grow=0.0):
        rng = random.Random(seed)
        return [round((200 + 80 * math.cos(i * math.pi / 6)) * math.exp(rng.gauss(0, 0.05) + grow * i / 12)
                      * (cut if at is not None and i >= at else rush if at is not None and at - 4 <= i < at else 1))
                for i in range(n)]

    def run_cli(self, text, *args):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d, "c.csv")
            f.write_text(text, encoding="utf-8")
            out, err = io.StringIO(), io.StringIO()
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                rc = dw.main(["shift", str(f), "--date", "d", *args])
            return rc, out.getvalue(), err.getvalue()

    def table(self, y, first=2015):
        return "d,n\n" + "".join(f"{first + i // 12}-{i % 12 + 1:02d}-01,{v}\n" for i, v in enumerate(y))

    def test_planted_cut_is_found_and_none_is_not(self):
        r = dw.shift(self.months(78, 0.7, 72), 72, 6, 12)
        self.assertEqual(r["verdict"], "change")
        self.assertAlmostEqual(r["effect"], 0.7, delta=0.05)
        self.assertEqual(dw.shift(self.months(78), 72, 6, 12)["verdict"], "no change shown")

    def test_steady_growth_is_the_usual_and_its_end_is_a_change(self):
        y = self.months(78, grow=0.2)
        self.assertEqual(dw.shift(y, 72, 6, 12)["verdict"], "no change shown")
        flat = y[:72] + [round(v / math.exp(0.2)) for v in y[72:]]
        self.assertEqual(dw.shift(flat, 72, 6, 12)["verdict"], "change")

    def test_rush_before_the_deadline_is_not_the_yardstick(self):
        # the window's season a year before lies in the rush, which doubled the counts from the news on
        y = self.months(96)
        y = [v * 2 if 78 <= i < 90 else v for i, v in enumerate(y)]
        self.assertLess(dw.shift(y, 90, 6, 12)["effect"], 0.6)
        self.assertAlmostEqual(dw.shift(y, 90, 6, 12, news=78)["effect"], 1.0, delta=0.06)

    def test_too_little_history_is_said(self):
        r = dw.shift(self.months(42, 0.5, 36), 36, 6, 12)
        self.assertEqual(r["verdict"], "too little history")

    def test_cli_month_of_the_event_and_partial_ends_are_left_out(self):
        y = self.months(84, 0.6, 76)
        rc, out, _ = self.run_cli(self.table(y), "--event", "2021-04-15", "--count", "n", "--json")
        r = json.loads(out)
        self.assertEqual((rc, r["window"], r["after"]), (1, 7, sum(y[76:83])))  # the newest month may still be filling
        rows = "d\n" + "".join(f"{2015 + i // 12}-{i % 12 + 1:02d}-{k % 28 + 1:02d}\n" for i, v in enumerate(y) for k in range(v))
        r = json.loads(self.run_cli(rows, "--event", "2021-04-15", "--json")[1])
        self.assertEqual((r["window"], r["after"]), (7, sum(y[76:83])))
        r = json.loads(self.run_cli(rows, "--event", "2021-04-15", "--until", "2021-12-31", "--json")[1])
        self.assertEqual((r["window"], r["after"]), (8, sum(y[76:84])))

    def test_cli_unfinished_newest_period_is_left_out_of_totals_too(self):
        from datetime import date, timedelta
        rng = random.Random(5)
        daily = "d,n\n" + "".join(f"{date(2012, 1, 1) + timedelta(i)},{rng.randint(18, 22)}\n" for i in range(4294))  # to 2023-10-03
        for every, n in (("month", 2), ("week", 9)):
            rc, out, _ = self.run_cli(daily, "--event", "2023-08-01", "--count", "n", "--every", every, "--json")
            r = json.loads(out)
            self.assertEqual((rc, r["window"]), (0, n))
            self.assertAlmostEqual(r["ratio"], 1.0, delta=0.02)
        # --until past the last row does not make October whole
        rc, out, _ = self.run_cli(daily, "--event", "2023-08-01", "--count", "n", "--until", "2023-10-31", "--json")
        self.assertEqual(json.loads(out)["check_file"], ["2023-10-01"])

    def test_cli_from_before_the_first_row_adds_no_empty_months(self):
        text, args = self.table(self.months(114, 0.7, 108)), ["--event", "2024-01-01", "--count", "n", "--window", "5", "--json"]
        want = json.loads(self.run_cli(text, *args)[1])
        self.assertEqual(want["verdict"], "change")
        for start in ("2014-06-01", "2001-01-01"):
            self.assertEqual(json.loads(self.run_cli(text, *args, "--from", start)[1]), want)

    ARGS = ["--event", "2023-07-01", "--count", "n", "--window", "6"]

    def test_cli_certain_faults_stop_and_as_is_gets_past(self):
        lines = self.table(self.months(114)).splitlines()
        self.assertEqual(self.run_cli("\n".join(lines), *self.ARGS)[0], 0)
        for month in ("2023-08", "2022-09"):  # in the window, in the yardstick
            i = next(i for i, x in enumerate(lines) if x.startswith(month))
            for name, got in (("absent", []), ("blank", [month + "-01,"]), ("negative", [month + "-01,-5"]),
                              ("huge", [month + "-01,1e308"]), ("twice", [lines[i]] * 2)):
                text = "\n".join(lines[:i] + got + lines[i + 1:])
                rc, _, err = self.run_cli(text, *self.ARGS)
                self.assertEqual(rc, 2, (month, name))
                self.assertIn(month + "-01", err)
                rc, out, _ = self.run_cli(text, *self.ARGS, "--as-is")
                self.assertIn(rc, (0, 1), (month, name))
                self.assertIn("! check the file", out)
        for n in (13, 18):  # overlapping exports
            self.assertEqual(self.run_cli("\n".join(lines + lines[-n:]), *self.ARGS)[0], 2)
        i = next(i for i, x in enumerate(lines) if x.startswith("2018-05"))  # elsewhere: said, and left out
        rc, out, _ = self.run_cli("\n".join(lines[:i] + lines[i + 1:]), *self.ARGS)
        self.assertEqual(rc, 0)
        self.assertIn("! 1 other months without a row", out)

    def test_cli_uncertain_faults_warn_and_keep_the_verdict(self):
        from datetime import date, timedelta
        def odd(text, *args):
            rc, out, err = self.run_cli(text, *(args or self.ARGS))
            self.assertIn(rc, (0, 1), err)
            self.assertEqual("! check the file" in out, bool(json.loads(self.run_cli(text, *(args or self.ARGS), "--json")[1])["check_file"]))
            return json.loads(self.run_cli(text, *(args or self.ARGS), "--json")[1])["check_file"]
        rows = [x.split(",") for x in self.table(self.months(114)).splitlines()[1:]]
        text = lambda rr: "d,t,n\n" + "".join(f"{d},{t},{n}\n" for d, t, n in rr)
        self.assertEqual(odd(text([(d, "a", n) for d, n in rows] + [("2023-08-31", "a", 180)])), ["2023-08-01"])  # another day
        types = [(d, t, n) for d, n in rows for t in "abcd"]
        self.assertEqual(odd(text([x for x in types if x[:2] != ("2023-08-01", "b")])), ["2023-08-01"])  # a type lacks its total
        self.assertEqual(odd(text([x for x in types if x[1] < "d" or x[0] > "2023-10"])),
                         ["2023-10-01", "2023-11-01", "2023-12-01"])  # a type is new
        weeks = [(str(date(2014, 1, 6) + timedelta(7 * i)), "a", 200) for i in range(530)]
        self.assertEqual(odd(text(weeks)), [])
        self.assertEqual(odd(text([x for x in weeks if x[0] not in ("2023-10-16", "2022-08-01")])), ["2022-08-01", "2023-10-01"])
        days = [date(2014, 1, 1) + timedelta(i) for i in range(3700)]
        sales = lambda gone: "d\n" + "".join(f"{d}\n" * 3 for d in days if not gone(d))
        args = ["--event", "2023-07-01", "--window", "6"]
        closed = lambda d: d.weekday() > 4 or (d.month, d.day) > (12, 23)
        self.assertEqual(odd(sales(closed), *args), [])
        self.assertEqual(odd(sales(lambda d: closed(d) or date(2023, 9, 4) < d < date(2023, 9, 19)), *args), ["2023-09-01"])

    def test_cli_a_fault_in_the_older_history_is_named(self):
        from datetime import date, timedelta
        rng = random.Random(9)
        days = [date(2014, 1, 1) + timedelta(i) for i in range(3652)]
        n = {d: rng.randint(18, 22) * (0.7 if d.year == 2023 else 1) for d in days}
        text = lambda gone: "d,n\n" + "".join(f"{d},{n[d]:g}\n" for d in days if not gone(d))
        args = ["--event", "2023-01-01", "--window", "6", "--count", "n"]
        self.assertNotIn("! check", self.run_cli(text(lambda d: False), *args)[1])
        for late, months in ((2018, (3, 4)), (2022, (9, 10))):  # long ago, and between the yardstick and the event
            rc, out, _ = self.run_cli(text(lambda d: d.year == late and d.month in months and d.day > 3), *args)
            self.assertIn(rc, (0, 1))
            self.assertIn(f"! check the file, the verdict may come from it: month of {late}-{months[0]:02d}-01, {late}-{months[1]:02d}-01 has", out)

    def test_cli_a_revised_total_beside_the_old_one_is_named(self):
        from datetime import date, timedelta
        weeks = [(date(2014, 1, 6) + timedelta(7 * i), 95 + i * 7 % 11) for i in range(521)]
        args = ["--event", "2023-01-01", "--window", "6", "--count", "n", "--json"]
        for again, want in (((), []), (("2023-02-13", "2023-04-17"), ["2023-02-01", "2023-04-01"]), (("2018-02-12",), ["2018-02-01"])):
            text = "d,n\n" + "".join(f"{d},{n}\n" + f"{d},{n + 1}\n" * (str(d) in again) for d, n in weeks)
            self.assertEqual(json.loads(self.run_cli(text, *args)[1])["check_file"], want)

    def test_cli_a_fall_to_nothing_is_a_change(self):
        rc, out, _ = self.run_cli(self.table(self.months(114, 0, 108)), "--event", "2024-01-01", "--count", "n", "--json")
        self.assertEqual((rc, json.loads(out)["after"], json.loads(out)["verdict"]), (1, 0, "change"))

    def test_cli_weeks_start_at_the_event(self):
        from datetime import date, timedelta
        rng, day = random.Random(5), date(2018, 1, 1)
        rows = "".join(f"{day + timedelta(i)}\n" for i in range(2200)
                       for _ in range(rng.randint(8, 12) if i < 2000 else rng.randint(5, 7)))
        rc, out, _ = self.run_cli("d\n" + rows, "--event", str(day + timedelta(2000)), "--every", "week", "--json")
        r = json.loads(out)
        self.assertEqual((rc, r["window"]), (1, 28))
        self.assertAlmostEqual(r["effect"], 0.6, delta=0.05)

    def test_cli_bad_input(self):
        ok = self.table(self.months(84))
        for text, args, word in (
                ("d,n\n", ["--event", "2021-01-01"], "no usable rows"),
                (ok, ["--event", "2021-13-01"], "--event"),
                (ok, ["--event", "2031-01-01"], "both sides"),
                (ok, ["--event", "2021-01-01", "--announced", "2021-02-01"], "--announced"),
                (ok, ["--event", "2021-01-01", "--window", "-1"], "--window"),
                ("d,n\n" + "2021-01-01,x\n2021-02-01,-4\n2021-03-01,nan\n", ["--event", "2021-01-01", "--count", "n"], "no usable rows"),
                (ok + "0021-01-01,5\n", ["--event", "2021-01-01", "--count", "n"], "wrong year")):
            rc, _, err = self.run_cli(text, *args)
            self.assertEqual(rc, 2, args)
            self.assertIn(word, err)


# harvestwright: paper 1905.03222 and lo-repeat-sales - 2026-12-12
class CqrRepeatTests(unittest.TestCase):
    def test_vei_flag_needs_ci_clear_of_range(self):
        s = {"n": 30, "median": 1.0, "cod": 10, "prd": 1.0, "vei": 12.0, "vei_ci": [5.0, 19.0], "vei_conf": 0.9}
        self.assertFalse([f for f in dw.ratio_flags(s) if "VEI" in f])
        s["vei_ci"] = [11.0, 13.0]
        self.assertIn("progressive", " ".join(dw.ratio_flags(s)))

    def test_conformal_cqr_widens_quantile_band(self):
        import tempfile, os
        with tempfile.TemporaryDirectory() as d:
            cal = os.path.join(d, "c.csv")
            with open(cal, "w", newline="") as f:
                f.write("y,lo,hi\n" + "".join(f"{i},{i - 1},{i + 1}\n" for i in range(9)) + "20,0,1\n")
            out = os.path.join(d, "o.csv")
            new = os.path.join(d, "n.csv")
            with open(new, "w", newline="") as f:
                f.write("lo,hi\n10,12\n")
            rc = dw.main(["conformal", cal, "--target", "y", "--lo", "lo", "--hi", "hi", "--alpha", "0.1",
                          "--new", new, "--out", out, "--json"])
            self.assertEqual(rc, 0)
            row = dw.load(out)[0]
            self.assertAlmostEqual(float(row["lo"]), 10 - 19)  # q = largest score (19) at n=10, alpha 0.1
            self.assertEqual(dw.main(["conformal", cal, "--target", "y", "--lo", "lo"]), 2)

    def test_rolling_q_per_group_lag_window_and_borrowing(self):
        d = dw.date
        cal = [(None, "a", 1.0)] * 50 + [(None, "b", 5.0)] * 50 + [(None, "c", 9.0)] * 3
        q, borrowed = dw.rolling_q(cal, [(None, "a", None), (None, "b", None), (None, "c", None)], 0.1, min_group=20)
        self.assertEqual((q, borrowed), ([1.0, 5.0, 5.0], {"c"}))
        # June rows see only what was known 60 days before 1 June: the April rows (score 7) are not published yet
        cal = [(d(2024, 1, 5), "a", 1.0)] * 30 + [(d(2024, 4, 5), "a", 7.0)] * 30
        new = [(d(2024, 6, 9), "a", None), (d(2024, 7, 9), "a", None)]
        self.assertEqual(dw.rolling_q(cal, new, 0.1, window=30, min_group=10, lag=60)[0], [1.0, 7.0])
        self.assertEqual(dw.rolling_q(cal, new, 0.1, window=30, min_group=10, lag=0)[0], [7.0, 7.0])
        # targets of the new rows count once published, never their own month's
        new = [(d(2024, 6, 9), "a", 3.0)] * 40 + [(d(2024, 9, 9), "a", 3.0)]
        q = dw.rolling_q(cal, new, 0.1, window=30, min_group=10, lag=60)[0]
        self.assertEqual((q[0], q[-1]), (1.0, 3.0))

    def test_rolling_q_window_never_picks_among_rows_of_one_date(self):
        d = dw.date
        scores = [i / 100 for i in range(100)]  # one month-dated batch: its 90% width is 0.9, the top 30 alone give 0.97
        new = [(d(2024, 6, 1), "a", None)]
        for order in (scores, scores[::-1]):  # a file sorted by price must not matter either
            cal = [(d(2023, 1, 1), "a", 50.0)] * 40 + [(d(2024, 3, 1), "a", s) for s in order]
            self.assertEqual(dw.rolling_q(cal, new, 0.1, window=30, min_group=10, lag=60)[0], [0.9])

    def test_rolling_q_feedback_moves_the_level_both_ways(self):
        d, rng = dw.date, random.Random(3)
        cal = [(d(2023, 12, 1), "a", rng.random()) for _ in range(200)]
        def last(scale, gamma):
            new = [(d(2024, m, 1 + i % 28), "a", scale * rng.random()) for m in range(1, 7) for i in range(100)]
            return dw.rolling_q(cal, new, 0.1, window=5000, lag=0, gamma=gamma)[0][-1]
        self.assertGreater(last(1.6, 0.3), last(1.6, 0.0))
        self.assertLess(last(0.5, 0.3), last(0.5, 0.0))
        self.assertFalse(math.isinf(last(50, 1.0)))

    def test_conformal_cli_per_group_and_date(self):
        with tempfile.TemporaryDirectory() as t:
            cal, new, out = Path(t, "c.csv"), Path(t, "n.csv"), Path(t, "o.csv")
            row = lambda m, i, g, w: f"2024-{m:02d}-{1 + i % 28:02d},{100 + w * (i % 10)},100,{g}\n"
            head = "d,y,p,g\n"
            cal.write_text(head + "".join(row(1, i, "a", 1) + row(1, i, "b", 9) for i in range(150)), encoding="utf-8")
            new.write_text(head + "".join(row(6, i, "a", 1) + row(6, i, "b", 9) for i in range(30))
                           + ",100,100,a\n2024-06-01,,100,b\n", encoding="utf-8")
            base = ["conformal", str(cal), "--new", str(new), "--target", "y", "--pred", "p", "--by", "g", "--out", str(out)]
            dw.main(base)
            plain = dw.load(str(out))
            self.assertEqual(plain[0]["hi"], plain[1]["hi"])  # one width for both groups
            self.assertEqual(dw.main(base + ["--per-group", "--date", "d", "--feedback", "0.1"]), 0)
            rows = dw.load(str(out))
            self.assertEqual((float(rows[0]["hi"]), float(rows[1]["hi"])), (109.0, 181.0))
            self.assertEqual((rows[-2]["hi"], float(rows[-1]["hi"])), ("", 181.0))  # no date; no target yet
            # nothing was known 60 days before the first calibration month: no interval, and never counted as covered
            self.assertEqual(dw.main(["conformal", str(cal), "--new", str(cal), "--target", "y", "--pred", "p",
                                      "--date", "d", "--out", str(out)]), 1)
            self.assertEqual({r["hi"] for r in dw.load(str(out))}, {""})
            for bad in (["--date", "nope"], ["--feedback", "0.1"], ["--date", "d", "--lag", "-1"], ["--date", "d", "--lag", "99999999"],
                        ["--date", "d", "--window", "0"], ["--date", "d", "--feedback", "nan"],
                        ["--per-group", "--lat", "p", "--lon", "p"]):
                self.assertEqual(dw.main(base + bad), 2, bad)
            self.assertEqual(dw.main(["conformal", str(cal), "--target", "y", "--pred", "p", "--per-group", "--by", "g"]), 2)

    def test_hedonic_recovers_coefficients_and_moran_flags_location(self):
        rng = random.Random(7)
        rows = []
        for i in range(300):
            la, lo = 36.1 + rng.random() * 0.1, -86.8 + rng.random() * 0.1
            sq, age = rng.uniform(1000, 3000), rng.randint(0, 60)
            lp = 11 + 0.0004 * sq - 0.005 * age + 0.3 * math.sin((lo + 86.8) * 300) + rng.gauss(0, 0.02)
            rows.append({"id": i, "lat": la, "lon": lo, "sqft": sq, "age": age, "price": math.exp(lp)})
        h = dw.hedonic(rows, "price", ["sqft", "age"], (), "lat", "lon", 6, 99, 1)
        self.assertAlmostEqual(h["coef"]["sqft"]["b"], 0.0004, delta=0.00005)
        self.assertLess(h["moran"]["p"], 0.05)
        flat = [dict(r, price=math.exp(11 + 0.0004 * r["sqft"] - 0.005 * r["age"] + rng.gauss(0, 0.05))) for r in rows]
        self.assertGreater(dw.hedonic(flat, "price", ["sqft", "age"], (), "lat", "lon", 6, 99, 1)["moran"]["p"], 0.05)

    # harvestwright: book sergio-rey-dani-arribas-bel-levi (Geographic Data Science with Python) - 2026-12-22
    def test_knn_equals_brute_force(self):
        rng = random.Random(11)
        town = [(rng.gauss(0, 1), rng.gauss(0, 1)) for _ in range(150)] + [(rng.gauss(30, .1), rng.gauss(-8, .1)) for _ in range(80)]
        sets = [town + town[:20], [(i * 1.0, 0.0) for i in range(40)], [(2.0, 3.0)] * 12, [(0.0, 0.0), (500.0, 0.0), (500.0, 1.0)]]
        for pts in sets:
            own = [i // 3 for i in range(len(pts))]
            keep = [i % 4 != 0 for i in range(len(pts))]
            for k in (1, 5, 16):
                for o, m in ((None, None), (own, None), (own, keep)):
                    want = [[j for _, j in sorted(((x - a) ** 2 + (y - b) ** 2, j) for j, (a, b) in enumerate(pts) if j != i
                                                  and (o is None or o[j] != o[i]) and (m is None or m[j]))[:k]] for i, (x, y) in enumerate(pts)]
                    self.assertEqual(dw.knn(pts, k, o, m), want)
        self.assertEqual(dw.knn([(0, 0), (1, 1)], 3, None, [False, False]), [[], []])

    def _town(self, seed, hidden, n=400):
        """Homes on a map whose price holds a location premium no column shows, with ten real bargains in dear streets."""
        rng = random.Random(seed)
        rows = []
        for i in range(n):
            la, lo = 41.8 + rng.random() * 0.06, -87.9 + rng.random() * 0.08
            dear = math.tanh((lo + 87.86) * 120)
            size = rng.uniform(1000, 3000)
            lp = 11 + 0.0004 * size + hidden * dear + rng.gauss(0, 0.08)
            rows.append({"id": f"h{i}", "lat": la, "lon": lo, "size": size, "wall": "brick" if i % 3 else "wood", "lp": lp, "dear": dear})
        cheap = [r for r in rows if r["dear"] > 0.9][:10]
        for r in cheap:
            r["lp"] -= 0.35
        for r in rows:
            r["price"] = round(math.exp(r.pop("lp")))
        return rows, {r["id"] for r in cheap}

    def test_area_step_finds_the_bargains_a_plain_fit_misses(self):
        rows, cheap = self._town(3, 0.4)
        found = {}
        for area in (0, 16):
            h = dw.hedonic(rows, "price", ["size"], ["wall"], "lat", "lon", 8, 99, 0, area, "id")
            found[area] = len(cheap & {r["id"] for r, _ in sorted(h["rows"], key=lambda p: p[1])[:10]})
        self.assertLessEqual(found[0], 2)
        self.assertGreaterEqual(found[16], 8)  # a home on the cheap side of a sharp border still looks like one
        seen = h["area"]["unseen"]
        self.assertLess(seen["area"]["median_error_pct"], 0.5 * seen["plain"]["median_error_pct"])
        self.assertGreater(h["moran"]["p_ranks"], 0.05)
        self.assertEqual(h["terms"][-1], "area size")

    def test_area_step_cli(self):
        with tempfile.TemporaryDirectory() as d:
            f, out = Path(d, "s.csv"), Path(d, "o.csv")
            def run(rows, *more):
                dw.write_rows(str(f), rows)
                buf = io.StringIO()
                with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
                    code = dw.main(["hedonic", str(f), "--target", "price", "--x", "size", "--key", "id", *more])
                return code, buf.getvalue()
            at = ["--lat", "lat", "--lon", "lon"]
            rows, _ = self._town(3, 0.4)
            code, text = run(rows, *at)
            self.assertEqual(code, 1)
            self.assertIn("run again with --area", text)
            self.assertIn("standard errors above are too small", text)  # up to 6 times too small on real sales
            code, text = run(rows, *at, "--area", "--out", str(out))
            self.assertEqual(code, 0, text)
            self.assertIn("rows the model has not seen are off by", text)
            self.assertIn("passes almost by itself", text)  # subtracting the neighbours' error leaves no pattern to find
            r = dw.load(str(out))[0]
            self.assertAlmostEqual(math.log(float(r["price"]) / float(r["fitted"])), float(r["pricing_error"]), places=3)
            self.assertIn("area_error", r)
            flat, _ = self._town(4, 0.0)
            code, text = run(flat, *at, "--area", "4")
            self.assertEqual(code, 1)
            self.assertIn("the area step does not help here", text)
            self.assertGreaterEqual(dw.hedonic(flat, "price", ["size"], [], "lat", "lon", 8, 99, 0, 4, "id")["moran"]["p_ranks"], 0.05)
            for more, why in ((["--area"], "needs --lat and --lon"), ([*at, "--area", "1"], "2 or more"), ([*at, "--area", "80"], "at least 480 usable rows")):
                code, text = run(rows, *more)
                self.assertEqual(code, 2)
                self.assertIn(why, text)
            code, text = run([dict(r, id="same") for r in rows], *at, "--area")
            self.assertEqual(code, 2)
            self.assertIn("must name one home", text)
            for more, why in ((["--k", "0"], "--k must be 1 or more"), (["--perms", "0"], "--perms must be 20 or more"), (["--perms", "-5"], "--perms must be"),
                              (["--key", "nope"], "no column nope"), (["--x", "size,typo", "--cat", "wal"], "no column typo, wal")):
                code, text = run(rows, *at, *more)
                self.assertEqual(code, 2, text)
                self.assertIn(why, text)
            for wrong in ({"lat": "1e300"}, {"lat": 500}, {"lon": 1e6}):  # one impossible place costs one row, not the run
                code, text = run([dict(rows[0], **wrong), *rows[1:]], *at, "--area")
                self.assertEqual(code, 0, text)
                self.assertIn("(1 skipped: blank or impossible values)", text)

    def test_unseen_check_does_not_credit_the_area_step_with_recentring(self):
        rng = random.Random(12)  # no location at all; skewed errors, so their median is not their mean
        for seed in range(4):
            rows, _ = self._town(20 + seed, 0.0, 600)
            for r in rows:
                r["price"] = round(math.exp(11 + 0.0004 * r["size"] + 0.5 * rng.expovariate(1)))
            u = dw.hedonic(rows, "price", ["size"], [], "lat", "lon", 8, 49, 0, 16, "id")["area"]["unseen"]
            self.assertGreater(u["area"]["median_error_pct"], u["plain"]["median_error_pct"])

    def test_area_step_leaves_out_columns_about_the_place(self):
        rows, _ = self._town(5, 0.4)
        rows[7]["wall"] = "straw"  # one row holds this level, so the folds that test it cannot learn it
        for r in rows:
            r["far"] = abs(r["lon"] + 87.9) * 80
        h = dw.hedonic(rows, "price", ["size", "far"], ["wall"], "lat", "lon", 8, 49, 0, 16, "id")
        self.assertIn("area size", h["terms"])
        self.assertNotIn("area far", h["terms"])
        self.assertEqual(set(h["area"]["unseen"]), {"plain", "area"})

    def test_coordinates_as_columns_do_not_overflow(self):
        rows, _ = self._town(6, 0.4)
        for r in rows:
            r["price"] = round(math.exp(math.log(r["price"]) + 25 * (r["lon"] + 87.9)))
        h = dw.hedonic(rows, "price", ["size", "lat", "lon"])
        self.assertGreater(h["coef"]["intercept"]["b"], 700)
        self.assertIsNone(h["coef"]["intercept"]["pct_per_unit"])

    def test_location_is_seen_through_wild_prices(self):
        rng = random.Random(8)
        pts = [(rng.random() * 10, rng.random() * 10) for _ in range(600)]
        near = dw.knn(pts, 8)
        err = [0.08 * math.sin(x) + rng.gauss(0, 0.12) + (rng.choice([-3, 3]) if rng.random() < 0.05 else 0) for x, _ in pts]
        self.assertGreater(dw.morans_i(err, near, 199, 0)["p"], 0.05)
        self.assertLess(dw.morans_i(dw.ranks(err), near, 199, 0)["p"], 0.05)

    def test_debias_weights_surrogate(self):
        w = dw.debias_weights([100.0, 1000.0, 10000.0], 1.0)
        self.assertAlmostEqual(w[1], 1.0)
        self.assertAlmostEqual(w[0], 1 + math.log(10) ** 2)
        self.assertEqual(dw.debias_weights([5.0, 50.0], 0.0), [1.0, 1.0])

    def test_kaplan_meier_no_censoring_matches_empirical(self):
        km = dw.kaplan_meier([1, 2, 3, 4, 5, 6], [1] * 6)
        self.assertEqual([round(r["s"], 4) for r in km["curve"]], [0.8333, 0.6667, 0.5, 0.3333, 0.1667, 0.0])
        self.assertEqual(km["median"], 3)

    def test_kaplan_meier_recovers_censored_median(self):
        rng = random.Random(7)
        t, e = [], []
        for _ in range(2000):
            a, c = rng.expovariate(1 / 40), rng.expovariate(3 / 280)
            t.append(min(a, c)); e.append(int(a <= c))
        km = dw.kaplan_meier(t, e)
        true = 40 * math.log(2)
        self.assertLess(abs(km["median"] - true), 3)
        self.assertLessEqual(km["median_lo"], km["median"]); self.assertLessEqual(km["median"], km["median_hi"])
        naive = statistics.median([x for x, y in zip(t, e) if y])
        self.assertLess(naive, true - 5)

    def test_logrank_separates_different_rates(self):
        rng = random.Random(2)
        a = [rng.expovariate(1 / 20) for _ in range(200)]
        b = [rng.expovariate(1 / 40) for _ in range(200)]
        _, p = dw.logrank(a, [1] * 200, b, [1] * 200)
        self.assertLess(p, 0.001)
        _, p2 = dw.logrank(a[:100], [1] * 100, a[100:], [1] * 100)
        self.assertGreater(p2, 0.01)

    def test_profile_flags_wide_year_columns(self):
        rows = [{"id": str(i), "2019": "1", "2020": "2", "2021": "3", "Q1_2024": "4"} for i in range(5)]
        self.assertEqual(dw.profile(rows)["wide"], ["2019", "2020", "2021", "Q1_2024"])
        self.assertNotIn("wide", dw.profile([{"id": "1", "price": "2", "year": "2020"}]))

    def test_unsmooth_inverts_known_filter(self):
        rng = random.Random(3)
        true = [rng.gauss(0, 0.1) for _ in range(50)]
        sm, prev = [], true[0]
        for v in true:
            prev = 0.5 * v + 0.5 * prev
            sm.append(prev)
        a, _, u = dw.unsmooth(sm, 0.5)
        for got, want in zip(u, true[1:]):
            self.assertAlmostEqual(got, want, places=9)

    def test_qreg_line_finds_tail_slopes(self):
        rng = random.Random(5)
        x = [rng.uniform(0, 1) for _ in range(800)]
        y = [1 + (1.5 - xi) * rng.gauss(0, 1) for xi in x]
        lo, hi = dw.qreg_line(x, y, 0.1)[1], dw.qreg_line(x, y, 0.9)[1]
        self.assertGreater(lo, 0.9)
        self.assertLess(hi, -0.9)

    def test_repeat_index_recovers_known_path(self):
        idx = [100, 110, 121, 115]
        sales = []
        for h in range(40):
            base = 1000 * (1 + h)
            a, b = h % 4, (h + 1 + h // 4) % 4
            if a == b:
                continue
            for t in (a, b):
                sales.append((h, f"2024-{3 * t + 1:02d}-01", base * idx[t] / 100))
        r = dw.repeat_index(sales, "quarter")
        for got, want in zip(r["index"].values(), idx):
            self.assertAlmostEqual(got, want, places=6)
        self.assertIn("error", dw.repeat_index([(1, "2024-01-01", 5), (1, "2024-04-01", 6),
                                                (2, "2024-07-01", 5), (2, "2024-10-01", 6)], "quarter"))

    @staticmethod
    def market(rng, homes, error):
        """A known log price path over 24 quarters and two sales of each home; error(years between) is each pair's noise."""
        path = [0.0]
        for _ in range(23):
            path.append(path[-1] + rng.gauss(0.01, 0.02))
        sales = []
        for h in range(homes):
            a, b = sorted(rng.sample(range(24), 2))
            for q, e in ((a, 0.0), (b, rng.gauss(0, error((b - a) / 4)))):
                sales.append((h, f"{2015 + q // 4}-{3 * (q % 4) + 1:02d}-01", 1000 * math.exp(path[q] + e)))
        return path, sales

    def ask(self, columns, rows, command, *more):
        """Run one command on these rows; (exit code, printed text)."""
        with tempfile.TemporaryDirectory() as d, contextlib.redirect_stdout(io.StringIO()) as out:
            f = Path(d) / "f.csv"
            f.write_text("\n".join([columns] + [",".join(str(v) for v in r) for r in rows]) + "\n", encoding="utf-8")
            code = dw.main([command, str(f), *more])
        return code, out.getvalue()

    def test_repeat_index_errors_cover_the_truth(self):
        """The true change should lie within two standard errors about 95% of the time, and the noise share should match."""
        inside, total, said, true = 0, 0, [], []
        for seed in range(12):
            path, sales = self.market(random.Random(seed), 500, lambda years: 0.15)
            r = dw.repeat_index(sales, "quarter")
            step = [math.log(1 + v) for v in r["change"].values()]
            miss = [a - (y - x) for a, x, y in zip(step, path, path[1:])]
            inside += sum(abs(e) < 2 * se for e, se in zip(miss, r["change_se"].values()))
            total += len(miss)
            said.append(r["noise_share"])
            true.append(min(1, statistics.fmean([e * e for e in miss]) / statistics.variance(step)))
        self.assertTrue(0.92 < inside / total < 0.98, inside / total)
        self.assertAlmostEqual(statistics.fmean(said), statistics.fmean(true), delta=0.1)
        steady = dw.repeat_index(self.market(random.Random(1), 500, lambda years: 0.001)[1], "quarter")
        self.assertLess(steady["noise_share"], 0.01)

    def test_weighted_index_is_not_run_by_a_few_pairs(self):
        """Quick resales can be the noisy ones. The fitted variance then falls below zero for long gaps, which used to hand
        a few pairs all of the weight."""
        plain, weighted = [], []
        for seed in range(6):
            path, sales = self.market(random.Random(seed), 500, lambda years: 0.35 if years < 2 else 0.03)
            for out, w in ((plain, False), (weighted, True)):
                r = dw.repeat_index(sales, "quarter", w)
                out += [math.log(1 + v) - (y - x) for v, x, y in zip(r["change"].values(), path, path[1:])]
                self.assertLess(max(r["change_se"].values()), 0.2)
        rms = lambda e: math.sqrt(statistics.fmean([v * v for v in e]))
        self.assertLess(rms(weighted), rms(plain))

    def test_repeat_says_when_changes_are_mostly_error(self):
        for noise, flagged in ((0.3, range(8, 11)), (0.001, range(1))):  # of ten markets
            marks = 0
            for seed in range(10):
                _, sales = self.market(random.Random(seed), 500, lambda years: noise)
                code, out = self.ask("id,date,price", sales, "repeat", "--id", "id", "--date", "date", "--price", "price")
                self.assertEqual(code, 0)
                self.assertIn("of the swing between periods is estimation error", out)
                marks += "! about" in out
            self.assertIn(marks, flagged)

    @staticmethod
    def two_sides(rng, east_rate=0.10, west_rate=0.0, east_homes=900, west_homes=100, noise=0.05):
        """Two sides of a city, four areas each, over eight years. East gains east_rate a year and trades more."""
        rows = []
        for side, rate, homes, lon in (("e", east_rate, east_homes, 0.0), ("w", west_rate, west_homes, 1.0)):
            for h in range(homes):
                k = h % 4
                a, b = sorted(rng.sample(range(8), 2))
                rows += [(f"{side}{h}", f"{2015 + t}-06-01", round(1e5 * math.exp(rate * t + rng.gauss(0, noise)), 2), f"{side}{k}",
                          40 + k / 100, -80 + lon) for t in (a, b)]
        return rows

    def by_area(self, rows, *more, weights=None):
        """`repeat --by area` on these rows, yearly, as (exit code, JSON or text)."""
        with tempfile.TemporaryDirectory() as d:
            if weights is not None:
                w = Path(d) / "w.csv"
                w.write_text("area,weight\n" + "".join(f"{k},{v}\n" for k, v in weights), encoding="utf-8")
                more += ("--weights", str(w))
            code, out = self.ask("id,date,price,area,lat,lon", rows, "repeat", "--id", "id", "--date", "date", "--price", "price",
                                 "--by-period", "year", "--by", "area", *more)
        return code, json.loads(out) if "--json" in more else out

    def test_repeat_by_area_total_follows_size_not_sales(self):
        """Half the homes stand in the west, a tenth of the sales happen there: the total must sit halfway."""
        rows = self.two_sides(random.Random(3))
        size = [(f"{s}{k}", 100) for s in "ew" for k in range(4)]
        code, r = self.by_area(rows, "--lat", "lat", "--lon", "lon", "--min-half", "10", "--json", weights=size)
        self.assertEqual(code, 0)
        self.assertAlmostEqual(math.log(r["total"]["2022"] / 100), 0.35, delta=0.04)  # half of 0.70 and half of 0
        self.assertGreater(math.log(r["pooled"]["2022"] / 100), 0.55)
        self.assertGreater(r["areas"]["w0"]["steps_shared"], 0)  # thin, joined to its own side and not to the east
        self.assertAlmostEqual(r["areas"]["w0"]["index"]["2022"], 100, delta=8)
        self.assertAlmostEqual(math.log(r["areas"]["e0"]["index"]["2022"] / 100), 0.70, delta=0.05)

    def test_repeat_by_area_of_one_area_is_the_pooled_index(self):
        rows = [(*r[:3], "all", *r[4:]) for r in self.two_sides(random.Random(4))]
        _, r = self.by_area(rows, "--json", weights=[("all", 7)])
        plain = dw.repeat_index([r[:3] for r in rows], "year")
        for t, v in plain["index"].items():
            self.assertAlmostEqual(r["total"][t], v, places=6)
        for t, v in plain["change_se"].items():
            self.assertAlmostEqual(r["total_se"][t], v, places=9)

    def test_repeat_by_area_error_covers_the_truth(self):
        inside = n = 0
        for seed in range(12):
            _, r = self.by_area(self.two_sides(random.Random(seed), west_homes=400), "--lat", "lat", "--lon", "lon", "--json",
                                weights=[(f"{s}{k}", 1) for s in "ew" for k in range(4)])
            v = [math.log(x) for x in r["total"].values()]
            for x, y, se in zip(v, v[1:], r["total_se"].values()):
                inside += abs(y - x - 0.05) < 2 * se
                n += 1
        self.assertTrue(0.88 < inside / n <= 1, inside / n)

    def test_repeat_by_area_error_counts_shared_pairs(self):
        """Without coordinates thin areas take the market's change, which holds the other areas' pairs as well."""
        inside = n = 0
        for seed in range(60):
            rng = random.Random(seed)
            homes = [(f"{a}-{h}", f"a{a}") for a in range(12) for h in range(400 if a > 9 else 60)]
            sales = [(h, f"{2015 + t}-06-01", math.exp(0.05 * t + rng.gauss(0, 0.1))) for h, _ in homes for t in rng.sample(range(6), 2)]
            r = dw.area_index(sales, dict(homes), {}, "year", 40, {f"a{a}": 400 if a > 9 else 60 for a in range(12)})
            v = [math.log(x) for x in r["total"].values()]
            inside += sum(abs(y - x - 0.05) < 1.96 * se for x, y, se in zip(v, v[1:], r["total_se"].values()))
            n += 5
        self.assertTrue(0.92 < inside / n < 0.98, inside / n)

    def test_repeat_reads_dates_with_and_without_dashes(self):
        iso = [("a", "2010-06-15", 100), ("a", "2012-11-15", 121), ("b", "2010-06-20", 100), ("b", "2011-02-20", 110),
               ("c", "2011-02-01", 100), ("c", "2012-11-02", 110)]
        for by in ("year", "quarter", "month"):
            want = dw.repeat_index(iso, by, True)
            for form in (lambda d: d.replace("-", ""), lambda d: d[:7].replace("-", ""), lambda d: d.replace("-", "/"),
                         lambda d: d.replace("-0", "-"), lambda d: d.replace("-", "") + "120000"):
                self.assertEqual(dw.repeat_index([(h, form(d), p) for h, d, p in iso], by, True), want)
        for d in ("2010", "2010-13-01", "2010-00-00", "2010167"):
            self.assertEqual(dw._period(d, "year"), "2010")
        self.assertEqual(dw._period("2010", "quarter"), "2010-Q1")
        for d, by in (("06/15/2010", "year"), ("40344", "year"), ("20101301", "quarter"), ("2010-13", "month")):
            self.assertRaises(ValueError, dw._period, d, by)

    def test_repeat_by_area_without_coordinates_uses_the_whole_market(self):
        rows = [(*r[:4], "", "") for r in self.two_sides(random.Random(3))]
        _, r = self.by_area(rows, "--json")
        self.assertNotIn("total", r)
        self.assertGreater(r["areas"]["w0"]["index"]["2022"], 150)
        self.assertIn("give --lat and --lon", self.by_area(rows)[1])

    def test_repeat_by_area_says_what_it_leaves_out(self):
        rows = self.two_sides(random.Random(5)) + [("x", "2015-01-01", 5, "", "", ""), ("x", "2018-01-01", 6, "", "", "")]
        code, out = self.by_area(rows, "--lat", "lat", "--lon", "lon", weights=[("e0", 1), ("nowhere", 1)])
        self.assertEqual(code, 1)
        self.assertIn("50.0% of the total size lies in areas with no sale", out)
        self.assertIn("7 areas have no size", out)
        self.assertIn("2 rows name no area", out)
        with contextlib.redirect_stderr(io.StringIO()):
            for bad in ([("e0", -1)], [("e0", "nan")], [("e0", 1), ("e0", 2)], [("other", 1)], [("e0", 0)]):
                self.assertEqual(self.by_area(rows, weights=bad)[0], 2, bad)
            for more in (["--lat", "lat"], ["--weighted"], ["--min-half", "0"]):
                self.assertEqual(self.by_area(rows, *more)[0], 2, more)
            self.assertEqual(self.by_area([], "--json")[0], 2)
        self.assertEqual(self.by_area(rows[:2], "--json")[0], 1)  # one home: an index, marked thin

    def test_unsmooth_tells_noise_from_smoothing(self):
        rng = random.Random(4)
        level, seen = 0.0, [0.0]
        for _ in range(80):
            level += rng.gauss(0.01, 0.01)
            seen.append(level + rng.gauss(0, 0.03))
        noisy = [(b - a,) for a, b in zip(seen, seen[1:])]
        code, out = self.ask("ret", noisy, "unsmooth", "--col", "ret")
        self.assertEqual(code, 2)
        self.assertIn("undo each other", out)
        r = json.loads(self.ask("ret", noisy, "unsmooth", "--col", "ret", "--json")[1])
        self.assertEqual((r["finding"], r["a"]), ("noise", None))
        self.assertAlmostEqual(r["level_error"], 0.03, delta=0.007)
        self.assertLess(r["sd_without_error"], r["sd"] / 2)
        calm = [(rng.gauss(0, 0.02) + (0.002 if i % 2 else -0.002),) for i in range(60)]
        code, out = self.ask("ret", calm, "unsmooth", "--col", "ret", "--json")
        self.assertEqual((code, json.loads(out)["finding"]), (2, "no smoothing"))
        self.assertEqual(self.ask("ret", noisy, "unsmooth", "--col", "ret", "--a", "0.3")[0], 0)  # a given weight still filters
        for extra in ((), ("--a", "0.3")):  # returns that never change divided by zero
            with contextlib.redirect_stderr(io.StringIO()) as err:
                self.assertEqual(self.ask("ret", [(0.01,)] * 8, "unsmooth", "--col", "ret", *extra)[0], 2)
            self.assertIn("never change", err.getvalue())

    def test_help_lists_every_command_in_words(self):
        with contextlib.redirect_stdout(io.StringIO()) as out, self.assertRaises(SystemExit):
            dw.main(["--help"])
        self.assertNotIn("option_strings", out.getvalue())
        self.assertEqual(out.getvalue().count("90% ranges"), 2)

    def spar_rows(self, sd=0.2, seed=4):
        """Sales of 2019-21 in two areas: values 20% under the market in b, prices up 10% a year in a and 20% in b."""
        rng = random.Random(seed)
        rows = []
        for year in (2019, 2020, 2021):
            for i in range(300):
                area, value = "ab"[i % 2], round(rng.lognormvariate(12 + 0.4 * (year - 2019), 0.5))  # dearer homes sell later
                g = (0.1 if area == "a" else 0.2) * (year - 2019) + (0.2 if area == "b" else 0.0)
                rows.append((f"{year}-{i}", f"{year}-{i % 12 + 1:02d}-15", round(value * math.exp(g + rng.gauss(0, sd))), value, area))
        return rows

    def test_spar_finds_the_trend_of_each_area_without_repeat_sales(self):
        args = ("spar", "--price", "price", "--value", "av", "--date", "date", "--id", "id", "--by", "area", "--json")
        code, out = self.ask("id,date,price,av,area", self.spar_rows(), *args)
        r = json.loads(out)
        self.assertEqual((code, r["periods"]), (0, ["2019", "2020", "2021"]))
        self.assertAlmostEqual(math.log(r["index"]["2021"] / 100), 0.3, delta=0.06)  # the median price rose by about 1.1
        self.assertAlmostEqual(math.log(r["areas"]["a"]["index"]["2021"] / 100), 0.2, delta=0.06)
        self.assertAlmostEqual(math.log(r["areas"]["b"]["index"]["2021"] / 100), 0.4, delta=0.06)

    def test_spar_refuses_two_rolls_and_flags_values_set_from_prices(self):
        args = ("spar", "--price", "price", "--value", "av", "--date", "date", "--id", "id")
        two = [(f"h{i}", f"{y}-01-01", 100000 + 9 * i, 100000 + 20000 * (y - 2020)) for i in range(30) for y in (2020, 2021)]
        with contextlib.redirect_stderr(io.StringIO()) as err:
            self.assertEqual(self.ask("id,date,price,av", two, *args)[0], 2)
        self.assertIn("more than one assessed value", err.getvalue())
        chased = [(f"{y}-{i}", f"{y}-01-01", 90000 + 777 * i + 5000 * (y - 2020), 90000 + 777 * i + 5000 * (y - 2020)) for i in range(30) for y in (2020, 2021)]
        code, out = self.ask("id,date,price,av", chased, *args)
        self.assertEqual(code, 1)
        self.assertIn("set from the sale prices", out)
        exact = [(i, d, round(p * (1.1 if d > "2021" else 1), 2), v) for i, d, p, v in chased]  # no noise, but the ratio moves
        self.assertEqual(self.ask("id,date,price,av", exact, *args)[0], 0)
        for n in (2, 5, 19):  # a plain copy shows in few sales a period too, and dates may come without dashes
            few = [(f"{y}-{i}", f"{y}0501", 90000 + 7770 * i + 9000 * (y - 2019), 90000 + 7770 * i + 9000 * (y - 2019)) for i in range(n) for y in (2019, 2020, 2021)]
            code, out = self.ask("id,date,price,av", few, *args)
            self.assertEqual(code, 1)
            self.assertIn("many sales in 2019, 2020, 2021 have one and the same ratio", out)
        rng = random.Random(4)  # honest values and prices, both rounded to 10,000, are no copy
        homes = [(f"{y}-{i}", y, rng.lognormvariate(12, 0.4)) for y in (2019, 2020, 2021) for i in range(19)]
        honest = [(i, f"{y}-05-01", round(t * 1.1 ** (y - 2019) * rng.lognormvariate(0, 0.15), -4), round(t, -4)) for i, y, t in homes]
        self.assertEqual(self.ask("id,date,price,av", honest, *args)[0], 0)
        bad = [("a", "20191301", 1e5, 1e5), ("b", "20200101", 1e5, 1e5)]
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(self.ask("id,date,price,av", bad, *args)[0], 2)

    def test_spar_odd_rows(self):
        cols, rows = "id,date,price,av,area", self.spar_rows()
        args = ("spar", "--price", "price", "--value", "av", "--date", "date", "--id", "id", "--by", "area", "--json")
        clean = json.loads(self.ask(cols, rows, *args)[1])
        odd = rows + rows[:5] + [("x", "2020-01-01", p, v, "a") for p, v in ((0, 5), ("nan", 5), ("inf", 5), (-3, 5), (5, 0), (5, ""))] + [("y", "", 5, 5, "a")]
        r = json.loads(self.ask(cols, odd, *args)[1])
        self.assertEqual((r["index"], r["areas"]), (clean["index"], clean["areas"]))
        self.assertEqual(sum(r["left_out"].values()), 12)
        with contextlib.redirect_stderr(io.StringIO()):
            for bad in ([("x", "01/02/2021", 5, 5, "a")], [("x", "2021-13-01", 5, 5, "a")]):
                self.assertEqual(self.ask(cols, rows + bad, *args)[0], 2)
            self.assertEqual(self.ask(cols, [], *args)[0], 2)
            self.assertEqual(self.ask(cols, rows[:300], *args)[0], 2)  # one period
            self.assertEqual(self.ask(cols, rows, *args, "--shrink", "-1")[0], 2)

    def test_spar_area_without_sales_in_a_period_follows_the_market(self):
        rows = [r for r in self.spar_rows() if not (r[4] == "b" and r[1] < "2020")]
        r = json.loads(self.ask("id,date,price,av,area", rows, "spar", "--price", "price", "--value", "av", "--date", "date", "--by", "area", "--json")[1])
        self.assertEqual(r["areas"]["b"]["count"]["2019"], 0)
        alone = json.loads(self.ask("id,date,price,av,area", rows, "spar", "--price", "price", "--value", "av", "--date", "date", "--by", "area", "--shrink", "1e9", "--json")[1])
        self.assertAlmostEqual(alone["areas"]["b"]["index"]["2021"], alone["index"]["2021"], places=2)


class IndexTests(unittest.TestCase):
    def test_build_new_history_seen_and_rebuild(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d) / "runs"
            for run, rows in (("2026-01-01", [("a", "1"), ("b", "2")]),
                              ("2026-02-01", [("a", "1"), ("c", "3")]),
                              ("2026-03-01", [("a", "9"), ("b", "2"), ("d", "4")])):
                (root / run / "sub").mkdir(parents=True)
                (root / run / "sub" / "out.csv").write_text(
                    "id,v\n" + "".join(f"{k},{v}\n" for k, v in rows) + ",orphan\n", encoding="utf-8")
            db = str(Path(d) / "idx.sqlite")
            r = dw.index_build(str(root), db, ["id"])
            self.assertEqual((r["runs"], r["rows"], r["skipped_no_key"]), (3, 7, 3))
            self.assertEqual([x["key"] for x in dw.index_new(db, "2026-01-01")["new"]], ["c", "d"])
            self.assertEqual(dw.index_new(db, "2026-03-01")["new"], [])
            h = dw.index_history(db, "a")
            self.assertEqual([x["changed"] for x in h], [[], [], ["v"]])
            b = dw.index_history(db, "b")
            self.assertEqual([x["present"] for x in b], [True, False, True])
            self.assertEqual(b[2]["changed"], [])  # compared with the last run it was present in
            self.assertEqual(dw.main(["index", "seen", db, "zz"]), 1)
            self.assertEqual(dw.main(["index", "seen", db, "--show", "5", "a"]), 0)  # keys after an option
            self.assertEqual(dw.index_build(str(root), db, ["id"])["rows"], 7)  # rebuild replaces
            with self.assertRaises(ValueError):
                dw.index_new(db, "nope")


class HazardTests(unittest.TestCase):
    def test_spread_hazard(self):
        import argparse, io, contextlib
        a = argparse.Namespace(spread=200.0, bps=True, recovery=0.4, years="5", json=True)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            dw.cmd_hazard(a)
        out = json.loads(buf.getvalue())
        self.assertAlmostEqual(out["lambda"], 0.033333, places=6)
        self.assertAlmostEqual(out["p_event"]["5"], 0.153518, places=5)


def flow(days=400, start="2025-01-01", last="2026-01-31", waits=((0, 50), (5, 30), (40, 20))):
    """Rows per (event day, arrival day): every day the same, half of them days late; the file as of `last`."""
    first, last = (datetime.date.fromisoformat(d).toordinal() for d in (start, last))
    return {(e, e + w): n for e in range(first, first + days) for w, n in waits if e + w <= last}


class LateTests(unittest.TestCase):
    def day(self, iso):
        return datetime.date.fromisoformat(iso).toordinal()

    def run_cli(self, text, *args):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "x.csv"
            f.write_text(text, encoding="utf-8")
            out, err = io.StringIO(), io.StringIO()
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                code = dw.main(["late", str(f), "--event", "e", "--arrived", "a", *args])
            return code, out.getvalue(), err.getvalue()

    def csv(self, pairs, e=str, a=str):
        iso = datetime.date.fromordinal
        return "e,a\n" + "".join(f"{e(iso(x))},{a(iso(y))}\n" * n for (x, y), n in pairs.items())

    def test_known_answer_for_a_steady_flow(self):
        r = dw.late(flow(), "week")
        last = r["periods"][-1]
        self.assertEqual((last["period"], last["age_days"], last["seen"]), ("2026-01-19", 6, 560))
        self.assertAlmostEqual(last["share_in"], 0.8)
        for k in ("expected", "low", "high"):
            self.assertAlmostEqual(last[k], 700)
        self.assertEqual(r["days_to_enough"], 39)  # six of the seven days need their rows of 40 days later
        self.assertEqual(r["waits"], {0.5: 0, 0.9: 40, 0.95: 40})
        self.assertEqual(r["so_far"], {"period": "2026-01-26", "days": 6, "of": 7, "seen": 330})
        self.assertFalse(r["in"])

    def test_a_rise_that_the_bare_count_shows_as_a_fall(self):
        pairs = {(e, a): n * (1.1 if e >= self.day("2026-01-19") else 1) for (e, a), n in flow().items()}
        old, new = dw.late(pairs, "week", show=8)["periods"][0::7]
        self.assertGreater(old["seen"], new["seen"])
        self.assertAlmostEqual(new["seen"] / old["same_age"], 1.1)
        self.assertAlmostEqual(new["expected"] / old["expected"], 1.1)

    def test_one_odd_week_does_not_bend_the_estimate(self):
        pairs = flow()
        for e in range(self.day("2025-11-03"), self.day("2025-11-10")):
            pairs[e, e + 45] = 5000  # dates known only to the year, or a backfill
        self.assertAlmostEqual(dw.late(pairs, "week")["periods"][-1]["expected"], 700)

    def test_an_earlier_day_sees_only_what_had_arrived(self):
        t = self.day("2025-12-10")
        pairs = flow()
        pairs[t - 9, t + 3] = 999
        then = dw.late({p: n for p, n in pairs.items() if p[1] <= t}, "week", t)
        now = dw.late(pairs, "week", t)
        self.assertGreater(now.pop("after"), then.pop("after"))
        self.assertEqual(then, now)

    def test_the_range_holds_most_final_counts(self):
        rng, pairs = random.Random(5), dw.Counter()
        for e in range(self.day("2024-01-01"), self.day("2026-02-01")):
            for _ in range(rng.randrange(20, 40)):
                pairs[e, e + int(rng.expovariate(1 / 12))] += 1
        held = tried = 0
        for q in range(dw.period_of(self.day("2025-03-03"), "week"), dw.period_of(self.day("2025-09-01"), "week")):
            r = dw.late(pairs, "week", dw.period_start(q + 1, "week") + 4, horizon=90)["periods"][-1]
            final = sum(n for (e, a), n in pairs.items() if dw.period_of(e, "week") == q and a - e <= 90)
            tried, held = tried + 1, held + (r["low"] <= final <= r["high"])
            self.assertLess(r["seen"], 0.85 * final)
        self.assertGreaterEqual(held, 0.8 * tried)

    def test_dates_in_other_shapes(self):
        pairs = flow(200, last="2025-07-10")
        want = self.run_cli(self.csv(pairs), "--by", "week")
        self.assertEqual(want[0], 1)

        def noon(d):
            return int(datetime.datetime(d.year, d.month, d.day, 12, tzinfo=datetime.timezone.utc).timestamp())
        for e, a in ((lambda d: f"{d.day}/{d.month}/{d.year} 9:30", lambda d: f"{d.month}/{d.day}/{d.year}"),
                     (lambda d: noon(d) * 1000, lambda d: f"{d:%Y%m%d}153000"), (noon, lambda d: f"{d}T23:59:59Z")):
            self.assertEqual(self.run_cli(self.csv(pairs, e, a), "--by", "week"), want)

    def test_a_load_a_part_day_and_dates_to_come(self):
        t, load = self.day("2026-01-31"), self.day("2025-05-10")
        pairs = dw.Counter()
        for (e, a), n in flow().items():
            pairs[e, max(a, load)] += n  # everything up to then came in one go
        pairs[t, t + 1] = 3  # the pull ran in the first minutes of the next day
        pairs[t + 9000, t] = pairs[t - 90, t + 30000] = 2  # typing errors
        r = dw.late(pairs, "week")
        self.assertEqual((r["since"], r["as_of"]), ("2025-05-11", "2026-01-31"))
        self.assertEqual([w.split(":")[0] for w in r["warnings"]], ["part-day", "bulk-load"])
        self.assertEqual((r["future"], r["after"]), (2, 5))
        self.assertAlmostEqual(r["periods"][-1]["expected"], 700)

    def test_early_arrivals_count_from_the_event_on(self):
        booked = {(e, e - 30): 10 for e in range(self.day("2025-01-01"), self.day("2026-01-20"))}
        r = dw.late(booked, "week", self.day("2026-01-10"))
        self.assertEqual({p["share_in"] for p in r["periods"]}, {1.0})
        self.assertEqual({p["seen"] for p in r["periods"]}, {70})
        self.assertTrue(r["in"])
        self.assertIn("early:", r["warnings"][0])

    def test_exit_codes_amounts_and_text(self):
        code, out, _ = self.run_cli(self.csv(flow()), "--by", "week")
        self.assertEqual(code, 1)
        self.assertIn("a week is 95% in about 39 days after it ends", out)
        self.assertIn("2026-01-19 is 0.0% above 2026-01-12 as the file stands, 0.0% above it at the same age", out)
        self.assertEqual(self.run_cli(self.csv(flow()), "--by", "week", "--enough", "0.79")[0], 0)
        iso = datetime.date.fromordinal
        text = "e,a,usd\n" + "".join(f'{iso(e)},{iso(a)},"${n * 1000:,}.50"\n' for (e, a), n in flow().items())
        code, out, _ = self.run_cli(text + "2026-01-01,2026-01-02,-5\n", "--by", "week", "--count", "usd", "--json")
        r = json.loads(out)
        self.assertAlmostEqual(r["periods"][-1]["seen"], 560007)
        self.assertAlmostEqual(r["periods"][-1]["expected"], 700010.5)
        self.assertEqual(r["left_out"], {"no usable usd": 1})

    def test_a_stand_in_arrival_date_is_no_arrival(self):
        good = self.csv(flow())
        want = json.loads(self.run_cli(good, "--by", "week", "--json")[1])
        for none in ("1900-01-01", "0001-01-01"):  # "not recorded yet" in many systems; it counted as in, or ended in an error
            code, out, err = self.run_cli(good + f"2026-01-20,{none}\n" * 50, "--by", "week", "--json")
            self.assertEqual((code, err), (1, ""))
            self.assertEqual(json.loads(out), {**want, "left_out": {"no a date": 50}})

    def test_the_ends_of_the_scale(self):
        good = self.csv(flow())
        self.assertEqual(self.run_cli(good, "--by", "week", "--since", "0001-01-01")[0], 1)
        huge = "e,a,n\n" + "2026-01-01,2026-01-02,1e308\n" * 3
        code, _, err = self.run_cli(huge, "--count", "n")
        self.assertEqual((code, err[:6]), (2, "error:"))

    def test_errors_name_the_problem(self):
        good = self.csv(flow())
        for text, args, says in (
                ("e,a\n", (), "no rows"), ("e,b\n1,2\n", (), "no column 'a'"), ("e,a\n,2026-01-01\n", (), "e: every value is empty"),
                ("e,a\nx,y\n", (), "e: 1 of 1 values are not dates"), ("e,a\n5,2026-01-01\n", (), "not dates"),
                ("e,a\n" + "2026-01-01,2026-01-09\n" * 5, (), "the arrival day is when a row first came in"),
                (good, ("--horizon", "0"), "--horizon"), (good, ("--horizon", "9999"), "too few"), (good, ("--enough", "1"), "--enough"),
                (good, ("--as-of", "soon"), "--as-of: 'soon' is not a date"), (good, ("--as-of", "2020-01-01"), "no row has"),
                (good, ("--since", "2026-01-20"), "no earlier month"), (good, ("--by", "year"), "no earlier year")):
            code, _, err = self.run_cli(text, *args)
            self.assertEqual(code, 2, (says, err))
            self.assertIn(says, err)

    def test_weekly_pulls_count_from_the_first_run_that_holds_a_key(self):
        first, last = self.day("2025-01-05"), self.day("2026-01-25")
        rows = [(f"{e}-{i}", e, first + -(-max(0, e + w - first) // 7) * 7)  # the first Sunday pull after it was there
                for e in range(self.day("2024-12-01"), last + 1) for i, w in enumerate((0, 0, 0, 3, 9, 20))]
        with tempfile.TemporaryDirectory() as d:
            iso = datetime.date.fromordinal
            for pull in range(first, last + 1, 7):
                (Path(d) / f"{iso(pull)}.csv").write_text(
                    "id,e\n" + "".join(f"{k},{iso(e)}\n" for k, e, a in rows if a <= pull), encoding="utf-8")
            db = str(Path(d) / "idx.sqlite")
            dw.index_build(d, db, ["id"])
            pairs, left = dw.arrivals(dw.first_runs(db), "e", "run")
            self.assertEqual((pairs, left), (dw.Counter((e, a) for _, e, a in rows if a <= last), {}))
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                self.assertEqual(dw.main(["late", db, "--event", "e", "--by", "week", "--json"]), 1)
            r = json.loads(out.getvalue())
            self.assertAlmostEqual(r["periods"][-1]["expected"], 42)
            with self.assertRaisesRegex(ValueError, "no column 'nope'"):
                dw.arrivals(dw.first_runs(db), "nope", "run")
        self.assertIn("so --arrived COL is needed", self.no_arrival())

    def no_arrival(self):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "x.csv"
            f.write_text("e,a\n2026-01-01,2026-01-02\n" * 99, encoding="utf-8")
            err = io.StringIO()
            with contextlib.redirect_stderr(err):
                self.assertEqual(dw.main(["late", str(f), "--event", "e"]), 2)
            return err.getvalue()

    def test_thin_data_is_said(self):
        few = {(e, e + e % 3): 1 for e in range(self.day("2025-01-01"), self.day("2026-01-01"))}
        self.assertIn("thin:a week holds about 7 rows", " ".join(dw.late(few, "week")["warnings"]))
        self.assertIn("thin:only 2 earlier", " ".join(dw.late(flow(), "month", horizon=320)["warnings"]))
