"""Keys are text: 007 is not 7, 3E1 is not 30, and a trip 2026122514756e7127 is not infinity."""
import contextlib
import io
import json
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "skills" / "datawright" / "scripts"))
import dw  # noqa: E402

CODES = ["0E1", "0E2", "3E1", "30", "007", "7", "2026122514756e7127", "2026122712164e6719"]


def rows(ids, **change):
    return [{"id": i, "v": change.get("v", {}).get(i, "a")} for i in ids]


class Keys(unittest.TestCase):
    def test_diff_sees_every_row(self):
        r = dw.diff(rows(CODES), rows(CODES, v={"0E1": "x"}), ["id"], None)
        self.assertEqual((r["old_rows"], r["new_rows"], r["unchanged"]), (8, 8, 7))
        self.assertEqual(r["changed"], [{"key": ["0E1"], "fields": {"v": ["a", "x"]}}])
        self.assertEqual(r["one_number"], [])

    def test_a_trip_number_that_changed(self):
        a, b = [{"id": "1", "trip": CODES[-2]}], [{"id": "1", "trip": CODES[-1]}]
        self.assertEqual(len(dw.diff(a, b, ["id"], None)["changed"]), 1)

    def test_one_and_one_point_zero_are_one_key(self):
        r = dw.diff([{"id": 101.0, "v": 1}], [{"id": "101", "v": 1}], ["id"], None)
        self.assertEqual(r["unchanged"], 1)

    def test_keys_that_differ_only_as_text_are_named(self):
        a, b = rows(["7", "1.5", "1,234", "x", "0E1", "9"]), rows(["007", "1.50", "1234", "y", "0E2", "9"])
        want = {("7", "007"), ("1.5", "1.50"), ("1,234", "1234")}
        self.assertEqual({(x[0], y[0]) for x, y in dw.diff(a, b, ["id"], None)["one_number"]}, want)
        r = dw.join_report(a, b, ["id"], ["id"])
        self.assertEqual({(x[0], y[0]) for x, y in r["one_number"]}, want)
        self.assertEqual((r["shared_keys"], r["inner_join_rows"]), (1, 1))
        with tempfile.TemporaryDirectory() as t:
            for name, part in (("a", a), ("b", b)):
                dw.write_rows(f"{t}/{name}.csv", part)
            for command in ("diff", "join"):
                out = io.StringIO()
                with contextlib.redirect_stdout(out):
                    dw.main([command, f"{t}/a.csv", f"{t}/b.csv", "--key", "id"])
                self.assertIn("3 of them have a partner that is the same number in another spelling, such as ", out.getvalue())
                self.assertIn("without a partner" if command == "join" else "keys: 5 dropped", out.getvalue())

    def test_join_dedupe_check_same(self):
        r = dw.join_report(rows(CODES), rows(CODES), ["id"], ["id"], "one-to-one")
        self.assertEqual((r["inner_join_rows"], r["problems"]), (8, []))
        self.assertEqual(dw.join_report(rows(["NA", "", "7"]), rows(["7"]), ["id"], ["id"])["left_empty_keys"], 2)
        d = dw.dedupe(rows([*CODES, "7.0"]), ["id"])
        self.assertEqual((d["out_rows"], d["exact"]), (8, 1))
        self.assertEqual(dw.dedupe(rows(["NA", "7"]), ["id"])["empty_keys"], 1)
        c = dw.check(rows(CODES), {"columns": {"id": {"unique": True}}})
        self.assertEqual(c["failed"], [])
        c = dw.check(rows(["007", "7", "7"]), {"columns": {"id": {"unique": True}}}, key=["id"], min_rows=1)
        self.assertIn('"7"', json.dumps(c["failed"]))
        s = dw.same_result(rows(CODES), rows(CODES, v={"3E1": "x"}), ["id"])
        self.assertEqual([e["key"] for e in s["examples"]], [["3E1"]])
        self.assertTrue(dw.same_result([{"id": "1e-05", "v": 1}], [{"id": "0.00001", "v": 1}], ["id"])["same"])

    def test_groups_and_labels(self):
        times = [{"id": i, "t": f"2026-01-0{d}", "v": str(d)} for i in ("007", "7") for d in range(1, 6)]
        self.assertEqual([x["rows"] for x in dw.series(times, "t", ["id"])["series"].values()], [5, 5])

        sides = [{"id": i, "g": g, "v": str(n)} for n, (i, g) in enumerate([("007", "a"), ("7", "b"), ("3E1", "a"), ("30", "b")] * 20)]
        self.assertEqual(dw.compare(sides, "g", "v", key=["id"])["keys_in_both"], 0)
        places = [{"id": f"0E{i}", "town": "ab"[i % 2], "v": str(i)} for i in range(60)]  # as numbers all of them are 0: one unit, no folds
        dw.level(places, "v", ["town"], ["id"])

    def test_split_keeps_its_sides(self):
        ids = [f"{i:04d}" for i in range(400)]
        old = {i for i in ids if dw.split_bucket(str(int(i)), "0") < 0.25}         # the side older versions gave it
        r = dw.split(rows(ids), ["id"], 0.25)
        self.assertEqual({x["id"] for x in r["test"]}, old)
        r = dw.split(rows(CODES), ["id"], 0.5)
        self.assertEqual(r["duplicate_keys"], 0)

    def test_upsert_text_and_number_keys(self):
        with tempfile.TemporaryDirectory() as t:
            db = f"{t}/x.db"
            self.assertEqual(dw.upsert(rows(CODES), db, "t", ["id"])["inserted"], 8)
            self.assertEqual(dw.upsert(rows(CODES, v={"007": "x"}), db, "t", ["id"])["updated"], 1)
            with self.assertRaisesRegex(ValueError, "duplicate key"):
                dw.upsert(rows(["7", "7.0"]), db, "t", ["id"])
            con = sqlite3.connect(db)
            con.execute("CREATE TABLE n (id INTEGER PRIMARY KEY, v TEXT)")
            con.execute("INSERT INTO n VALUES (7, 'was')")
            con.commit()
            for delete in (False, True):                                           # one number in that table: the second row would overwrite the first
                with self.assertRaisesRegex(ValueError, "'007'.*'7'.*one key in n"):
                    dw.upsert(rows(["007", "7"]), db, "n", ["id"], delete)
            self.assertEqual(con.execute("SELECT * FROM n").fetchall(), [(7, "was")])
            self.assertEqual(dw.upsert(rows(["007", "8"]), db, "n", ["id"])["updated"], 1)
            con.close()


if __name__ == "__main__":
    unittest.main()
