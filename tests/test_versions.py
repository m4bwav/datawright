"""dw.py versions: a history table from dated pulls, and events joined to the version of their date.
harvestwright: book the-data-warehouse-toolkit-3rd-edition (The Data Warehouse Toolkit, 3rd edition, Kimball and Ross) - 2026-12-29"""
import contextlib
import csv
import io
import json
import random
import sys
import tempfile
import unittest
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills" / "datawright" / "scripts"))
import dw  # noqa: E402

A = [{"id": "1", "name": "Ada", "team": "red"}, {"id": "2", "name": "Bo", "team": "red"}, {"id": "3", "name": "Cy", "team": "blue"}]


def but(rows, key, **new):
    return [{**r, **new} if r["id"] == key else r for r in rows]


class Case(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        self.db = str(self.dir / "h.db")

    def tearDown(self):
        self.tmp.cleanup()

    def add(self, *pulls, **kw):
        return dw.versions_add(list(pulls), self.db, "t", ["id"], **kw)

    def spans(self, key="1", col="team"):
        rows = dw.versions_rows(self.db, "t")[0]
        return [(r[col], r["valid_from"], r["valid_to"]) for r in sorted(rows, key=lambda r: r["valid_from"]) if r["id"] == key]

    def file(self, name, rows):
        p = self.dir / name
        if name.endswith(".json"):
            p.write_text(json.dumps(rows), encoding="utf-8")
        else:
            with open(p, "w", newline="", encoding="utf-8") as f:
                w = csv.DictWriter(f, fieldnames=list(rows[0]) if rows else ["id"])
                w.writeheader()
                w.writerows(rows)
        return str(p)

    def run_cli(self, *args):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = dw.main(["versions", *map(str, args)])
        return code, out.getvalue(), err.getvalue()


class Add(Case):
    def test_values_that_go_blank_are_counted(self):
        self.add(("2026-01-01", A), track=["team"])
        r = self.add(("2026-02-01", but(but(A, "1", team=""), "2", name=" ")))[0]
        self.assertEqual((r["blanked"], r["blanked_everywhere"]), ({"team": 1}, {"name": 1}))  # Ada's team stands in her older version, Bo's name is gone
        old, new = self.file("p-2026-03-01.csv", but(A, "1", team="")), self.file("p-2026-04-01.csv", but(but(A, "1", team=""), "3", name="", team=""))
        self.run_cli("add", self.db, old, "--table", "t", "--key", "id")
        out = self.run_cli("add", self.db, new, "--table", "t", "--key", "id")[1]
        self.assertIn("blank now: team 1", out)
        self.assertIn("name 1", out.split("in every version")[1])
        r = self.add(("2026-05-01", [{"id": x["id"], "team": x["team"]} for x in A]), columns_changed=True)[0]
        self.assertEqual((r["blanked"], r["blanked_everywhere"]), ({}, {}))  # a column that is gone is named as such

    def test_a_change_closes_the_old_row_and_opens_a_new_one(self):
        r = self.add(("2026-01-01", A), ("2026-02-01", but(A, "1", team="blue")), ("2026-03-01", but(A, "1", team="red")))
        self.assertEqual([(x["new"], x["changed"], x["dropped"]) for x in r], [(3, 0, 0), (0, 1, 0), (0, 1, 0)])
        self.assertEqual(self.spans(), [("red", "2026-01-01", "2026-02-01"), ("blue", "2026-02-01", "2026-03-01"), ("red", "2026-03-01", dw.FAR)])
        self.assertEqual(self.spans("2"), [("red", "2026-01-01", dw.FAR)])

    def test_the_same_pulls_again_write_nothing(self):
        pulls = [("2026-01-01", A), ("2026-02-01", but(A, "1", team="blue"))]
        self.add(*pulls)
        before = dw.versions_rows(self.db, "t")
        self.assertTrue(all(r["loaded_before"] for r in self.add(*pulls)))
        shuffled = [{"team": r["team"], "name": r["name"], "id": r["id"] + ".0"} for r in reversed(pulls[1][1])]
        self.assertTrue(self.add(("2026-02-01", shuffled))[0]["loaded_before"])
        self.assertEqual(dw.versions_rows(self.db, "t"), before)

    def test_an_id_written_as_a_decimal_is_the_same_key_and_codes_are_not_numbers(self):
        self.add(("2026-01-01", A), ("2026-02-01", [{**r, "id": r["id"] + ".0"} for r in but(A, "1", team="blue")]))
        self.assertEqual(self.spans(), [("red", "2026-01-01", "2026-02-01"), ("blue", "2026-02-01", dw.FAR)])
        codes = [{"id": k, "v": "a"} for k in ("007", "7", "1E5", "100000", "0E1", "0E2")]
        self.assertEqual(dw.versions_add([("2026-01-01", codes)], self.db, "codes", ["id"])[0]["new"], 6)

    def test_a_key_that_goes_and_comes_back_leaves_a_gap(self):
        r = self.add(("2026-01-01", A), ("2026-02-01", A[1:]), ("2026-03-01", A))
        self.assertEqual((r[1]["dropped"], r[2]["back"], r[2]["new"]), (1, 1, 0))
        self.assertEqual(self.spans(), [("red", "2026-01-01", "2026-02-01"), ("red", "2026-03-01", dw.FAR)])

    def test_with_partial_pulls_a_missing_key_stays(self):
        self.add(("2026-01-01", A), ("2026-02-01", but(A, "1", team="blue")[:1]), partial=True)
        self.assertEqual(self.spans("3"), [("blue", "2026-01-01", dw.FAR)])
        self.assertEqual(self.add(("2026-03-01", A[2:]))[0]["dropped"], 0)  # the rule is remembered
        self.assertEqual(self.add(("2026-04-01", []))[0]["dropped"], 0)

    def test_a_pull_that_was_cut_short_is_refused_and_nothing_is_written(self):
        many = [{"id": str(i), "team": "x"} for i in range(100)]
        self.add(("2026-01-01", many))
        for rows in (many[:79], many[:80], [], many[:98] + [{"id": "98", "team": None}]):
            with self.assertRaisesRegex(ValueError, "cut short"):
                self.add(("2026-02-01", many), ("2026-02-02", rows))
        self.assertEqual(dw.versions_rows(self.db, "t")[1], ["2026-01-01"])
        self.assertEqual(self.add(("2026-02-01", [r for r in many if int(r["id"]) % 5]))[0]["dropped"], 20)
        self.assertEqual(self.add(("2026-02-02", []), max_drop=1)[0]["dropped"], 80)

    def test_only_tracked_columns_open_a_version_and_the_rest_is_corrected_everywhere(self):
        r = self.add(("2026-01-01", A), ("2026-02-01", but(A, "1", team="blue")), ("2026-03-01", but(A, "1", team="blue", name="Ada L.")),
                     ("2026-03-02", but(A, "1", team="blue", name="Ada L.")), track=["team"])
        self.assertEqual([(x["changed"], x["overwritten"]) for x in r[2:]], [(0, 1), (0, 0)])
        self.assertEqual([s[0] for s in self.spans(col="name")], ["Ada L.", "Ada L."])
        r = self.add(("2026-04-01", but(A, "1", team="green", name="Ada")))
        self.assertEqual([s[0] for s in self.spans(col="name")], ["Ada"] * 3)
        with self.assertRaisesRegex(ValueError, "same rule throughout"):
            self.add(("2026-05-01", A), track=["name"])

    def test_ignored_columns_stay_out(self):
        r = self.add(("2026-01-01", but(A, "1", fetched="9:00")), ("2026-02-01", [{**x, "fetched": "9:05"} for x in A]), ignore=["fetched"])
        self.assertEqual((r[1]["changed"], r[1]["columns"]), (0, []))
        with self.assertRaisesRegex(ValueError, "key column"):
            dw.versions_add([("2026-01-01", A)], self.db, "other", ["id"], ignore=["id"])

    def test_a_column_called_rowid_is_only_a_column(self):
        a = [{"id": i, "rowid": r, "p": "1"} for i, r in (("1", "7"), ("2", "7"), ("3", "9"))]
        self.add(("2026-01-01", a), ("2026-01-02", but(a, "1", p="2")), ("2026-01-03", but(a, "1", p="2")[:2]))
        self.assertEqual(self.spans(col="p"), [("1", "2026-01-01", "2026-01-02"), ("2", "2026-01-02", dw.FAR)])
        self.assertEqual(self.spans("2", "p"), [("1", "2026-01-01", dw.FAR)])
        self.assertEqual(self.spans("3", "p"), [("1", "2026-01-01", "2026-01-03")])
        with self.assertRaisesRegex(ValueError, "rename one"):
            dw.versions_add([("2026-01-01", [{"id": "1", "RowID": "1", "_rowid_": "1", "oid": "1"}])], self.db, "u", ["id"])

    def test_other_columns_need_consent(self):
        wide = [{**r, "city": "Rome"} for r in A]
        self.add(("2026-01-01", A))
        with self.assertRaisesRegex(ValueError, "other columns than the history: city"):
            self.add(("2026-02-01", wide))
        self.assertEqual(self.add(("2026-02-01", wide), columns_changed=True)[0]["changed"], 3)
        self.assertEqual([s[0] for s in self.spans(col="city")], [None, "Rome"])
        self.assertEqual(self.add(("2026-03-01", A), columns_changed=True)[0]["columns"], ["city"])
        self.assertEqual([s[0] for s in self.spans(col="city")], [None, "Rome", None])

    def test_pulls_out_of_order_or_twice_on_a_day_are_refused(self):
        self.add(("2026-02-01", A), ("2026-01-01", A))  # one call sorts them
        for on, text in (("2026-01-15", "older than the newest"), ("2026-02-01", "loaded already with other rows")):
            with self.assertRaisesRegex(ValueError, text):
                self.add((on, but(A, "1", team="blue")))
        self.assertEqual(self.add(("2026-02-01T18:00:00", but(A, "1", team="blue")))[0]["changed"], 1)

    def test_bad_input_writes_nothing(self):
        for rows, text in ((A + A[:1], "duplicate key"), (A + [{"id": "", "team": "x"}], "empty key"), ([{"name": "x"}], "no column 'id'"),
                           ([{**r, "valid_to": "x"} for r in A], "it is a history already"), ([], "no history yet")):
            with self.assertRaisesRegex(ValueError, text):
                self.add(("2026-01-01", rows))
        with self.assertRaisesRegex(ValueError, "no column 'colour'"):
            self.add(("2026-01-01", A), track=["colour"])
        self.assertFalse(Path(self.db).exists())
        dw.upsert(A, self.db, "t", ["id"])
        with self.assertRaisesRegex(ValueError, "was not made by"):
            self.add(("2026-01-01", A))

    def test_every_pull_can_be_read_back_from_a_random_history(self):
        rnd = random.Random(3)
        pulls, state = [], {str(i): {"id": str(i), "a": "0", "b": "0"} for i in range(40)}
        for day in range(1, 29):
            for k in rnd.sample(sorted(state), 5):
                state[k] = {**state[k], rnd.choice("ab"): str(rnd.randrange(3))}
            for k in [str(rnd.randrange(60)) for _ in range(3)]:
                state.pop(k, None) if k in state and len(state) > 30 else state.setdefault(k, {"id": k, "a": "0", "b": "0"})
            pulls.append((f"2026-01-{day:02}", list(state.values())))
        for p in pulls:
            self.add(p)
        rows, days, _ = dw.versions_rows(self.db, "t")
        self.assertEqual(days, [p[0] for p in pulls])
        for on, want in pulls:
            got = [{c: r[c] for c in ("id", "a", "b")} for r in dw.versions_at(rows, on)]
            self.assertEqual(sorted(got, key=str), sorted(want, key=str), on)
        r = dw.versions_check(rows, ["id"])
        self.assertEqual((r["overlap"], r["two_open"], r["backwards"], r["repeats"]), ([], [], [], 0))


class Check(unittest.TestCase):
    def test_each_fault_is_named(self):
        rows = [dict(id=i, v=v, valid_from=a, valid_to=b) for i, v, a, b in (
            ("ok", "a", "2026-01-01", "2026-02-01"), ("ok", "b", "2026-02-01", dw.FAR),
            ("two", "a", "2026-01-01", dw.FAR), ("two", "b", "2026-02-01", dw.FAR),
            ("lap", "a", "2026-01-01", "2026-03-01"), ("lap", "b", "2026-02-01", "2026-02-10"), ("lap", "c", "2026-02-20", "2026-04-01"),
            ("back", "a", "2026-03-01", "2026-02-01"), ("day", "a", "2026-03-01", "2026-03-01"),
            ("gap", "a", "2026-01-01", "2026-02-01"), ("gap", "a", "2026-02-02", dw.FAR),
            ("same", "a", "2026-01-01", "2026-02-01"), ("same", "a", "2026-02-01", dw.FAR))]
        r = dw.versions_check(rows, ["id"])
        self.assertEqual([x[0] for x in r["two_open"]], [["two"]])
        self.assertEqual([x[0][0] for x in r["overlap"]], ["two", "lap", "lap"])  # the long row covers both later ones
        self.assertEqual([x[0][0] for x in r["backwards"]], ["back", "day"])
        self.assertEqual(r["gaps"], [[["gap"], "2026-02-01", "2026-02-02"]])
        self.assertEqual((r["repeats"], r["keys"]), (1, 7))


class Join(Case):
    def setUp(self):
        super().setUp()
        self.add(("2026-01-01", A), ("2026-02-01", but(A, "1", team="blue") + [{"id": "4", "name": "Di", "team": "red"}]), ("2026-03-01", A[:2] + [{"id": "4", "name": "Di", "team": "red"}]))

    def join(self, *facts, **kw):
        rows, pulls, _ = dw.versions_rows(self.db, "t")
        return dw.versions_join(rows, pulls, [dict(who=k, day=d) for k, d in facts], ["id"], ["who"], "day", **kw)

    def test_a_fact_gets_the_version_of_its_date(self):
        out, n = self.join(("1", "2026-01-31"), ("1.0", "2026-02-01"), ("1", "2026-02-28T23:59:59"), ("1", "2026-03-01"), ("1", "2027-01-01"))
        self.assertEqual([o["team"] for o in out], ["red", "blue", "blue", "red", "red"])
        self.assertEqual((n["matched"], n["differs"]), (5, {"team": 2}))

    def test_facts_without_a_version_stay_with_the_reason(self):
        out, n = self.join(("9", "2026-01-05"), ("1", "2025-12-31"), ("4", "2026-01-15"), ("3", "2026-03-01"), ("1", "soon"), ("1", ""), ("3", "2026-02-10"))
        self.assertEqual([o["team"] for o in out], [None] * 6 + ["blue"])
        self.assertEqual([n[k] for k in ("facts", "matched", "no such key", "before the history begins", "key not there on that date", "date not readable", "not_today")], [7, 1, 1, 1, 2, 2, 1])

    def test_from_start_covers_the_first_pull_only(self):
        out, n = self.join(("1", "2020-01-01"), ("4", "2020-01-01"), from_start=True)
        self.assertEqual([o["team"] for o in out], ["red", None])
        self.assertEqual(out[0]["valid_from"], "")

    def test_facts_between_two_pulls_that_differ_are_counted(self):
        n = self.join(("1", "2026-01-01"), ("1", "2026-01-02"), ("1", "2026-02-15"), ("2", "2026-01-15"), ("1", "2026-03-05"))[1]
        self.assertEqual(n["between_pulls"], 2)

    def test_day_first_dates_and_columns_of_the_same_name(self):
        rows, pulls, _ = dw.versions_rows(self.db, "t")
        out, _ = dw.versions_join(rows, pulls, [{"id": "1", "team": "mine", "day": "05/02/2026"}, {"id": "1", "team": "mine", "day": "28/02/2026"}], ["id"], ["id"], "day")
        self.assertEqual([(o["team"], o["team_then"]) for o in out], [("mine", "blue")] * 2)
        with self.assertRaisesRegex(ValueError, "no column 'when'"):
            dw.versions_join(rows, pulls, out, ["id"], ["id"], "when")


class Cli(Case):
    def test_from_files_to_joined_facts(self):
        one, two = self.file("team-2026-01-01.csv", A), self.file("team_20260201.json", but(A, "1", team="blue"))
        code, out, _ = self.run_cli("add", self.db, two, one, "--table", "t", "--key", "id")
        self.assertEqual(code, 0)
        self.assertIn("2026-02-01: 3 rows -> new 0  changed 1  gone 0", out)
        self.assertIn("nothing to do", self.run_cli("add", self.db, one, "--table", "t", "--key", "id")[1])
        code, out, _ = self.run_cli("check", self.db, "--key", "id")
        self.assertEqual((code, "at most one row for any date" in out), (0, True))
        code, out, _ = self.run_cli("at", self.db, "2026-01-15", "--key", "id")
        self.assertIn("id=1  name=Ada  team=red", out)
        self.assertIn("begins on 2026-01-01", self.run_cli("at", self.db, "2025-01-15", "--key", "id")[1])
        facts, done = self.file("sales.csv", [{"id": "1", "day": "2026-01-20", "sum": "5"}, {"id": "9", "day": "2026-01-20", "sum": "5"}]), self.dir / "out.csv"
        code, out, _ = self.run_cli("join", self.db, facts, "--key", "id", "--date", "day", "--out", done)
        self.assertEqual(code, 1)
        self.assertIn("1 without one: no such key", out)
        self.assertIn("team 1 (100%)", out)
        self.assertEqual([r["team"] for r in csv.DictReader(open(done, encoding="utf-8", newline=""))], ["red", ""])
        code, out, _ = self.run_cli("join", self.db, facts, "--key", "id", "--date", "day", "--json")
        self.assertEqual(json.loads(out)["matched"], 1)

    def test_a_history_made_elsewhere(self):
        p = self.file("scd.csv", [{"id": "1", "v": "a", "start": "2026-01-01", "stop": "2026-01-31"}, {"id": "1", "v": "b", "start": "2026-02-01", "stop": ""}])
        args = ("--key", "id", "--from", "start", "--to", "stop")
        self.assertIn("note 1 gaps", self.run_cli("check", p, *args)[1])
        self.assertNotIn("gaps", self.run_cli("check", p, *args, "--closed")[1])
        self.assertIn("0 rows on 2026-01-31", self.run_cli("at", p, "2026-01-31", *args)[1])
        self.assertIn("v=a", self.run_cli("at", p, "2026-01-31", *args, "--closed")[1])
        bad = self.file("bad.csv", [{"id": "1", "valid_from": "2026-01-01", "valid_to": ""}, {"id": "1", "valid_from": "2026-02-01", "valid_to": ""}, {"id": "2", "valid_from": "?", "valid_to": ""}])
        code, out, _ = self.run_cli("check", bad, "--key", "id")
        self.assertEqual(code, 1)
        for text in ("FAIL 1 times two rows hold", "FAIL 1 keys with more than one open row", "FAIL 1 rows without a readable date"):
            self.assertIn(text, out)
        self.assertEqual(self.run_cli("at", bad, "2026-01-05", "--key", "id")[0], 2)
        lap = self.file("lap.csv", [{"id": "1", "valid_from": "2026-01-01", "valid_to": ""}, {"id": "1", "valid_from": "2026-02-01", "valid_to": ""}])
        code, _, err = self.run_cli("join", lap, self.file("f.csv", [{"id": "1", "day": "2026-02-02"}]), "--key", "id", "--date", "day")
        self.assertEqual((code, "two rows for one date" in err), (2, True))

    def test_a_column_that_always_changes_gets_a_warning(self):
        many = [{"id": str(i), "v": "x"} for i in range(20)]
        a, b = self.file("p-2026-01-01.csv", [{**r, "seen": "9:00"} for r in many]), self.file("p-2026-01-02.csv", [{**r, "seen": "9:05"} for r in many])
        self.assertIn("warn seen: changed in 20 of 20 rows", self.run_cli("add", self.db, a, b, "--table", "t", "--key", "id")[1])

    def test_out_never_replaces_a_file_it_reads(self):
        self.add(("2026-01-01", A))
        facts = self.file("f.csv", [{"id": "1", "day": "2026-01-02"}])
        before = Path(self.db).read_bytes(), Path(facts).read_bytes()
        for args in (("at", self.db, "2026-01-01", "--out", self.db), ("join", self.db, facts, "--date", "day", "--out", self.db),
                     ("join", self.db, facts, "--date", "day", "--out", facts)):
            code, _, text = self.run_cli(*args, "--key", "id")
            self.assertEqual(code, 2, text)
            self.assertIn("files read", text)
        self.assertEqual((Path(self.db).read_bytes(), Path(facts).read_bytes()), before)

    def test_an_empty_key_is_named(self):
        p = self.file("p-2026-01-01.csv", A)
        for key in ("", " , "):
            code, _, text = self.run_cli("add", self.db, p, "--table", "t", "--key", key)
            self.assertEqual((code, "names no column" in text), (2, True), text)

    def test_the_end_may_be_missing_in_the_first_row_of_a_json_history(self):
        h = self.file("h.json", [{"id": "1", "valid_from": "2026-01-01"}, {"id": "2", "valid_from": "2026-01-01", "valid_to": "2026-02-01"}])
        self.assertEqual(self.run_cli("check", h, "--key", "id")[0], 0)

    def test_dates_that_could_be_either_way_round_get_a_note(self):
        self.add(("2026-01-01", A))
        for days, note in ((("03/04/2026", "05/06/2026"), True), (("03/04/2026", "25/06/2026"), False), (("03/04/2026", "05/26/2026"), False), (("2026-03-04", ""), False)):
            f = self.file("f.csv", [{"id": "1", "day": d} for d in days])
            self.assertEqual("month first" in self.run_cli("join", self.db, f, "--key", "id", "--date", "day")[1], note, days)

    def test_wrong_calls_end_with_2_and_say_why(self):
        plain, dated = self.file("team.csv", A), self.file("team-2026-01-01.csv", A)
        self.run_cli("add", self.db, dated, "--table", "t", "--key", "id")
        self.run_cli("add", self.db, dated, "--table", "u", "--key", "id")
        for args, text in ((("add", self.db, plain, "--table", "t"), "no date like"), (("add", self.db, dated), "needs one or more pulls and --table"),
                           (("add", self.db, plain, dated, "--table", "t", "--on", "2026-05-05"), "--on dates one pull"), (("add", self.db, plain, "--table", "t", "--on", "soon"), "not a date"),
                           (("add", self.db, dated, dated, "--table", "t"), "two pulls dated"), (("add", self.db, dated, "--table", "t", "--max-drop", "20"), "share from 0 to 1"),
                           (("at", self.db, "--table", "t"), "at needs a date"), (("at", self.db, "2026-13-45", "--table", "t"), "not a date"), (("at", self.db, "2026-01-01"), "--table one of t, u"),
                           (("at", self.db, "2026-01-01", "--table", "x"), "no history 'x'"), (("check", self.dir / "none.db"), "not found"), (("check", plain), "no column 'valid_from'"),
                           (("join", self.db, plain, "--table", "t"), "join needs --date"), (("join", self.db, plain, "--table", "t", "--date", "day"), "no column 'day'")):
            code, _, err = self.run_cli(*args, "--key", "id")
            self.assertEqual(code, 2, args)
            self.assertIn(text, err)
        self.assertEqual(self.run_cli("check", self.db, "--table", "t", "--key", "nope")[0], 2)


class Stamps(unittest.TestCase):
    def test_days_and_times_sort_as_text(self):
        for v, want in (("2026-12-29", "2026-12-29"), ("20261229", "2026-12-29"), ("12/29/2026", "2026-12-29"), ("2026-12-29T00:00:00", "2026-12-29"), ("2026-12-29 09:00", "2026-12-29T09:00:00"),
                        ("2026-12-29T01:00:00+02:00", "2026-12-28T23:00:00"), ("2026-12-29T09:00:00Z", "2026-12-29T09:00:00"), ("9999-12-31", dw.FAR), ("next week", None), ("", None), ("7", None)):
            self.assertEqual(dw.stamp(v), want, v)
        self.assertEqual(dw.stamp("05/02/2026", True), "2026-02-05")

    def test_the_date_in_a_file_name(self):
        for name, want in (("p-2026-12-29.csv", "2026-12-29"), ("p20261229.csv", "2026-12-29"), ("2025-01-01/p_2026_12_29_final.csv", "2026-12-29"), ("p-2026-13-01.csv", None), ("p-120261229.csv", None), ("p.csv", None)):
            self.assertEqual(dw.pull_date(name), want, name)


if __name__ == "__main__":
    unittest.main()
