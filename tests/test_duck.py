"""dw.py duck: the read_csv call for a CSV file. The options are worked out without DuckDB; the proof needs the package."""
import contextlib
import datetime
import gzip
import importlib.util
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

SCRIPT = Path(__file__).resolve().parents[1] / "skills" / "datawright" / "scripts" / "dw.py"
spec = importlib.util.spec_from_file_location("dw_duck", SCRIPT)
dw = importlib.util.module_from_spec(spec)
spec.loader.exec_module(dw)
try:
    import duckdb
except ImportError:
    duckdb = None
MANY = "".join(f"{i},{10000 + i}\n" for i in range(dw.SNIFF + 100))


class Duck(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)

    def file(self, content, name="a.csv", encoding="utf-8"):
        p = self.dir / name
        p.write_bytes(content if isinstance(content, bytes) else content.encode(encoding))
        return str(p)

    def options(self, content, encoding="utf-8", header="auto"):
        path = self.file(content, encoding=encoding)
        return [o for o, _ in dw.duck_options(path, dw.csv_layout(path, header))[0]]

    def go(self, *args):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = dw.main(["duck", *args])
        return code, out.getvalue() + err.getvalue()

    def test_what_the_file_needs(self):
        plain = "delim=',', header=true"
        for content, want in (
            ("id,n\n1,a\n", []),
            ("id,v,w\n1,2,3\n4,5\n6,7,8,9\n", ["null_padding=true"]),
            ("id,n\n1,a\n#2,b\n3,c\n", ["comment=''"]),
            ("Report\nmade by us\n\nid,n\n1,2\n3,4\n", ["skip=3"]),
            ("id,zip\n" + MANY, ["sample_size=-1"]),
            ("id,zip\n" + MANY + "7,00501\n", ["sample_size=-1", "types={'zip': 'VARCHAR'}"]),
            ("d,v\n01/02/2026,1\n02/01/2026,2\n", ["types={'d': 'VARCHAR'}"]),
            ("d,v\n01/02/2026,1\n02/13/2026,2\n", []),
            ("d,v\n01/02/2026-03/02/2026,1\n", []),
            ("part,v\n12E4,1\n77,2\n", ["types={'part': 'VARCHAR'}"]),
            ("v,w\n1.5,1\n2e3,2\n", []),
            ("it's,v\n007,1\n", ["types={'it''s': 'VARCHAR'}"]),
            ("zip,v\n007,1\nK1A,2\n", []),
        ):
            self.assertEqual(self.options(content), [plain] + want, content[:60])
        self.assertEqual(self.options("id;n\n1;café\n", "cp1252"), ["encoding='CP1252'", "delim=';', header=true"])
        self.assertEqual(self.options(b"id,n\n1,\x81\xe9\n"), ["encoding='latin-1'", plain])
        self.assertEqual(self.options("id\tn\n1\ta\n", "utf-16"), ["encoding='UTF-16'", "delim='\t', header=true"])

    def test_whether_the_first_row_holds_names(self):
        for content, want in (("a,b\nx,y\n", True), ("1,ann\n2,bob\n", False), ("land,2001,2002\nA,1,2\n", True), ("5\n6\n", False), ("2001,2002\n1,2\n", False)):
            self.assertEqual(dw.csv_layout(self.file(content))["header"], want, content)
        self.assertEqual(self.options("1,ann\n2,bob\n", header="yes"), ["delim=',', header=true"])

    def test_without_the_package_the_count_is_left_to_compare(self):
        path = self.file("id,n\n1,a\n#2,b\n")
        with mock.patch.dict(sys.modules, {"duckdb": None}):
            code, text = self.go(path)
        self.assertEqual(code, 1)
        self.assertIn("comment=''", text)
        self.assertIn("compare count(*) with 2", text)

    def test_input_errors(self):
        for path in (self.file(""), self.file("\n\n"), str(self.dir / "none.csv"), self.file(b"PAR1", "a.parquet"), self.file("[]", "a.json")):
            code, text = self.go(path)
            self.assertEqual(code, 2, path)
            self.assertNotIn("Traceback", text)

    @unittest.skipUnless(duckdb, "needs the duckdb package")
    def test_the_call_reads_the_file_as_it_stands(self):
        for content, plain in (
            ("id,v,w\n1,2,3\n4,5\n6,7,8,9\n", "column0"),
            ("id,n\n1,a\n#2,b\n3,c\n", "2 of 3 rows"),
            ("id,zip\n" + MANY + "7,00501\n", "'00501' became '501'"),
            ("id,zip\n" + MANY + "7,none\n", "refused"),
            ("land,2001,2002\nA,1,2\nB,3,4\n", "column0"),
            ("id,n\n1,café\n".encode("cp1252"), "refused"),
            ("id,n\r\n1,a\n2,b\r\n", ""),
            ('id,n,m\n1,"a\n\nb",3\n2,x\n4,"c\nd",5\n', ""),
            ("d,v\n01/02/2026,1\n02/01/2026,2\n", "which part is the day"),
        ):
            path = self.file(content)
            code, text = self.go(path, "--json")
            r = json.loads(text)
            self.assertEqual((code, r["tried"]), (1, "the same"), r)
            self.assertIn(plain, r["plain"])
            self.assertEqual(len(r["options"]), len(r["why"]))
            self.assertEqual(len(duckdb.connect().execute("FROM " + r["call"]).fetchall()), r["rows"])

    @unittest.skipUnless(duckdb, "needs the duckdb package")
    def test_a_file_that_needs_nothing(self):
        for content in ("id,n\n1,a\n2,\n", "id,n\n1,\"a\nb\"\n", "id,n,n\n1,2,3\n", "v\ninf\nnan\n1\n", "v\n1.5e-3\n1e5\n", "id,name\n", "Report\n\nid,n\n1,2\n", "id, n\n1, a\n", 'id,n\n1,"5" pipe"\n2,x\n'):
            code, text = self.go(self.file(content, "it's.csv"))
            self.assertEqual(code, 0, (content, text))
            self.assertIn("it''s.csv", text)
        code, text = self.go(self.file("v,w\n12345678901234567890,-0.0\n"))     # DuckDB 1.5 rounds a whole number this long, 2.0 does not
        self.assertEqual(code, 0 if int(duckdb.__version__.split(".")[0]) > 1 else 1, text)
        path = self.dir / "z.csv.gz"
        path.write_bytes(gzip.compress(b"id,zip\n1,007\n"))
        self.assertEqual(self.go(str(path))[0], 0)

    @unittest.skipUnless(duckdb, "needs the duckdb package")
    def test_words_that_became_true_and_false_are_named(self):
        code, text = self.go(self.file("id,country,flag,done\n1,NO,true,\n2,NO,false,\n"))
        self.assertEqual(code, 0, text)
        self.assertIn("words in the file: country (NO). types=", text)
        code, text = self.go(self.file("id,country,zip\n1,NO,007x\n2,NO,1\n#3,NO,2\n"))
        self.assertEqual(code, 1, text)
        self.assertIn("country (NO)", text)
        self.assertNotIn("words in the file", self.go(self.file("id,flag\n1,true\n2,false\n"))[1])

    def test_the_line_above_the_table_is_shown(self):
        for content, hint in (("name\nSmith, John\nDoe, Jane\nLee\n", True), ("Report\nby us\nid,n\n1,2\n", False), ("\n\nid,n\n1,2\n", False)):
            path = self.file(content)
            why = " ".join(w for _, w in dw.duck_options(path, dw.csv_layout(path))[0])
            self.assertEqual("'name'; if that is the name of a single column" in why, hint, why)

    def test_which_values_count_as_changed(self):
        day = datetime.date(2026, 1, 8)
        for want, v, kind, code, differs in (
            ("NA", None, "VARCHAR", False, True), (" ", None, "BIGINT", False, False), ("Paris", "Pari", "VARCHAR", False, True), ('5" pipe', '"5" pipe', "VARCHAR", False, False),
            ("a\r\nb", "a\nb", "VARCHAR", False, False), ("007", 7, "BIGINT", True, True), ("1,234", 1234, "BIGINT", False, False), ("9007199254740993", 9007199254740992.0, "DOUBLE", False, True),
            ("08/31/2026", datetime.date(2026, 8, 31), "DATE", False, False), ("31/08/2026", day, "DATE", False, True), ("08/01/2026", day, "DATE", False, False),
        ):
            self.assertEqual(bool(dw._cell_differs(want, v, kind, code)), differs, (want, v))

    @unittest.skipUnless(duckdb, "needs the duckdb package")
    def test_a_read_with_other_columns_or_rows_is_the_worst(self):
        path = self.file("a,b\n1,2\n3,4\n")
        layout = dw.csv_layout(path) | {"codes": set()}
        con = duckdb.connect()
        self.addCleanup(con.close)
        for options, want in ([], (0, "the same")), (["delim=';'"], (2, "1 column(s), the file has 2")), (["skip=1", "header=false"], None), (["names=['a', 'x']", "skip=1"], (2, "the column b is called x")):
            level, text = dw.duck_try(con, path, options, layout, 2, 2)
            self.assertEqual((level, text) if want else level, want or 2, text)

    @unittest.skipUnless(duckdb, "needs the duckdb package")
    def test_a_value_that_no_call_gets_right_is_named(self):
        path = self.file("id,n\n1,a\n")
        with mock.patch.object(dw, "_cell_differs", lambda want, v, kind, code: want == "a"):
            code, text = self.go(path)
        self.assertEqual(code, 2)
        self.assertIn("NOT PROVEN, line 2, n: 'a'", text)
        self.assertNotIn("strict_mode", text)                                  # of calls that do as badly, the shortest


if __name__ == "__main__":
    unittest.main()
