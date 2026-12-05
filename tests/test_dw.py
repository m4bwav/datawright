import json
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

    def test_cli_exit_codes(self):
        f = Path(self.tmp.name) / "a.json"
        f.write_text(json.dumps(OLD), encoding="utf-8")
        self.assertEqual(dw.main(["upsert", str(f), self.db, "--table", "t", "--key", "id"]), 0)
        self.assertEqual(dw.main(["upsert", str(f), self.db, "--table", "t", "--key", "nope"]), 2)


if __name__ == "__main__":
    unittest.main()


# harvestwright: ap-pandera https://github.com/unionai-oss/pandera tier - 2026-12-04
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
