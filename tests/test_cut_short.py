"""One rule for a pull that was cut short: cut_short and cut_line, and the four commands that use them."""
import contextlib
import importlib.util
import io
import json
import random
import sqlite3
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "skills" / "datawright" / "scripts" / "dw.py"
spec = importlib.util.spec_from_file_location("dw_cut", SCRIPT)
dw = importlib.util.module_from_spec(spec)
spec.loader.exec_module(dw)


def rows(ids, **more):
    return {i: {"id": f"k{i:04}", **{c: f(i) for c, f in more.items()}} for i in ids}


class Rule(unittest.TestCase):
    def test_where_the_missing_rows_sit(self):
        n, rnd = 400, random.Random(1)
        some = set(rnd.sample(range(n), 60))
        for lost, says in (
            (set(), ""), (set(range(396, n)), ""), (set(rnd.sample(range(n), 5)), ""), (some, ""),
            (set(range(395, n)), "it lacks 5 of 400 keys, among them the last 5"),
            (set(range(9)), "it lacks 9 of 400 keys, among them the first 9"),
            (some | set(range(380, n)), "among them the last 20"),
            (set(range(340, n)) - {350}, "it lacks 59 of 400 keys, among them 59 of the last 60"),
            (set(range(340, n)) - set(range(341, n, 4)), ""),                  # three of four gone at the end: one in four stayed, so nothing broke off
            (set(range(200, 220)), "it lacks 20 of 400 keys, all of them side by side"),
            (set(range(200, 220)) | {3, 77}, "it lacks 22 of 400 keys, 20 of them side by side"),
            (set(range(200, 209)), ""), (set(range(200, 212)) | set(range(0, n, 20)), ""),
            (set(rnd.sample(range(n), 120)), "it lacks 120 of 400 keys"),
            (set(range(2)) | set(range(30, 330, 2)) | set(range(393, 400)), "it lacks 159 of 400 keys"),    # 7 at the end beside 152 elsewhere: too few to say so
            (set(range(n)), "it holds no rows, there were 400"),
        ):
            got = dw.cut_short(rows(range(n)), rows(i for i in range(n) if i not in lost))
            self.assertTrue(got == says or says.startswith("among") and got.endswith(says), (sorted(lost)[:5], got, says))
        self.assertEqual(dw.cut_short({}, {}), "")
        self.assertEqual(dw.cut_short({}, rows(range(9))), "")
        self.assertEqual(dw.cut_short(rows(range(n)), rows(set(range(n)) - set(range(0, 120, 2))), 0.1), "it lacks 60 of 400 keys")

    def test_a_table_in_order_of_arrival_is_looked_at_in_the_order_of_the_file(self):
        ids = list(range(400))
        random.Random(2).shuffle(ids)
        for value, by in ((lambda i: i, "n"), (lambda i: -i, "n"), (lambda i: f"{i:03}", "n"), (lambda i: ("a" if i % 2 else "A") + f"{i:03}", "n")):
            old = {i: {"x": "same", "n": value(i)} for i in ids}
            self.assertEqual(dw.cut_short(old, {i: old[i] for i in range(388)}), f"it lacks 12 of 400 keys, among them the {'first' if value(1) == -1 else 'last'} 12 by {by}")
        new = {i: old[i] for i in range(388)}
        moved = {**{i: new[i] for i in range(388) if i not in (50, 51)}, 50: new[50], 51: new[51]}    # two rows out of place do not hide the order
        self.assertIn("the last 12 by n", dw.cut_short(old, moved))
        unsorted = {i: old[i] for i in ids if i < 388}
        self.assertEqual(dw.cut_short(old, unsorted), "")
        old[ids[0]] = {**old[ids[0]], "n": ""}                                 # a row without a place in the order: that column is left out
        self.assertEqual(dw.cut_short(old, new), "")

    def test_the_last_line_of_a_file(self):
        a, short = {"id": "1", "b": "x", "c": "y"}, {"id": "2", "b": "x", "c": None}
        for got, want in (([a, short], "its last line stops after 2 of 3 fields"), ([a, a], ""), ([short], ""), ([short, short], ""), ([], ""),
                          ([a, {"id": 2, "b": None, "c": None}], ""), ([a, {"id": "2", "b": None, "c": "y"}], ""), ([a, {"id": None, "b": None, "c": None}], "its last line stops after 0 of 3 fields")):
            self.assertEqual(dw.cut_line(got), want, got)


class Commands(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)
        self.db = str(self.dir / "t.db")

    def file(self, name, ids, head="id,v", tail=""):
        p = self.dir / name
        p.parent.mkdir(exist_ok=True)
        p.write_text(head + "\n" + "".join(f"{i},{i * 2}{',z' * (head.count(',') - 1)}\n" for i in ids) + tail, encoding="utf-8")
        return str(p)

    def go(self, *args):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = dw.main(list(args))
        return code, out.getvalue() + err.getvalue()

    def table(self):
        con = sqlite3.connect(self.db)
        try:
            return [r[0] for r in con.execute("SELECT id FROM t ORDER BY rowid")], [r[1] for r in con.execute("PRAGMA table_info(t)")]
        finally:
            con.close()

    def test_diff_says_it_and_keeps_its_exit_code(self):
        old = self.file("old.csv", range(100))
        code, text = self.go("diff", old, self.file("new.csv", range(90)), "--key", "id")
        self.assertEqual(code, 1)
        self.assertIn("cut short? NEW may not be a whole pull: it lacks 10 of 100 keys, among them the last 10.", text)
        code, text = self.go("diff", old, self.file("new.csv", range(100), tail="100"), "--key", "id", "--json")
        self.assertEqual((code, json.loads(text)["short"]), (1, "its last line stops after 1 of 2 fields"))
        code, text = self.go("diff", old, self.file("new.csv", range(0, 100, 1)), "--key", "id")
        self.assertEqual((code, "cut short" in text), (0, False))

    def test_upsert_delete_removes_what_the_file_lacks(self):
        up = lambda *more: self.go("upsert", *more[:1], self.db, "--table", "t", "--key", "id", *more[1:])
        self.assertEqual(up(self.file("a.csv", range(100)), "--delete")[0], 0)
        some = [i for i in range(100) if i % 10]
        self.assertNotIn("deleted", up(self.file("b.csv", some))[1])
        self.assertEqual(len(self.table()[0]), 100)
        self.assertIn("inserted 0  updated 0  unchanged 90  deleted 10", up(self.file("b.csv", some), "--delete")[1])
        self.assertEqual(self.table()[0], list(map(str, some)))
        self.assertIn("unchanged 90  deleted 0", up(self.file("b.csv", some), "--delete")[1])
        for name, ids, head, tail, why in (("c.csv", some[:80], "id,v,w", "", "the last 10"), ("d.csv", [], "id,v", "", "holds no rows"), ("e.csv", some[::2], "id,v", "", "45 of 90 keys"), ("f.csv", some, "id,v", "7", "stops after 1 of 2 fields")):
            if tail:
                ids = [i for i in ids if i != 7]
            code, text = up(self.file(name, ids, head, tail), "--delete")
            self.assertEqual(code, 2, text)
            self.assertIn(why, text)
            self.assertEqual(self.table(), (list(map(str, some)), ["id", "v"]))    # nothing written, no column added
        self.assertEqual(up(self.file("e.csv", some[::2]), "--delete", "--max-drop", "0.6")[0], 0)
        self.assertEqual(up(self.file("c.csv", some[:20:2]), "--delete", "--max-drop", "1")[0], 0)
        self.assertEqual(len(self.table()[0]), 10)
        self.assertEqual(up(self.file("c.csv", some[:20:2]), "--delete", "--max-drop", "20")[0], 2)

    def test_a_key_of_two_columns_and_one_spelled_anew(self):
        a, b = self.dir / "a.csv", self.dir / "b.csv"
        a.write_text("id,part,v\n" + "".join(f"{i},{p},1\n" for i in range(20) for p in "xy"), encoding="utf-8")
        b.write_text("id,part,v\n" + "".join(f"{i},{p},1\n" for i in range(20) for p in "xy" if (i, p) != (4, "y")).replace("9,x,1\n", "9.0,x,1\n", 1), encoding="utf-8")
        for f, says in ((a, "inserted 40"), (b, "inserted 1  updated 0  unchanged 38  deleted 2")):
            self.assertIn(says, self.go("upsert", str(f), self.db, "--table", "t", "--key", "id,part", "--delete")[1])

    def test_a_table_with_a_key_of_numbers_keeps_its_rows(self):
        for kind in ("INTEGER PRIMARY KEY", "REAL", "NUMERIC"):
            db = str(self.dir / f"{kind[:4]}.db")
            with contextlib.closing(sqlite3.connect(db)) as con, con:
                con.execute(f"CREATE TABLE t (id {kind}, v TEXT, note TEXT)")
                con.executemany("INSERT INTO t VALUES (?, ?, 'mine')", [(i, f"x{i}") for i in range(40)])
            f = self.dir / "numbers.csv"
            f.write_text("id,v\n" + "".join(f"{i},x{i}\n" for i in range(40) if i != 7), encoding="utf-8")
            said = self.go("upsert", str(f), db, "--table", "t", "--key", "id", "--delete")[1]
            self.assertTrue("inserted 0 " in said and "deleted 1" in said, said)
            with contextlib.closing(sqlite3.connect(db)) as con:
                self.assertEqual(con.execute("SELECT count(*) FROM t WHERE note = 'mine' AND id <> 7").fetchone(), (39,))

    def test_two_short_runs_that_differ_are_both_short(self):
        for run, ids in (("01", range(100)), ("02", range(60)), ("03", range(80)), ("04", range(30, 100))):
            self.file(f"runs/{run}.csv", ids)
        self.go("index", "build", self.db, "--root", str(self.dir / "runs"), "--key", "id")
        self.assertEqual([r["short"][:26] for r in json.loads(self.go("index", "runs", self.db, "--json")[1])], ["", "against 01: it lacks 40 of", "against 01: it lacks 20 of", "against 01: it lacks 30 of"])

    def test_index_runs_holds_each_run_against_the_last_whole_one(self):
        for run, ids in (("01", range(100)), ("02", range(60)), ("03", range(101)), ("04", range(70)), ("05", range(71)), ("06", range(72)), ("07", [])):
            self.file(f"runs/{run}.csv", ids)
        self.go("index", "build", self.db, "--root", str(self.dir / "runs"), "--key", "id")
        code, text = self.go("index", "runs", self.db, "--json")
        self.assertEqual([r["short"] for r in json.loads(text)], ["", "against 01: it lacks 40 of 100 keys, among them the last 40", "", "against 03: it lacks 31 of 101 keys, among them the last 31", "", "", "against 06: it holds no rows, there were 72"])
        self.assertIn("02  files 1  rows 60  cut short? against 01: it lacks 40", self.go("index", "runs", self.db)[1])


if __name__ == "__main__":
    unittest.main()
