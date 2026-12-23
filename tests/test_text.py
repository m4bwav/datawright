"""Text columns: line separators inside fields, defaulted dates, and `dw.py find` (rows by meaning)."""
import contextlib
import csv
import io
import json
import sqlite3
import sys
import tempfile
import unittest
from datetime import date, timedelta
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills" / "datawright" / "scripts"))
import dw  # noqa: E402

LF, CRLF = chr(10), chr(13) + chr(10)
SEPARATORS = {"U+2028": chr(0x2028), "U+2029": chr(0x2029), "U+0085": chr(0x85), "form feed": chr(12), "LF": LF, "CRLF": CRLF}


def write_csv(path, rows):
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    return str(path)


def write_jsonl(path, rows, end=LF):
    Path(path).write_bytes("".join(json.dumps(r, ensure_ascii=False) + end for r in rows).encode("utf-8"))
    return str(path)


def run(*args):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = dw.main(list(args))
    return code, out.getvalue(), err.getvalue()


class TempCase(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.d = Path(t.name)


class LoadTextTests(TempCase):
    """str.splitlines() cut rows at characters that are ordinary text inside a field."""

    def rows(self, ch):
        return [{"id": "1", "t": f"left{ch}right"}, {"id": "2", "t": "plain"}]

    def test_csv_field_keeps_its_line_separators(self):
        for name, ch in SEPARATORS.items():
            with self.subTest(name):
                self.assertEqual(dw.load(write_csv(self.d / "x.csv", self.rows(ch))), self.rows(ch))

    def test_jsonl_field_keeps_its_line_separators(self):
        for end in (LF, CRLF):
            for name, ch in SEPARATORS.items():
                with self.subTest(name, end=end):
                    self.assertEqual(dw.load(write_jsonl(self.d / "x.jsonl", self.rows(ch), end)), self.rows(ch))

    def test_json_object_that_wraps_its_rows(self):
        p = self.d / "x.json"
        rows = [{"id": 1}, {"id": 2}]
        for name, doc, want in (("API answer", {"meta": {"count": 2}, "results": rows}, rows),
                                ("one row", {"id": 1, "tags": ["a", "b"]}, [{"id": 1, "tags": ["a", "b"]}])):
            for indent in (None, 1):
                with self.subTest(name, indent=indent):
                    p.write_text(json.dumps(doc, indent=indent), encoding="utf-8")
                    self.assertEqual(dw.load(str(p)), want)
        p.write_text(LF.join(map(json.dumps, rows)), encoding="utf-8")  # one object per line
        self.assertEqual(dw.load(str(p)), rows)

    def test_a_field_over_131072_characters_loads(self):
        rows = [{"id": "1", "t": "x" * 200_000}]
        self.assertEqual(dw.load(write_csv(self.d / "x.csv", rows)), rows)

    def test_dedupe_writes_a_multi_line_field_back_unchanged(self):
        src = write_csv(self.d / "x.csv", self.rows(LF) + self.rows(LF)[:1])
        run("dedupe", src, "--key", "id", "--out", str(self.d / "o.csv"))
        self.assertEqual(dw.load(str(self.d / "o.csv")), self.rows(LF))


class DefaultDateTests(unittest.TestCase):
    def warned(self, days, fmt="%Y-%m-%d"):
        rows = [{"d": x.strftime(fmt)} for x in days]
        return [w for w in dw.profile(rows)["columns"]["d"]["warnings"] if w.startswith(("default-date", "placeholder-date"))]

    def spread(self, start, n, per_day=10):
        return [start + timedelta(i) for i in range(n) for _ in range(per_day)]

    def test_first_of_month_pile_up_is_flagged(self):
        days = self.spread(date(2026, 10, 1), 31) + [date(2026, 10, 1)] * 45
        w = self.warned(days)
        self.assertEqual(len(w), 1)
        self.assertIn("55 of 355", w[0])
        self.assertIn("1st of a month", w[0])

    def test_january_first_pile_up_names_the_year(self):
        days = self.spread(date(2020, 1, 1), 1500, 1) + [date(y, 1, 1) for y in range(2020, 2024) for _ in range(30)]
        self.assertIn("1 January", self.warned(days)[0])

    def test_month_defaults_are_not_blamed_on_january(self):
        firsts = [date(y, m, 1) for y in (2018, 2019, 2020) for m in range(1, 13)]
        w = self.warned(self.spread(date(2018, 1, 1), 1096, 4) + firsts * 20)
        self.assertEqual(len(w), 1)
        self.assertIn("1st of a month", w[0])

    def test_year_and_month_defaults_together_are_both_named(self):
        days = self.spread(date(2018, 1, 1), 1096, 4) + [date(y, 1, 1) for y in (2018, 2019, 2020)] * 200
        w = self.warned(days + [date(y, m, 1) for y in (2018, 2019, 2020) for m in range(2, 13)] * 20)
        self.assertEqual(["1 January" in w[0], "1st of another month" in w[1]], [True, True])

    def test_even_dates_monthly_periods_and_few_rows_are_quiet(self):
        self.assertEqual(self.warned(self.spread(date(2025, 1, 1), 730, 2)), [])
        self.assertEqual(self.warned([date(2020 + i // 12, i % 12 + 1, 1) for i in range(60)]), [])  # month precision
        self.assertEqual(self.warned([date(2026, 10, 1)] * 6 + self.spread(date(2026, 10, 1), 20, 1)), [])

    def test_other_formats(self):
        days = self.spread(date(2026, 10, 1), 31) + [date(2026, 10, 1)] * 45
        for fmt in ("%Y%m%d", "%m/%d/%Y", "%Y-%m-%dT%H:%M:%S", "%d/%m/%Y"):
            with self.subTest(fmt):
                self.assertEqual(len(self.warned(days, fmt)), 1)

    def test_stand_in_dates_are_named(self):
        w = self.warned(self.spread(date(2025, 3, 2), 40, 1) + [date(1900, 1, 1)] * 3)
        self.assertEqual(len(w), 1)
        self.assertIn("3 values are 1900-01-01", w[0])

    def test_a_stand_in_date_among_its_neighbours_is_history(self):
        born = self.spread(date(1880, 1, 1), 14600, 1)
        self.assertEqual(self.warned(born), [])
        self.assertIn("501 values are 1900-01-01", self.warned(born + [date(1900, 1, 1)] * 500)[0])

    def test_a_first_that_is_one_busy_day_among_many_is_quiet(self):
        batches = [date(2025, 3, 17) + timedelta(14 * i) for i in range(1, 40) if i % 21]  # stamped in runs
        self.assertEqual(self.warned([d for d in batches for _ in range(300)] + [date(2026, 1, 1)] * 220), [])
        january = self.spread(date(2024, 1, 1), 31, 30) + self.spread(date(2024, 2, 1), 900, 1)  # one month and a long tail
        self.assertEqual(self.warned(january), [])

    def test_one_bulk_load_day_does_not_hide_the_defaults(self):
        firsts = [date(y, m, 1) for y in (2018, 2019, 2020) for m in range(1, 13)]
        w = self.warned(self.spread(date(2018, 1, 1), 1096, 4) + firsts * 20 + [date(2019, 6, 17)] * 3000)
        self.assertEqual(len(w), 1)
        self.assertIn("1st of a month", w[0])

    def test_ids_and_words_are_not_dates(self):
        rows = [{"d": str(20260000 + i)} for i in range(500)] + [{"d": "x"}]
        self.assertFalse([w for w in dw.profile(rows)["columns"]["d"]["warnings"] if "date" in w.split(":")[0]])


DOCS = [("a1", "Pricing homes by comparable sales", "We estimate the value of a house from nearby transactions."),
        ("a2", "Seeded noise for terrain", "A hash of the seed gives the same mountains on every run."),
        ("a3", "Sleep and memory in teenagers", "Pupils who slept longer remembered more words the next day."),
        ("a4", "Sourdough at altitude", "Bread dough rises faster where the air is thin."),
        ("a5", "Bargain hunting in property listings", "Homes listed below their fitted worth sell sooner.")]


class FindTests(TempCase):
    def setUp(self):
        super().setUp()
        self.f = write_jsonl(self.d / "docs.jsonl", [dict(zip(("id", "title", "body"), r)) for r in DOCS])
        self.base = ("find", self.f, "--text", "title,body", "--id", "id")

    def ids(self, *args, code=0):
        c, out, err = run(*self.base, *args, "--json")
        self.assertEqual(c, code, err)
        return [[h["id"] for h in q["hits"]] for q in json.loads(out)["queries"]]

    def test_word_ranking_finds_the_row_and_folds_word_forms(self):
        self.assertEqual(self.ids("estimating house values from comparable transactions")[0][0], "a1")

    def test_c_sharp_and_c_plus_plus_are_told_apart(self):
        rows = [("s", "Events in C#", "delegates"), ("p", "Templates", "C++17 and (C++)"), ("c", "Pointers in C", "plan C, PR#12")]
        self.f = write_jsonl(self.d / "langs.jsonl", [dict(zip(("id", "title", "body"), r)) for r in rows])
        self.base = ("find", self.f, "--text", "title,body", "--id", "id")
        self.assertEqual(self.ids("C#", "c++ templates"), [["s"], ["p"]])
        self.assertEqual(self.ids("F#", code=1), [[]])

    def test_queries_may_stand_before_and_after_the_options(self):
        for q in (["dough"], ["dough", "house sales"]):
            after = run(*self.base, "--json", *q)
            self.assertEqual((after[0], len(json.loads(after[1])["queries"])), (0, len(q)))
            self.assertEqual(run("find", self.f, *q, *self.base[2:], "--json"), after)

    def test_an_unknown_option_or_extra_word_is_refused(self):
        for bad in ((*self.base, "--bogus", "dough"), ("profile", self.f, "one", "two")):
            with self.subTest(bad), self.assertRaises(SystemExit) as e:
                run(*bad)
            self.assertEqual(e.exception.code, 2)

    def test_a_row_is_listed_once_under_its_best_query(self):
        got = self.ids("value of a house from nearby sales", "house sales")
        self.assertEqual(sorted(sum(got, [])), sorted(set(sum(got, []))))
        self.assertEqual(got[0][0], "a1")

    def test_query_syntax_is_plain_text(self):
        for q in ('dough" OR (', "NEAR(dough, 3)", "title: dough AND -rises*", "dough's ^rise"):
            with self.subTest(q):
                self.assertEqual(self.ids(q)[0][0], "a4")

    def test_no_match_empty_query_and_bad_column(self):
        self.assertEqual(self.ids("zebra crossing", code=1), [[]])
        self.assertEqual(self.ids("the of and", code=1), [[]])
        self.assertEqual(run("find", self.f, "--text", "nope", "dough")[0], 2)
        self.assertEqual(run("find", self.f, "--text", "title")[0], 2)  # no query
        self.assertEqual(run("find", self.f, "--text", "title", "--top", "0", "dough")[0], 2)

    def test_csv_without_an_id_uses_the_row_number(self):
        f = write_csv(self.d / "d.csv", [{"title": t, "body": b} for _, t, b in DOCS])
        c, out, _ = run("find", f, "--text", "title,body", "bread dough", "--json")
        self.assertEqual((c, json.loads(out)["queries"][0]["hits"][0]["id"]), (0, "4"))

    def test_seen_file_leaves_out_what_was_shown(self):
        seen = str(self.d / "seen.txt")
        first = self.ids("homes and house sales", "--seen", seen)[0]
        self.assertEqual(sorted(first), ["a1", "a5"])
        self.assertEqual(self.ids("homes and house sales", "--seen", seen, code=1), [[]])
        self.assertEqual(sorted(Path(seen).read_text(encoding="utf-8").split()), ["a1", "a5"])

    def test_a_seen_file_without_a_final_newline_keeps_its_last_id(self):
        seen = self.d / "seen.txt"
        seen.write_text("a1", encoding="utf-8")
        self.assertEqual(self.ids("homes and house sales", "--seen", str(seen)), [["a5"]])
        self.assertEqual(seen.read_text(encoding="utf-8").split(), ["a1", "a5"])

    def test_a_seen_file_that_cannot_be_written_fails_before_the_search(self):
        with mock.patch.object(dw, "find", side_effect=AssertionError("searched first")):
            code, _, err = run(*self.base, "--seen", str(self.d / "no" / "seen.txt"), "dough")
        self.assertEqual(code, 2)
        self.assertIn("seen.txt", err)

    def test_a_query_file_may_start_with_a_byte_order_mark(self):
        q = self.d / "q.txt"
        q.write_text("# needs" + LF + "dough" + LF, encoding="utf-8-sig")
        self.assertEqual(self.ids("--queries", str(q)), self.ids("dough"))

    def test_db_is_reused_until_the_file_changes(self):
        db = str(self.d / "i.sqlite")
        with mock.patch.object(dw, "iter_rows", wraps=dw.iter_rows) as it:
            self.ids("dough", "--db", db)
            self.ids("dough", "--db", db)
            self.assertEqual(it.call_count, 1)
            write_jsonl(self.f, [{"id": "z9", "title": "Dough", "body": "A new row about dough."}])
            self.assertEqual(self.ids("dough", "--db", db), [["z9"]])
            self.assertEqual(it.call_count, 2)

    def test_embedding_reranks_and_is_cached(self):
        def fake(texts, model, url):  # one axis: is it about property?
            self.sent += [t for t in texts if "query:" not in t]
            return [[1.0, 0.0] if "Bargain" in t or "query:" in t else [0.0, 1.0] for t in texts]
        self.sent = []
        db = str(self.d / "i.sqlite")
        args = ("house homes worth", "--db", db, "--embed", "embeddinggemma")
        self.assertEqual(self.ids("house homes worth")[0][0], "a1")
        with mock.patch.object(dw, "embed", side_effect=fake):
            self.assertEqual(self.ids(*args)[0][0], "a5")
            n = len(self.sent)
            self.assertEqual(self.ids(*args)[0][0], "a5")
        self.assertGreater(n, 0)
        self.assertEqual(len(self.sent), n)  # the second call embedded only the query

    def test_an_absent_embedding_server_is_an_error_not_a_silent_fallback(self):
        c, _, err = run(*self.base, "house", "--embed", "m", "--embed-url", "http://127.0.0.1:9")
        self.assertEqual(c, 2)
        self.assertIn("without --embed", err)

    def test_a_search_that_waits_for_the_model_holds_no_lock(self):
        db = str(self.d / "i.sqlite")

        def another_process_writes(texts, model, url):
            with contextlib.closing(sqlite3.connect(db, timeout=0.1)) as con:
                con.execute("INSERT OR REPLACE INTO find_vec VALUES (?, ?)", (texts[0], b""))
                con.commit()
            return [[1.0, 0.0] for _ in texts]
        with mock.patch.object(dw, "embed", side_effect=another_process_writes):
            self.assertEqual(sorted(self.ids("homes and house sales", "--db", db, "--embed", "m")[0]), ["a1", "a5"])

    def test_an_index_rebuilt_during_the_search_is_an_error_not_another_row(self):
        db = str(self.d / "i.sqlite")

        def another_process_rebuilds(texts, model, url):
            write_jsonl(self.f, [{"id": f"z{i}", "title": "Other", "body": "row"} for i in range(9)])
            self.assertEqual(run(*self.base, "--db", db, "row")[0], 0)
            return [[1.0, 0.0] for _ in texts]
        with mock.patch.object(dw, "embed", side_effect=another_process_rebuilds):
            code, out, err = run(*self.base, "--db", db, "--embed", "m", "homes and house sales")
        self.assertEqual((code, out), (2, ""))
        self.assertIn("run again", err)

    def test_a_pool_past_the_file_or_past_what_sqlite_counts(self):
        for pool in ("6", str(10 ** 20)):
            self.assertEqual(self.ids("dough", "--pool", pool, "--top", str(10 ** 20)), [["a4"]])

    def test_a_wrong_encoding_names_the_file_and_the_option(self):
        for name, text in (("x.csv", f"title{LF}café"), ("x.jsonl", '{"title": "café"}')):
            with self.subTest(name):
                (self.d / name).write_bytes(text.encode("cp1252"))
                args = ("find", str(self.d / name), "--text", "title", "cafe")
                code, _, err = run(*args)
                self.assertEqual(code, 2)
                self.assertIn(name, err)
                self.assertIn("--encoding", err)
                self.assertEqual(run("--encoding", "cp1252", *args)[0], 0)

    def test_db_shared_with_other_tables_leaves_them_alone(self):
        db = str(self.d / "mine.sqlite")
        run("upsert", write_csv(self.d / "own.csv", [{"id": "1", "v": "kept"}]), db, "--table", "t", "--key", "id")
        run("upsert", str(self.d / "own.csv"), db, "--table", "meta", "--key", "id")
        self.assertEqual(self.ids("dough", "--db", db), [["a4"]])
        with contextlib.closing(sqlite3.connect(db)) as con:
            for t in ("t", "meta"):
                self.assertEqual(con.execute(f"SELECT v FROM {t}").fetchall(), [("kept",)])

    def test_a_long_seen_list_does_not_use_up_the_pool(self):
        f = write_jsonl(self.d / "many.jsonl", [{"id": f"r{i}", "body": "dough " * (50 - i)} for i in range(50)])
        seen = self.d / "seen.txt"
        seen.write_text("".join(f"r{i}{LF}" for i in range(40)), encoding="utf-8")
        c, out, _ = run("find", f, "--text", "body", "--id", "id", "--pool", "5", "--seen", str(seen), "dough", "--json")
        self.assertEqual((c, len(json.loads(out)["queries"][0]["hits"])), (0, 5))

    def test_a_failed_rebuild_keeps_the_old_index(self):
        db = str(self.d / "i.sqlite")
        self.ids("dough", "--db", db)
        before = Path(self.f).read_bytes()
        Path(self.f).write_text("{broken", encoding="utf-8")
        self.assertEqual(run(*self.base, "--db", db, "dough")[0], 2)
        with contextlib.closing(sqlite3.connect(db)) as con:
            self.assertEqual(con.execute("SELECT count(*) FROM find_rows").fetchone(), (len(DOCS),))
        Path(self.f).write_bytes(before)
        self.assertEqual(self.ids("dough", "--db", db), [["a4"]])

    def test_bad_inputs_exit_2_without_a_traceback(self):
        self.assertEqual(run(*self.base, "--db", str(self.d / "no" / "such.sqlite"), "dough")[0], 2)
        self.assertEqual(run("find", self.f, "--text", "title", "--id", "nope", "dough")[0], 2)
        self.assertEqual(run("find", str(self.d / "absent.csv"), "--text", "title", "dough")[0], 2)

    def test_lines_that_hold_no_object_are_skipped(self):
        p = self.d / "odd.jsonl"
        p.write_text('[1, 2]\n"x"\n{"title": "dough"}\n', encoding="utf-8")
        c, out, _ = run("find", str(p), "--text", "title", "dough", "--json")
        self.assertEqual((c, json.loads(out)["rows"]), (0, 1))
        self.assertEqual(dw.load(str(p)), [{"title": "dough"}])

    def test_empty_file_and_blank_text(self):
        f = write_jsonl(self.d / "e.jsonl", [])
        self.assertEqual(run("find", f, "--text", "title", "dough")[0], 2)
        f = write_jsonl(self.d / "b.jsonl", [{"title": None}, {"title": "dough"}, {"other": 1}])
        c, out, _ = run("find", f, "--text", "title", "dough", "--json")
        self.assertEqual([h["id"] for h in json.loads(out)["queries"][0]["hits"]], ["2"])


if __name__ == "__main__":
    unittest.main()
