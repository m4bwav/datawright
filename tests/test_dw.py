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


if __name__ == "__main__":
    unittest.main()
