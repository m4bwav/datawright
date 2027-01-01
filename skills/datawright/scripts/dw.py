#!/usr/bin/env python3
# harvestwright: book the-data-warehouse-toolkit-3rd-edition (The Data Warehouse Toolkit, 3rd edition, Kimball and Ross; dw.py versions) - 2026-12-29
# harvestwright: book joe-reis-matt-housley-fundamentals-of (Fundamentals of Data Engineering, Reis and Housley; late, with the chain ladder of Mack 1993 https://doi.org/10.2143/AST.23.2.2005092) - 2026-12-22
# harvestwright: 2502.03012 https://arxiv.org/abs/2502.03012 (Hahn, Omerovic and Waltl 2026, counts against the same season a year before, dw.py shift) tier - 2026-12-22
# harvestwright: paper atl-fha-race-nn https://doi.org/10.1108/03074350010766503 (Non-linearity in race and FHA mortgage lending, dw.py bins) - 2026-12-20
# harvestwright: paper rosen-hedonic https://doi.org/10.1086/260169 (Rosen 1974; Kaplan-Meier survival and Wickham tidy wide-table check from papers round 3, item km-survival; Anselin and Bera 1998 Moran's I; Geltner 1993 unsmoothing; arXiv:2312.06531 spatial conformal; Quintos quantile equity; arXiv:2611.27009 Fair Property Tax debias weights, item fair-tax-debias) - 2026-12-12
# harvestwright: paper lo-vei-ci https://www.iaao.org/wp-content/uploads/Standard_on_Ratio_Studies.pdf (IAAO 2026 Appendix E step 6, VEI confidence interval) - 2026-12-12
# harvestwright: paper 1905.03222 https://arxiv.org/abs/1905.03222 (Romano, Patterson and Candes, Conformalized Quantile Regression) - 2026-12-12
# harvestwright: paper fhfa-wp2101 https://www.fhfa.gov/research/papers/wp2101 (Contat and Larson 2024, repeat-sales aggregation index, repeat --by) tier - 2026-12-22
# harvestwright: paper lo-repeat-sales https://www.jstor.org/stable/2283050 (Bailey, Muth and Nourse 1963; Case and Shiller 1987, repeat-sales index) - 2026-12-12
# harvestwright: paper iaao-ratio-2013 https://www.iaao.org/media/standards/Standard_on_Ratio_Studies.pdf (IAAO Standard on Ratio Studies, 2026 edition) - 2026-12-12
# harvestwright: paper 2107.07511 https://arxiv.org/abs/2107.07511 (Angelopoulos and Bates, A Gentle Introduction to Conformal Prediction) - 2026-12-12
# harvestwright: ssrn-7460013 https://doi.org/10.2139/ssrn.7460013 (Vochozka and Vrbka 2026, per-group and rolling conformal calibration with a publication lag) - 2026-12-22
# harvestwright: paper 2610.10168 https://arxiv.org/abs/2610.10168 (Sen and Saha 2026, ranges from the neighbours' calibration errors, conformal --near) tier - 2026-12-24
# harvestwright: paper 2610.40340 https://arxiv.org/abs/2610.40340 (Conformal ordering, calibration pairs for the order of a ranked list, dw.py order) tier - 2026-12-24
# harvestwright: paper 2610.15672 https://arxiv.org/abs/2610.15672 (published margins of error decide who is on a top list; with W7221723494, dw.py top) tier - 2026-12-25
# harvestwright: jptaa-cod-interval https://doi.org/10.63642/1357-1419.1115 (Davis and Gold 2010, intervals for the COD; abstract read, the steps are from the IAAO standard, Appendix D.6, after Bonett and Seier 2006; dw.py ratio) tier - 2026-12-23
# harvestwright: ap-pandera https://github.com/unionai-oss/pandera tier - 2026-12-04
# harvestwright: synvia-corp-awesome-ai-video-models https://github.com/synvia-corp/Awesome-AI-Video-Models (dw.py peers) tier - 2026-12-23
# harvestwright: ishandutta2007-vishnu https://github.com/ishandutta2007/Vishnu (finding near-same names; dw.py near) tier - 2026-12-23
# harvestwright: book elements-of-statistical-learning, islp-website, statistical-rethinking, python-for-data-analysis (Hastie et al.; James et al.; McElreath; McKinney) - 2026-12-04
# harvestwright: paper jrefe-assessed-value-index https://doi.org/10.1007/BF00174805 (Clapp and Giaccotto 1992, assessed value method; read through de Haan, van der Wal and de Vries 2009, doi 10.3233/JEM-2009-0317, sale price appraisal ratio; dw.py spar) tier - 2026-12-22
# harvestwright: book measure-cybersecurity-risk-2nd (Hubbard and Seiersen) - 2026-12-12
# harvestwright: book building-data-products-by-jean-georges (Building Data Products, Perrin) - 2026-12-12
# harvestwright: book python-for-ai-and-data-analysis (Python for AI and Data Analysis, Schildgen) - 2026-12-12
# harvestwright: book data-science-for-business-foster-provost, hands-on-machine-learning-with-scikit, interpretable-ai-building-explainable-machine-learning, weapons-of-math-destruction-cathy-o (Provost and Fawcett; Geron; Thampi; O'Neil) - 2026-12-05
"""dw.py - datawright helpers, standard library only.

  dw.py diff OLD NEW --key COL [--fields a,b] [--move 0.10] [--json] [--min-rows 30]
      Change data capture between two snapshots (CSV or JSON list of objects).
      Fingerprints each row by key + chosen fields and reports
      new / dropped / changed / unchanged, plus per-field appeared / gone counts.
      --move: a numeric field only counts as changed when it moves by more
      than this fraction (0.10 = 10 percent). "cut short?" in the output: the
      dropped rows are missing as in a pull that broke off, not as deleted ones.
      Exit 0 = no changes, 1 = changes found, 2 = usage or input error.

  dw.py profile FILE [--min-rows 30] [--json]
      Row count, nulls, distinct, min/max/median per column; columns with
      fewer than --min-rows non-null values are marked "thin". Warns on what
      needs a look, e.g. dates piled up on the 1st of a month or 1 January.
      --schema-out FILE also writes a draft schema to hand-edit (type,
      nullable, unique, min/max, allowed set when distinct <= 20).

  dw.py check FILE --schema S [--min-rows 30] [--key COL] [--show 5] [--json]
      Validate every rule of a saved schema at once and list each failing
      column/rule with its count and sample keys (row numbers by default).
      Columns with fewer than --min-rows non-null values report "thin".
      Exit 0 = pass, 1 = a rule failed, 2 = usage or input error.
      Column rules: type, nullable, unique, min, max, allowed, max_null_share,
      pattern (full-match regex) with max_invalid_share (default 0), and
      required (default true; false lets the column be absent). Dataset
      rules under "dataset": min_rows, fresh {column, max_age_days}. An
      optional header (id, version, status, owner, description) turns on
      a warning for columns without a "description".

  dw.py schema-diff OLD.json NEW.json [--for files|readers|both] [--json]
      Label each change between two schema versions major (removed or
      retyped column, narrowed min/max/allowed, nullable or required turned
      off/on, tighter share or dataset rule, changed pattern), minor (new
      column or rule, loosened rule) or patch (description, tags, header
      text), and suggest the version bump. Two lines name whom the change
      breaks: files that kept to OLD, programs written for OLD. --for calls
      major what breaks that side.
      Exit 0 = no major change, 1 = a major change, 2 = usage or input error.

  dw.py index build DB --root RUNS --key COL [--glob '*.csv'] | runs DB | new DB --since RUN | history DB KEY.. | seen DB KEY..
      One sqlite file over many run folders. `runs` marks a run that lacks
      rows as if it was cut short, held against the last whole one.

  dw.py upsert FILE DB --table T --key COL [--delete] [--max-drop 0.2] [--keep-filled] [--json]
      Insert or update FILE's rows into a sqlite table by key. Creates the
      table (TEXT columns, unique key) and adds new columns as they appear.
      Rows whose values did not change are left alone, so a rerun of the
      same file reports 0 inserted, 0 updated. --delete: FILE is the whole
      table, so rows it lacks are removed. Refused, with nothing written, when
      FILE looks cut short: rows gone at one end, or over --max-drop of them.
      Exit 0 = ok, 2 = usage or input error (duplicate or empty key).

  dw.py groups FILE --group COL --value COL [--min-rows 30] [--fdr 0.10]
              [--boot 1000] [--seed 0] [--json]
      Scan groups for ones whose median differs from the overall median.
      Per group: rows, median, ratio to the overall median, a bootstrap
      standard error of the median, and an exact two-sided sign test against
      the overall median. p-values are corrected across all groups tested
      (Benjamini-Hochberg false discovery rate); thin groups are reported
      thin and never tested. Prints how many hits chance alone would give.
      Exit 0 = no group flagged, 1 = groups flagged, 2 = usage or input error.

  dw.py join LEFT RIGHT --key COL [--right-key COL] [--expect many-to-one] [--json]
      Report what a join on KEY would do before you run it: rows and
      duplicate keys on each side, keys found on one side only, empty keys,
      and the row count an inner join would produce (duplicate keys on both
      sides multiply rows). --expect one-to-one|many-to-one|one-to-many
      fails when a side that should be unique is not.
      Exit 0 = matches the expectation, 1 = it does not, 2 = usage or input error.

  dw.py series FILE --time COL [--key COL] [--json]
      Time column health per series: empty and unparsed timestamps,
      duplicates, out-of-order rows, median interval, gaps over 2x the
      median, mixed UTC offsets, integer epoch unit (s/ms/us/ns), and the
      longest run of one value in each numeric column (warn at 10% of rows).
      Exit 0 = ok, 1 = duplicates, unparsed or out-of-order rows, 2 = input error.

  dw.py totals FILE [--value COL,...] [--by COL,...] [--show 20] [--json]
      Rows that hold the sum of other rows (Sex: Total; County: California),
      found from the numbers and not only from the names, in every column of
      levels, subtotals too; and how many times too high a SUM over the file is.
      Exit 0 = none, 1 = there are such rows, 2 = usage or input error.

  dw.py late FILE --event COL --arrived COL [--by day|week|month|quarter|year] [--count COL]
              [--as-of DATE] [--since DATE] [--horizon DAYS] [--enough 0.95] [--show 6] [--json]
      Is the newest month low, or only not all in yet? From the day each row
      happened and the day it came in: the share of each recent period that is
      in, the count to expect, every period at the age the newest one has now,
      and how long to wait until --enough of a period is in. The growth still to
      come is the middle one of the last few periods, step by step (a chain
      ladder on medians); the same sum on earlier periods, as they stood then,
      gives the range (it held 79 to 98% of the final counts by month on three
      sets of public records, 60 to 87% by quarter on one). A row counts when it
      came in within --horizon days of its event (default a third of the history,
      at most 365). --count COL for a
      file already counted per pair of days, or to add up an amount. FILE may
      also come from `index build`: then leave out --arrived, and the first run
      that holds a key is its arrival.
      Exit 0 = every finished period shown is in, 1 = one is not, 2 = usage or
      input error, or too little history.

  dw.py corr FILE [--cols a,b] [--min 0.9] [--perm 0] [--json]
      Pearson and Spearman for each numeric pair; lists pairs with |r| >= --min
      and the column a greedy filter would drop (higher mean |r| to the rest);
      warns when the two differ by > 0.1. For pruning predictors, not cause.
      --shape finds what these two miss: curves that turn, a category that goes
      with a number, two categories. --to COL ranks every column by how much it
      says about COL. Both bin the numbers, test against chance and correct for
      the number of pairs. Exit 0 = no pair listed, 1 = pairs listed, 2 = input
      error.

  dw.py range TRAIN NEW [--cols a,b] [--key COL] [--json]
      NEW values below TRAIN's min or above its max (numeric columns) and
      categories unseen in TRAIN (text columns with <= 50 distinct values).
      Exit 0 = none, 1 = some (predictions there extrapolate), 2 = input error.

  dw.py lift FILE --score COL --label COL [--depths 0.05,0.1,0.2]
              [--benefit TP,FP,FN,TN] [--budget N] [--deploy-rate R] [--json]
      Ranking quality of a scored file: base rate, majority-class accuracy,
      AUC (rank sum, ties averaged), hit rate and lift at each depth. With a
      benefit matrix (value per row of each outcome against doing nothing):
      expected profit per row at every cut-off, the best one, and the best
      within --budget targeted rows. --deploy-rate re-weights to the class
      rate expected in use. Warns on a 0.5 cut-off that predicts nobody, a
      deploy rate unlike the file's, and a matrix that counts a gain twice.
      Exit 0 = ok, 1 = warnings, 2 = usage or input error.

  dw.py drift OLD NEW [--cols a,b] [--psi 0.2] [--json]
      Per column: change in empty share; numeric PSI over OLD's deciles and
      the centre shift in OLD standard deviations; categorical PSI and new
      categories. PSI over 0.2 is an industry convention, not a test.
      Exit 0 = no warnings, 1 = a column warns, 2 = usage or input error.

  dw.py split FILE --key COL --test 0.2 [--seed S] --out-train A --out-test B
      Stable train/test split by a hash of seed + key: adding rows never
      moves an existing key, and repeated keys stay on one side.
      Exit 0 = ok, 1 = duplicate or empty keys reported, 2 = input error.

  dw.py sim RANGES.csv --expr FORMULA [--n 10000] [--seed 0] [--over X ...] [--tol 0.02] [--json]
      Monte Carlo from 90% ranges: RANGES has name,dist,lo,hi (dist lognormal,
      normal, uniform, beta on 0..1) or name,dist,p (binary). FORMULA is
      arithmetic over the names only. Prints P5/P10/P50/P90/P95, the mean,
      the formula at input means and medians beside it (flaw of averages),
      P(result > X) per --over, and whether a second seed moves P5/P95 more
      than --tol. Exit 0 = ok, 1 = skipped rows, failed trials or unstable
      tails, 2 = usage or input error.

  dw.py calibrate FILE [--nominal 0.9] [--json]
      Score an estimator: rows of lo,hi,actual (90% ranges) give the hit rate
      against --nominal with an exact binomial p; rows of p,outcome (0/1) give
      the Brier score and confidence against accuracy. Labels over- or
      underconfident. Exit 0 = calibrated or thin, 1 = off, 2 = input error.

  dw.py rate --hits H --misses M [--prior-lo L --prior-hi U] [--json]
      Beta posterior mean and 90% interval for a rate seen a few times;
      the prior is uniform or a 90% range. With no hits, also the rule of
      succession. Exit 0 = ok, 2 = usage error.

  dw.py dedupe FILE --key a,b [--keep first|last|merge] --out OUT [--json]
      One row per key. Exact repeats are dropped; keys whose rows differ are
      listed as conflicts with the differing columns. merge fills the kept
      row's blanks from later rows and lists every filled cell.
      Exit 0 = already unique, 1 = repeats or conflicts found, 2 = input error.

  dw.py peers FILE --by a,b --source COL --value COL [--far 5] [--min-groups 3] [--json]
      One thing priced or measured by many sources: which source writes its
      numbers in another unit (cents, per thousand, a slipped decimal)? For each
      source, the middle one of its ratios to the other sources over every group
      (--by) they share. A source at --far times or more is named and set aside,
      then the rest are judged again without it. It needs an honest majority: where
      as many sources write the wrong unit as the right one, it may name an honest
      one, and says "no majority"; where more do, it names honest ones and cannot
      know. A single wrong row is not found.
      Exit 0 = none, 1 = a source named, 2 = usage or input error, or no source
      shares enough groups to be judged.

  dw.py normalize FILE --cols a,b [--map map.csv] --out OUT [--map-out map.csv] [--json]
      Fold spellings that differ only by case or whitespace onto the most
      common spelling (ties: trimmed, then sort order; never row order).
      --map-out saves column,from,to,code (codes by sorted label); --map
      reapplies it, so a rerun changes 0 rows. Exit 0 = no change, 1 = changed.
      A pairs file from near also works as --map: only its yes rows count.

  dw.py near FILE --cols name[,address] [--min 0.6] [--out pairs.csv] [--show 20] [--json]
      Different spellings that may name one thing ("Meridian Holdings Ltd" and
      "MERIDIAN HOLDINGS, Limited"), closest first, for a person to confirm; it
      changes nothing. Rare letter runs count most, so a shared "Inc" says
      little; under about 30 names nothing is rare yet, so give --min 0.3.
      Several columns are compared together. Exit 0 = none, 1 = pairs found, 2 = input error.

  dw.py find FILE --text title,body [--id COL] [--db FILE.sqlite] [--embed MODEL]
              [--pool 200] [--top 10] [--seen IDS.txt] [--queries FILE] [--json] "QUERY" ...
      Rows by meaning. The rows sharing the most telling words with a query
      (BM25 in sqlite's full-text search, word forms folded, first column
      counted twice) are the candidates; --embed lets a local Ollama model
      reorder them (0.8 cosine + 0.2 words). Write a query as a sentence the
      row might contain. A row is listed once, under its best query. --db keeps
      index and vectors, also for several searches at once; --seen leaves out
      ids listed there and adds new ones.
      Exit 0 = rows found, 1 = none, 2 = usage, input or model error.

  dw.py shift FILE --date COL --event DATE [--announced DATE] [--count COL]
              [--every month|week] [--window N] [--from DATE] [--until DATE] [--as-is] [--json]
      Did the number of rows (sales, visits, crashes) change at a date? Rows
      per month or week after the event against the same season before it, and
      that ratio against the same ratio at every earlier date: a change counts
      only when at most 5% of the earlier dates moved as far from the usual.
      --announced puts the comparison season before the news, so a rush ahead
      of the deadline is not the yardstick. --count: rows are already totals.
      The first and newest month are left out, as they may be cut short. A month
      to compare that has no row, an unreadable total or the same row twice stops
      the run unless --as-is is given; rows unlike those before only warn.
      Exit 0 = no change shown, 1 = a change, or too little history to tell,
      2 = usage or input error.

  dw.py usual FILE --time COL --value COL [--per COL] [--by COL,...] [--last N]
              [--season N] [--show 20] [--json]
      Is the newest number out of the ordinary? One row per day, week, month,
      quarter or year. Its distance from a simple forecast is held against the
      distances of the same forecast at up to 60 periods before it. --by judges
      many series and says how many would stand out by chance.
      Exit 0 = nothing unusual, 1 = something is, 2 = usage or input error.

  dw.py duck FILE [--header auto|yes|no] [--json]
      The read_csv(...) call with which DuckDB reads this CSV file whole, each
      option with its reason, tried in DuckDB beside Python's csv module: rows,
      names and every value. Without the duckdb package it prints the options
      and the row count to compare. Exit 0 = DuckDB needs no options,
      1 = use the call, 2 = input error, or no call reads the file as it stands.

  dw.py about [NAME ...]
      Print the notes of a command: how to read its output, what it cannot
      see and what it was measured on. NAME may also be any section of the
      pages in references/; without a name, list them all.
      Exit 0 = found, 2 = no such section, or the pages are not there.

  Every command takes --encoding before the command name (default utf-8-sig),
  e.g. dw.py --encoding cp1252 profile export.csv. A decode error names the
  byte offset.
"""
from __future__ import annotations

import argparse
from array import array
import bisect
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
import csv
from datetime import date, datetime, timedelta, timezone
import difflib
import functools
import gzip
import hashlib
import io
import itertools
import json
import math
import operator
import os
import random
import re
import sqlite3
import statistics
import sys
import time
import unicodedata
from pathlib import Path

ENCODING = "utf-8-sig"
NULLS = {"", "null", "none", "na", "n/a", "nan"}
csv.field_size_limit(2**31 - 1)  # a long text field is data, not an error


def _json_lines(s: str) -> list:
    return [json.loads(l) for l in io.StringIO(s, newline=None) if l.strip()]  # only CR and LF end a line


def load(path: str) -> list[dict]:
    p = Path(path)
    raw = p.read_bytes()
    try:
        text = raw.decode(ENCODING)
    except UnicodeDecodeError as e:
        raise ValueError(f"{path}: not {ENCODING} at byte {e.start} "
                         f"({raw[max(0, e.start - 10):e.start + 10]!r}); try --encoding cp1252") from None
    if p.suffix.lower() in (".json", ".jsonl", ".ndjson"):
        s, data = text.strip(), None
        if p.suffix.lower() == ".json":
            try:
                data = json.loads(s or "[]")
            except ValueError as e:
                try:
                    data = _json_lines(s)
                except ValueError:
                    raise e from None
            if isinstance(data, dict):  # an API answer wraps its rows: {"meta": ..., "results": [...]}
                data = next((v for v in data.values() if isinstance(v, list) and v and all(isinstance(r, dict) for r in v)), [data])
            if not isinstance(data, list):
                raise ValueError(f"{path}: expected a JSON list of objects")
        else:
            data = _json_lines(s)
        return [r for r in data if isinstance(r, dict)]
    return list(csv.DictReader(io.StringIO(text, newline="")))


def iter_rows(path: str):
    """load() one row at a time, for a file too big to hold; only a .json file is still read whole."""
    kind = Path(path).suffix.lower()
    try:
        if kind == ".json":
            yield from load(path)
        elif kind in (".jsonl", ".ndjson"):
            with open(path, encoding=ENCODING) as f:
                yield from (r for r in (json.loads(l) for l in f if l.strip()) if isinstance(r, dict))
        else:
            with open(path, encoding=ENCODING, newline="") as f:
                yield from csv.DictReader(f)
    except UnicodeDecodeError as e:
        raise ValueError(f"{path}: not {ENCODING} (byte {e.object[e.start]:#x}, {e.reason}); try --encoding cp1252") from None


def is_null(v) -> bool:
    return v is None or (isinstance(v, str) and v.strip().lower() in NULLS)


def num(v):
    if is_null(v) or isinstance(v, bool) or isinstance(v, str) and "_" in v:   # float("10_1") is 101: Python's own spelling, in a file it is a code
        return None
    try:
        return float(str(v).replace(",", "").replace("$", "").strip())
    except ValueError:
        return None


def norm(v) -> str:
    if is_null(v):
        return ""
    s = str(v).strip()
    if s.isascii() and s.isdigit():                                            # exact at any length: a float holds 16 digits, an id has more
        return s.lstrip("0") or "0"
    n = num(v)
    if n is None or math.isinf(n) and any(x.isdigit() for x in s):              # 2026122514756e7127 is a trip, not infinity
        return s
    if n.is_integer() and abs(n) < 1e15:
        return str(int(n))
    long = re.fullmatch(r"([-+]?)([\d,]{16,})(\.0*)?", s.replace("$", ""))
    return ("-" if long[1] == "-" else "") + (long[2].replace(",", "").lstrip("0") or "0") if long else repr(n)


def norm_key(v) -> str:
    """A key as text: 101 and 101.0 are one key, but 007 is not 7 and 1E5 is not 100000, as they are for norm."""
    s = "" if v is None else str(v).strip()
    return m[1] if (m := re.fullmatch(r"(-?(?:0|[1-9]\d*))\.0+", s)) else s


def key_of(row: dict, key: list[str]) -> tuple:
    """The key of a row as text, part by part; "" for an empty part."""
    return tuple("" if is_null(row.get(c)) else norm_key(row[c]) for c in key)


def key_label(row: dict, key: list[str]) -> str:
    return "|".join(key_of(row, key))


def one_number(a, b) -> list:
    """Pairs of keys, one from A and one from B, that differ as text and are the same plain numbers: 007 and 7, 1.50 and 1.5, 1,234 and 1234."""
    flat = lambda k: tuple(norm(x) if re.fullmatch(r"[-+]?[\d,]*\.?\d*", x) else x for x in k)
    other = {flat(k): k for k in b}
    return [(k, other[f]) for k in a if (f := flat(k)) in other]


def one_number_says(pairs: list) -> str:
    return (f"{len(pairs):,} of them have a partner that is the same number in another spelling, such as {'|'.join(pairs[0][0])} and {'|'.join(pairs[0][1])}. "
            "Keys are compared as text: bring both files to one spelling (a zero lost in front?) if they mean the same")


def fingerprint(row: dict, fields: list[str]) -> str:
    h = hashlib.sha1()
    for f in fields:
        h.update(f.encode())
        h.update(b"\x1f")
        h.update(norm(row.get(f)).encode())
        h.update(b"\x1e")
    return h.hexdigest()


def field_changed(a, b, move: float | None) -> bool:
    if norm(a) == norm(b):
        return False
    if move is not None:
        x, y = num(a), num(b)
        if x is not None and y is not None:
            base = max(abs(x), abs(y))
            return base > 0 and abs(x - y) / base > move
    return True


def index(rows: list[dict], key: list[str], label: str) -> dict:
    out, dup = {}, 0
    for r in rows:
        k = key_of(r, key)
        if k in out:
            dup += 1
        out[k] = r
    if dup:
        print(f"warning: {label} has {dup} duplicate key(s); last row kept", file=sys.stderr)
    return out


# harvestwright: book data-engineering-design-patterns-recipes-for (Data Engineering Design Patterns, Konieczny, ch. 10; where the missing rows sit is our own test) - 2026-12-30
def _order(rows: list[dict], col: str):
    """A sort key for COL under which ROWS stand in order already, but for one neighbour in 50; None when they do not."""
    vals = [r.get(col) for r in rows]
    if any(is_null(v) for v in vals) or len(set(map(str, vals))) < 2:
        return None
    for how in (num, str, lambda v: str(v).casefold()):
        before, up, down = how(vals[0]), 0, 0
        for v in vals:
            now = how(v)
            if now is None or min(up, down) > 0.02 * (len(vals) - 1):
                break
            up, down, before = up + (now > before), down + (now < before), now
        else:
            if min(up, down) <= 0.02 * (len(vals) - 1):
                return how
    return None


def _missing_end(gone: list[bool]) -> tuple[int, int]:
    """(missing, length) of the stretch at the start of GONE where at least 19 of 20 rows are missing and the rest does not look so; (0, 0) without one."""
    total, best, n = sum(gone), (6.9, 0, 0), 0                                 # e**6.9: a thousand times likelier than chance
    for i, g in enumerate(gone, 1):
        n += g
        if not g or n < 5 or n < 0.95 * i:
            continue
        rest = min(max(total - n, 0.5) / max(len(gone) - i, 1), 0.95)          # the share gone elsewhere: what chance would take here too
        score = n * math.log(0.95 / rest) + (i - n) * math.log(0.05 / (1 - rest))
        best = max(best, (score, n, i))
    return best[1:]


def _missing_block(gone: list[bool]) -> int:
    """Missing rows in the longest stretch anywhere in GONE of which at least 19 of 20 are missing."""
    best = most = run = n = 0
    for g in gone:
        run, n = run + (1 if g else -19), n + g
        if run <= 0:
            run = n = 0
        elif run > best:
            best, most = run, n
    return most


def cut_short(old: dict, new: dict, limit: float = 0.2) -> str:
    """Why the rows of OLD that NEW lacks were probably never deleted, or "". Both are {key: row}, in the order of their files.
    Deleted rows lie scattered; a pull that was cut off, or that shows only the newest rows, lacks a whole stretch at one end,
    and a lost page is a block of neighbours. Looked for in the order of OLD and in that of every column by which NEW is sorted."""
    gone = {k for k in old if k not in new}
    if not gone:
        return ""
    if not new:
        return f"it holds no rows, there were {len(old):,}"
    says = f"it lacks {len(gone):,} of {len(old):,} keys"
    some, orders, tried = list(new.values()), [("", list(old))], dict.fromkeys(c for r in itertools.islice(new.values(), 1) for c in r if c is not None)
    for c in tried:
        how = _order(some, c)
        if how and not any(is_null(r.get(c)) or how(r[c]) is None for r in old.values()):
            orders.append((f" by {c}", sorted(old, key=lambda k: how(old[k][c]))))
    for by, keys in orders:
        for end, line in (("last", reversed(keys)), ("first", keys)):
            n, i = _missing_end([k in gone for k in line])
            if n and n >= 0.05 * len(gone):                                    # 38 codes renamed at the end of the alphabet, with 6,300 gone elsewhere: no cut
                return f"{says}, among them {f'{n:,} of ' if n < i else ''}the {end} {i:,}{by}"
    for by, keys in orders:
        n = _missing_block([k in gone for k in keys])
        if n >= max(10, len(gone) / 2):
            return f"{says}, {f'{n:,} of them' if n < len(gone) else 'all of them'} side by side{by}"
    return says if len(gone) > max(5, limit * len(old)) else ""


def cut_line(rows: list[dict]) -> str:
    """The last line of a CSV file that stops before its last field, while no other line does; else ""."""
    if len(rows) < 2 or any(v is None for r in rows[:-1] for v in r.values()):
        return ""
    last = [v for c, v in rows[-1].items() if c is not None]
    have = sum(v is not None for v in last)
    return f"its last line stops after {have} of {len(last)} fields" if have < len(last) and all(isinstance(v, str) for v in last[:have]) and not any(last[have:]) else ""


def diff(old: list[dict], new: list[dict], key: list[str], fields: list[str] | None,
         move: float | None = None) -> dict:
    if fields is None:
        cols = []
        for r in old[:1] + new[:1]:
            cols += [c for c in r if c not in cols]
        fields = [c for c in cols if c not in key]
    o, n = index(old, key, "OLD"), index(new, key, "NEW")
    res = {"key": key, "fields": fields, "old_rows": len(o), "new_rows": len(n),
           "new": [], "dropped": [], "changed": [], "unchanged": 0,
           "appeared": {f: 0 for f in fields}, "gone": {f: 0 for f in fields},
           "moved": {f: 0 for f in fields}}
    for k, row in n.items():
        if k not in o:
            res["new"].append(list(k))
            continue
        prev = o[k]
        if fingerprint(prev, fields) == fingerprint(row, fields):
            res["unchanged"] += 1
            continue
        deltas = {}
        for f in fields:
            a, b = prev.get(f), row.get(f)
            if is_null(a) and not is_null(b):
                res["appeared"][f] += 1
                deltas[f] = [a, b]
            elif not is_null(a) and is_null(b):
                res["gone"][f] += 1
                deltas[f] = [a, b]
            elif field_changed(a, b, move):
                res["moved"][f] += 1
                deltas[f] = [a, b]
        if deltas:
            res["changed"].append({"key": list(k), "fields": deltas})
        else:
            res["unchanged"] += 1
    res["dropped"] = [list(k) for k in o if k not in n]
    res["one_number"] = [[list(x), list(y)] for x, y in one_number([k for k in o if k not in n], [k for k in n if k not in o])]
    res["short"] = "; ".join(filter(None, (cut_line(new), cut_short(o, n))))
    return res


STAMP = re.compile(r"(\d{4}-\d\d-\d\d)[T ](\d\d:\d\d)(?::(\d\d)(?:\.(\d+))?)?(?:Z|\+00(?::?00)?|([-+]\d\d)(?::?(\d\d))?)?")


def one_spelling(v):
    """A value as every tool would write it: True and true, a day and its midnight, T and a blank before the hour."""
    s = str(v).strip()
    if s.lower() in ("true", "false"):
        return s.lower()
    if s.lower() in ("infinity", "+infinity", "+inf", "-infinity"):
        return "-inf" if s[0] == "-" else "inf"
    m = STAMP.fullmatch(s)
    if not m:
        return v
    rest = (m[4] or "").rstrip("0")
    clock = m[2] + (f":{m[3] or '00'}" + (f".{rest}" if rest else "") if (m[3] or "00") != "00" or rest else "")
    zone = m[5] + (m[6] if m[6] not in (None, "00") else "") if m[5] else ""
    return m[1] if clock == "00:00" and not zone else f"{m[1]} {clock}{zone}"


FIGURE = re.compile(r"-?(?:(?:0|[1-9]\d*)(?:\.\d*)?|\.\d+)(?:[eE][-+]?\d+)?")


def exact(v) -> str:
    """The text two results must share: 7 and 7.0 are one number, 007, "7 " and "$7" are other texts (a ZIP code that lost its zero)."""
    if isinstance(v, (dict, list)):
        return json.dumps(v, sort_keys=True, default=str)
    v = one_spelling(v)
    return "" if is_null(v) else norm(v) if FIGURE.fullmatch(s := str(v)) else s


def e_code(v) -> bool:
    """3E1 is a code, not 30: programs write an exponent with a sign or after a point (1e-05, 3.0E1)."""
    return re.fullmatch(r"\s*-?\d+[eE]\d+\s*", str(v)) is not None


# harvestwright: books python-polars-the-definitive-guide-transforming (Janssens and Nieuwdorp, ch. 1) and polars-cookbook-yuki-kakegawa (Kakegawa, ch. 12): two rewritten queries that gave other rows, unnoticed - 2026-12-31
def same_result(old: list[dict], new: list[dict], key: list[str], fields: list[str] | None = None, tol: float = 1e-9) -> dict:
    """Two results of one query, held against each other row by row. A number may differ by TOL of its size (the last digits
    depend on the order of adding up); whole numbers may not, since they are counts and ids."""
    cols = {side: list(dict.fromkeys(c for r in rows for c in r)) for side, rows in (("OLD", old), ("NEW", new))}
    for side, rows in (("OLD", old), ("NEW", new)):
        if rows and (lost := [k for k in key + (fields or []) if k not in cols[side]]):
            raise ValueError(f"{', '.join(lost)} not in the columns of {side}: {', '.join(map(str, cols[side]))}")
    tables, repeated = {}, {}
    for side, rows in (("OLD", old), ("NEW", new)):
        seen, again = {}, {}
        for r in rows:
            k = tuple(str(v).strip() if e_code(v := r.get(c)) else exact(v) for c in key)
            if k in seen:
                again[k] = again.get(k, 1) + 1
            else:
                seen[k] = r
        tables[side], repeated[side] = seen, again
    if repeated["OLD"]:
        k = next(iter(repeated["OLD"]))
        raise ValueError(f"--key {','.join(key)} does not name one row in OLD: {len(repeated['OLD']):,} of {len(tables['OLD']):,} keys repeat, such as {list(k)}. Add a column to --key")
    o, n = tables["OLD"], tables["NEW"]
    both = fields or [c for c in cols["OLD"] if c not in key and (c in cols["NEW"] or not new)]
    res = {"key": key, "old_rows": len(old), "new_rows": len(new), "missing": [list(k) for k in o if k not in n], "extra": [list(k) for k in n if k not in o],
           "repeated": [[list(k), c] for k, c in repeated["NEW"].items()], "columns": {}, "examples": [], "rounding": 0.0, "near_zero": {},
           "only_old": [c for c in cols["OLD"] if new and not fields and c not in cols["NEW"]], "only_new": [c for c in cols["NEW"] if old and not fields and c not in cols["OLD"]]}
    wrong = {}
    for c in both:
        size, d = max((abs(x) for r in o.values() if (x := num(r.get(c))) is not None and math.isfinite(x)), default=0), Counter()
        far = 0.0
        for k, r in o.items():
            if k not in n:
                continue
            a, b = r.get(c), n[k].get(c)
            s, t = exact(a), exact(b)
            if s == t:
                continue
            if not s or not t:
                d["blank_in_new" if s else "blank_in_old"] += 1
            else:
                x, y = (num(u) if FIGURE.fullmatch(u) else None for u in (s, t))
                if x is None or y is None:
                    d["differ"] += 1
                else:
                    gap = abs(x - y) / max(abs(x), abs(y)) if x != y else 0.0  # x == y: two ids too long for a float
                    whole = s.lstrip("-").isdigit() and t.lstrip("-").isdigit()
                    if not whole and gap <= tol:
                        res["rounding"] = max(res["rounding"], gap)
                        continue
                    if not whole and abs(x - y) <= tol / 1000 * size:          # a sum that cancels out: on 739 columns the leftovers reached 1.5e-12 of the largest value
                        z = res["near_zero"].setdefault(c, {"values": 0, "largest_step": 0.0, "of": size, "example": [a, b]})
                        z["values"] += 1
                        z["largest_step"] = max(z["largest_step"], abs(x - y))
                        continue
                    d["differ"] += 1
                    far = max(far, gap)
            wrong.setdefault(k, {})[c] = [a, b]
        if d:
            res["columns"][c] = {**{x: d[x] for x in ("differ", "blank_in_new", "blank_in_old")}, "largest_gap": far}
    res["compared"], res["rows_that_differ"] = len(both), len(wrong)
    res["examples"] = [{"key": list(k), "fields": v} for k, v in wrong.items()]
    res["same"] = bool(o) and not (res["missing"] or res["extra"] or res["repeated"] or wrong or res["only_old"] or res["only_new"])
    return res


PLACEHOLDERS = {"-", "--", "..", "...", "?", "unknown", "missing", "not available", "tbd", "-99", "-999", "-9999"}


def quartiles(xs: list[float]) -> tuple[float, float]:
    q = statistics.quantiles(xs, n=4, method="inclusive")
    return q[0], q[2]


def skewness(xs: list[float]) -> float:
    m, sd = statistics.fmean(xs), statistics.pstdev(xs)
    return 0.0 if sd == 0 else sum((x - m) ** 3 for x in xs) / (len(xs) * sd ** 3)


DAY = re.compile(r"(?:(\d{4})-(\d\d)-(\d\d)|(1[7-9]\d\d|2[01]\d\d)(\d\d)(\d\d))(?!\d)|(\d\d?)/(\d\d?)/(\d{4})(?!\d)")
STAND_INS = {date(1, 1, 1), date(1601, 1, 1), date(1753, 1, 1), date(1899, 12, 30), date(1899, 12, 31),
             date(1900, 1, 1), date(9999, 12, 31)}


def day_of(m: re.Match, day_first: bool) -> date | None:
    """The calendar day a DAY match names, None when there is no such day."""
    if m[7]:
        y, mo, d = (m[9], m[8], m[7]) if day_first else (m[9], m[7], m[8])
    else:
        y, mo, d = m.group(1, 2, 3) if m[1] else m.group(4, 5, 6)
    try:
        return date(int(y), int(mo), int(d))
    except ValueError:
        return None


def day_counts(texts: list[str]) -> Counter:
    """Rows per calendar day, empty when under 90% of the values are dates. Reads ISO, YYYYMMDD and slashes
    (month first, unless some first part is over 12)."""
    out: Counter = Counter()
    if not any(map(DAY.match, texts[:50])):
        return out
    found = [m for m in map(DAY.match, texts) if m]
    day_first = any(m[7] and int(m[7]) > 12 for m in found)
    out.update(d for m in found if (d := day_of(m, day_first)))
    return out if sum(out.values()) >= 0.9 * len(texts) else Counter()


def date_warnings(texts: list[str], min_rows: int) -> list[str]:
    return day_warnings(day_counts(texts), min_rows)


def day_warnings(days: Counter, min_rows: int) -> list[str]:
    """Stand-ins for "no date", and the 1st of a month or 1 January holding three times its share of the calendar or
    more: a date known only to the month or year is often stored that way. Quiet when every date is a first (periods),
    and when it does not stand out from the busiest other days: then the dates come in clumps. One such day is let
    pass, since a bulk load often leaves one."""
    w = []
    for d in sorted(set(days) & STAND_INS):  # among dates of its own time it is history, unless it dwarfs them
        near = {e: c for e, c in days.items() if e != d and abs(e.year - d.year) <= 10}
        alike = sum(c for e, c in near.items() if (e.month, e.day) == (d.month, d.day)) / 20
        if not near or days[d] >= 10 * max(1, alike):
            w.append(f"placeholder-date:{days.pop(d)} values are {d.isoformat()}, a usual stand-in for no date")
    n = sum(days.values())
    if n < min_rows:
        return w
    lo, hi = min(days), max(days)
    firsts = [d for y in range(lo.year, hi.year + 1) for m in range(1, 13) if lo <= (d := date(y, m, 1)) <= hi]
    january, other = [d for d in firsts if d.month == 1], [d for d in firsts if d.month > 1]
    each = [sum(days[d] for d in ds) / max(1, len(ds)) for ds in (january, other)]
    if sum(days[d] for d in firsts) == n:
        return w
    for name, known, ds in ((("1 January", "year", january), ("the 1st of another month", "month", other))
                            if each[0] >= 3 * each[1] else (("the 1st of a month", "month", firsts),)):
        k, fair = sum(days[d] for d in ds), len(ds) / ((hi - lo).days + 1)
        rivals: Counter = Counter()
        for d, c in days.items():
            if d.day > 1:
                rivals[(d.month, d.day) if known == "year" else d.day] += c
        busy = sorted(rivals.values())[-2:-1]
        if k >= 10 and k / n >= 3 * fair and k >= 1.5 * sum(busy):
            w.append(f"default-date:{k} of {n} dates ({k / n:.0%}) are {name}, {k / n / fair:.1f}x their share; "
                     f"known only to the {known}, or a real start-of-{known} effect?")
    return w


def warnings_for(present: list, nums: list[float], min_rows: int) -> list[str]:
    """Prompts to look, never failures: each names what a person should check."""
    w = []
    n = len(present)
    if n == 0:
        return w
    texts = [str(v).strip() for v in present]
    ph = sum(t.lower() in PLACEHOLDERS for t in texts)
    if ph and ph < n:
        w.append(f"placeholder:{ph} values like '-', '..', 'unknown' or -99 may mean missing")
    if len(nums) != n and len(nums) >= 0.9 * n:
        w.append(f"numeric-as-text:{n - len(nums)} of {n} values do not parse as numbers")
    if len(nums) != n:
        spell: dict[str, set] = {}
        for t in texts:
            spell.setdefault(" ".join(t.lower().split()), set()).add(t)
        variants = sorted(k for k, v in spell.items() if len(v) > 1)
        if variants:
            w.append(f"spelling:{len(variants)} values differ only by case or spaces, e.g. {variants[0]!r}")
    w += date_warnings(texts, min_rows)
    counts = sorted(Counter(texts).values(), reverse=True)
    if n >= min_rows and len(counts) >= 2 and counts[0] / counts[1] > 19 and len(counts) / n < 0.1:
        w.append(f"near-zero-variance:top value {counts[0] / counts[1]:.0f}x the next; little signal")
    if len(nums) == n and n >= min_rows and len(set(nums)) > 2:
        q1, q3 = quartiles(nums)
        iqr = q3 - q1
        out = sum(x < q1 - 1.5 * iqr or x > q3 + 1.5 * iqr for x in nums) if iqr else 0
        sk = skewness(nums)
        if out:
            w.append(f"outliers:{out} beyond 1.5 IQR (skew {sk:.1f}; skewed columns flag real values too)")
        if abs(sk) > 2 * math.sqrt(6 / n) and n < 355 * sk * sk:
            w.append(f"skewed:skew {sk:.1f} needs about {math.ceil(355 * sk * sk)} rows before a mean is near normal")
        vc = Counter(nums)
        mf = statistics.median(vc.values())
        for side, ext in (("max", max(nums)), ("min", min(nums))):
            c = vc[ext]
            if c >= 3 and c >= 0.02 * n and c >= 5 * mf:
                w.append(f"pile-up:{c} rows ({c / n:.0%}) at the exact {side} {ext:g}; capped or clipped?")
    return w


def profile(rows: list[dict], min_rows: int = 30) -> dict:
    cols = []
    for r in rows:
        cols += [c for c in r if c not in cols]
    out = {"rows": len(rows), "min_rows": min_rows, "columns": {}}
    for c in cols:
        vals = [r.get(c) for r in rows]
        present = [v for v in vals if not is_null(v)]
        nums = [x for x in (num(v) for v in present) if x is not None]
        info = {"nulls": len(vals) - len(present), "distinct": len({norm(v) for v in present}),
                "non_null": len(present)}
        if present and len(nums) == len(present):
            info.update(type="number", min=min(nums), max=max(nums), median=statistics.median(nums))
            if len(nums) >= 4:
                q1, q3 = quartiles(nums)
                info["iqr"] = q3 - q1
        elif present:
            s = sorted(str(v) for v in present)
            info.update(type="text", min=s[0], max=s[-1])
        else:
            info.update(type="empty")
        info["status"] = "thin" if len(present) < min_rows else "ok"
        info["warnings"] = warnings_for(present, nums, min_rows)
        out["columns"][c] = info
    wide = wide_columns(cols)
    if wide:
        out["wide"] = wide
    return out


def wide_columns(cols: list[str]) -> list[str]:
    """Tidy Data (Wickham 2014): values stored in column names (2019, 2020, ... or 2024-01, Q1_2024).
    Three or more such names mean the table is wide; melt them to rows (one column for the name, one for the value)."""
    pat = re.compile(r"^\D{0,12}?((19|20)\d\d([-_ ]?(0[1-9]|1[0-2]|q[1-4]))?|(q[1-4]|m(0[1-9]|1[0-2]))[-_ ]?(19|20)\d\d)\D{0,12}$", re.I)
    hits = [c for c in cols if pat.match(str(c).strip())]
    return hits if len(hits) >= 3 else []


def draft_schema(p: dict, max_allowed: int = 20) -> dict:
    cols = {}
    for c, i in p["columns"].items():
        rule = {"type": i["type"], "nullable": i["nulls"] > 0}
        if i["non_null"] and i["distinct"] == p["rows"]:
            rule["unique"] = True
        if i["type"] == "number":
            rule["min"], rule["max"] = i["min"], i["max"]
        if 0 < i["distinct"] <= max_allowed and not rule.get("unique"):
            rule["allowed"] = None  # filled by caller from the rows
        cols[c] = rule
    return {"columns": cols}


def make_schema(rows: list[dict], min_rows: int = 30) -> dict:
    sch = draft_schema(profile(rows, min_rows))
    for c, rule in sch["columns"].items():
        if "allowed" in rule:
            rule["allowed"] = sorted({norm(r.get(c)) for r in rows if not is_null(r.get(c))})
    return sch


HEADER = ("id", "version", "status", "owner", "description")


def share_of(rule: dict, k: str, where: str) -> float | None:
    v = rule.get(k)
    if v is None:
        return None
    if isinstance(v, bool) or not isinstance(v, (int, float)) or not 0 <= v <= 1:
        raise ValueError(f"{where}: {k} must be a number from 0 to 1, got {v!r}")
    return float(v)


def compile_patterns(schema: dict) -> dict:
    out = {}
    for c, rule in schema.get("columns", {}).items():
        if rule.get("pattern") is not None:
            try:
                out[c] = re.compile(str(rule["pattern"]))
            except re.error as e:
                raise ValueError(f"column {c}: bad pattern {rule['pattern']!r}: {e}") from None
    return out


def check(rows: list[dict], schema: dict, min_rows: int = 30, key: list[str] | None = None,
          show: int = 5, now: float | None = None) -> dict:
    def label(n, r):
        return key_label(r, key) if key else str(n + 1)
    out = {"rows": len(rows), "failed": [], "thin": [], "passed": 0, "warnings": []}
    pats = compile_patterns(schema)
    if any(h in schema for h in HEADER):
        out["header"] = {h: schema[h] for h in HEADER if h in schema}
        undescribed = [c for c, rule in schema.get("columns", {}).items()
                       if not str(rule.get("description") or "").strip()]
        if undescribed:
            out["warnings"].append(f"{len(undescribed)} column(s) without a description: {', '.join(undescribed)}")
    ds = schema.get("dataset") or {}
    if ds.get("min_rows") is not None:
        need = ds["min_rows"]
        if isinstance(need, bool) or not isinstance(need, int) or need < 0:
            raise ValueError(f"dataset: min_rows must be a whole number >= 0, got {need!r}")
        if len(rows) < need:
            out["failed"].append({"column": "(dataset)", "rule": "min_rows", "count": len(rows),
                                  "sample": [f"{len(rows)} rows < {need}"]})
    if ds.get("fresh"):
        fr = ds["fresh"]
        col, age = fr.get("column"), fr.get("max_age_days")
        if not col or isinstance(age, bool) or not isinstance(age, (int, float)) or not 0 <= age < 1e6:
            raise ValueError(f"dataset: fresh needs a column and max_age_days from 0 to 1e6, got {fr!r}")
        times, skipped = [], 0
        for r in rows:
            v = r.get(col)
            if is_null(v):
                continue
            t = parse_time(v)
            if t is None:
                skipped += 1
            else:
                times.append(t[0])
        if skipped:
            out["warnings"].append(f"fresh: {skipped} value(s) in {col} not readable as a time, skipped")
        ref = time.time() if now is None else now
        if not times:
            out["failed"].append({"column": col, "rule": "fresh", "count": 0, "sample": ["no readable times"]})
        elif (ref - max(times)) / 86400 > age:
            newest = datetime.fromtimestamp(max(times), timezone.utc).strftime("%Y-%m-%d")
            out["failed"].append({"column": col, "rule": "fresh", "count": 1,
                                  "sample": [f"newest {newest}, {(ref - max(times)) / 86400:.1f} days > {age:g}"]})
    for c, rule in schema.get("columns", {}).items():
        if rows and rule.get("required") is False and all(c not in r for r in rows):
            out["passed"] += 1
            continue
        vals = [(n, r, r.get(c)) for n, r in enumerate(rows)]
        present = [(n, r, v) for n, r, v in vals if not is_null(v)]
        bad = {}
        def hit(name, n, r):
            bad.setdefault(name, []).append(label(n, r))
        if rows and all(c not in r for r in rows):
            bad["missing"] = []
        if rule.get("nullable") is False:
            for n, r, v in vals:
                if is_null(v):
                    hit("not_null", n, r)
        share = share_of(rule, "max_null_share", f"column {c}")
        if share is not None and vals and (len(vals) - len(present)) / len(vals) > share:
            for n, r, v in vals:
                if is_null(v):
                    hit("max_null_share", n, r)
        if rule.get("type") == "number":
            for n, r, v in present:
                x = num(v)
                if x is None:
                    hit("type", n, r)
                    continue
                if rule.get("min") is not None and x < rule["min"]:
                    hit("min", n, r)
                if rule.get("max") is not None and x > rule["max"]:
                    hit("max", n, r)
        if rule.get("allowed") is not None:
            ok = {norm(a) for a in rule["allowed"]}
            for n, r, v in present:
                if norm(v) not in ok:
                    hit("allowed", n, r)
        if c in pats:
            inv = [(n, r) for n, r, v in present if not pats[c].fullmatch(str(v).strip())]
            limit = share_of(rule, "max_invalid_share", f"column {c}") or 0.0
            if present and len(inv) / len(present) > limit:
                for n, r in inv:
                    hit("pattern", n, r)
        if rule.get("unique"):
            seen = {}
            for n, r, v in present:
                seen.setdefault(norm_key(v), []).append((n, r))
            for grp in seen.values():
                for n, r in grp[1:]:
                    hit("unique", n, r)
        if not bad and len(present) < min_rows:
            out["thin"].append(c)
            continue
        for name, keys in bad.items():
            out["failed"].append({"column": c, "rule": name, "count": len(keys), "sample": keys[:show]})
        if not bad:
            out["passed"] += 1
    for r in run_rules(rows, schema.get("rows") or []):
        if r["missing"]:
            out["failed"].append({"column": "(rows)", "rule": r["rule"], "count": len(rows), "sample": [f"no column {c}" for c in r["missing"]]})
        elif r["broken"]:
            out["failed"].append({"column": "(rows)", "rule": r["rule"], "count": len(r["broken"]), "sample": [label(n, rows[n]) for n in r["broken"][:show]]})
        else:
            out["rules_passed"] = out.get("rules_passed", 0) + 1
        if rows and not r["missing"] and not r["tested"]:
            out["warnings"].append(f"rule {r['rule']}: says nothing about any row (blank cells, zero divisors, or a condition that is never met)")
        if r["odd"]:
            out["warnings"].append(f"rule {r['rule']}: {r['odd']} rows with a value that does not fit its column were left out")
    return out


RULE_TOKEN = re.compile(r"""\s*(?:`([^`]+)`|'([^']*)'|"([^"]*)"|(\d+(?:\.\d+)?(?:[eE][+-]?\d+)?)(?![\w.])|([^\W\d][\w.]*)|(<=|>=|!=|==|[-+*/()<>=,%]))""")
RULE_WORDS = {"blank", "when", "and", "within", "sum"}
CLOCK = re.compile(r"[T ](\d\d?):(\d\d)(?::(\d\d(?:\.\d+)?))?\s*([ap]m)?", re.I)


def day_and_clock(v, day_first: bool = False) -> float | None:
    s = str(v).strip()
    d, m = to_day(s, day_first), CLOCK.search(s)
    if d is None or not m:
        return float(d.toordinal()) if d else None
    h = int(m[1]) % 12 + 12 * (m[4].lower() == "pm") if m[4] else int(m[1])
    return d.toordinal() + (h * 3600 + int(m[2]) * 60 + float(m[3] or 0)) / 86400


def whole_num(v) -> int | float | None:
    """As num, but a whole number of 16 digits or more stays exact: as floats two such ids that differ in the last digit are one."""
    x = num(v)
    return int(s) if x is not None and 1e15 <= abs(x) < 1e300 and (s := norm(v)).lstrip("-").isdigit() else x


def rule_column(rows: list[dict], c: str) -> dict:
    """A column as rules read it: numbers, days (as numbers) or text, with None for a blank cell and `odd` for one that does not fit the kind."""
    raw = [r.get(c) for r in rows]
    full = [v for v in raw if not is_null(v)]
    first = day_first_in(full)
    for kind, read in (("number", whole_num), ("date", lambda v: day_and_clock(v, first))):
        vals = [None if is_null(v) else read(v) for v in raw]
        vals = [v if v is None or math.isfinite(v) else None for v in vals]
        if full and sum(v is not None for v in vals) >= 0.98 * len(full):
            return {"kind": kind, "v": vals, "odd": {i for i, v in enumerate(vals) if v is None and not is_null(raw[i])}, "raw": raw}
    return {"kind": "text", "v": [None if is_null(v) else one_spelling(norm(v)) for v in raw], "odd": set(), "raw": raw}


# harvestwright: books data-quality-management-with-ai-a (Ivanov, ch. 3 and 5) and predictive-analytics-with-python (Thatikonda, ch. 4): a rule between columns sees what no rule on one column can - 2026-12-31
def row_rule(text: str, column, value: bool = False):
    """Compile `LEFT op RIGHT [within T] [when LEFT op RIGHT [and ...]]` to a function of the row number: True, False, or None where it says
    nothing (a blank cell, a zero divisor, a `when` that is not met). COLUMN(name) gives a rule_column. With VALUE the text is one side alone."""
    toks, i = [], 0
    while text[i:].strip():
        m = RULE_TOKEN.match(text, i)
        if not m:
            raise ValueError(f"rule {text!r}: cannot read {text[i:].strip()[:20]!r}; put a column name with blanks or signs in backticks")
        kind = m.lastindex
        toks.append(("name" if kind == 1 else "text" if kind in (2, 3) else "number" if kind == 4 else "word" if kind == 5 and m[5].lower() in RULE_WORDS else "name" if kind == 5 else "op",
                     m[kind].lower() if kind == 5 and m[5].lower() in RULE_WORDS else m[kind]))
        i = m.end()
    pos = 0

    def take(*want):
        nonlocal pos
        if pos < len(toks) and (toks[pos][1] in want and toks[pos][0] in ("op", "word")):
            pos += 1
            return toks[pos - 1][1]
        return None

    def need(what):
        if not take(what):
            raise ValueError(f"rule {text!r}: {what!r} expected" + (f" before {toks[pos][1]!r}" if pos < len(toks) else " at the end"))

    def cell(name):
        col = column(name)
        return lambda n, seen: seen.append(abs(x)) or x if isinstance(x := col["v"][n], (int, float)) else x

    def atom():
        nonlocal pos
        if take("-"):
            f = atom()
            return lambda n, seen: None if (x := f(n, seen)) is None else -x
        if take("("):
            f = side()
            need(")")
            return f
        if take("sum"):                                                       # a blank part counts as 0, unless all are blank
            need("(")
            parts = [side()]
            while take(","):
                parts.append(side())
            need(")")
            def total(n, seen):
                xs = [x for f in parts if (x := f(n, seen)) is not None]
                return math.fsum(xs) if xs else None
            return total
        if pos >= len(toks) or toks[pos][0] not in ("name", "number", "text"):
            raise ValueError(f"rule {text!r}: a column, a number or 'text' expected" + (f" before {toks[pos][1]!r}" if pos < len(toks) else " at the end"))
        kind, t = toks[pos]
        pos += 1
        return cell(t) if kind == "name" else (lambda n, seen, x=float(t) if kind == "number" else t: x)

    def chain(ops, inner):
        def level():
            f = inner()
            while op := take(*ops):
                f = join(op, f, inner())
            return f
        return level

    def join(op, f, g):
        def run(n, seen):
            x, y = f(n, seen), g(n, seen)
            if x is None or y is None or op == "/" and y == 0:
                return None
            if isinstance(x, str) or isinstance(y, str):
                raise ValueError(f"rule {text!r}: {op} needs numbers, and a column here holds text")
            return x + y if op == "+" else x - y if op == "-" else x * y if op == "*" else x / y
        return run

    side = chain("+-", chain("*/", atom))

    def test(allow_within):
        nonlocal pos
        if toks[pos + 2:pos + 3] == [("word", "blank")]:
            if toks[pos][0] != "name" or toks[pos + 1][1] not in ("=", "==", "!="):
                raise ValueError(f"rule {text!r}: write COLUMN = blank or COLUMN != blank")
            col, empty = column(toks[pos][1]), toks[pos + 1][1] != "!="
            pos += 3
            return lambda n: (col["v"][n] is None and n not in col["odd"]) == empty
        f = side()
        op = take("<=", ">=", "!=", "==", "<", ">", "=")
        if not op:
            raise ValueError(f"rule {text!r}: a comparison (<= < >= > = !=) expected")
        g, by, share = side(), 0.0, False
        if allow_within and take("within"):
            if pos >= len(toks) or toks[pos][0] != "number":
                raise ValueError(f"rule {text!r}: within needs a number, such as 0.01 or 1%")
            by = float(toks[pos][1])
            pos += 1
            share = bool(take("%"))

        def run(n):
            seen = []
            x, y = f(n, seen), g(n, seen)
            if x is None or y is None:
                return None
            if isinstance(x, str) != isinstance(y, str):                      # a literal beside a column of days: '2026-01-31'
                x, y = (day_and_clock(v) if isinstance(v, str) else v for v in (x, y))
                if x is None or y is None:
                    raise ValueError(f"rule {text!r} compares a number or a day with text")
            if isinstance(x, str):
                if op not in ("=", "==", "!="):
                    raise ValueError(f"rule {text!r}: text can only be = or !=")
                return (one_spelling(norm(x)) == one_spelling(norm(y))) == (op != "!=")
            exact = all(isinstance(v, int) or v.is_integer() and abs(v) < 1e15 for v in (x, y))   # two whole numbers: an id one off is another id
            slack = (by / 100 * abs(y) if share else by) + (0 if exact else 1e-12 * max([abs(x), abs(y), *seen]))
            return (abs(x - y) <= slack if op in ("=", "==") else abs(x - y) > slack if op == "!=" else x - y <= slack if op == "<=" else y - x <= slack if op == ">=" else x < y if op == "<" else x > y)
        return run

    if value:
        f = side()
        return lambda n: f(n, [])
    main, conds = test(True), []
    if take("when"):
        conds.append(test(True))
        while take("and"):
            conds.append(test(True))
    if pos < len(toks):
        raise ValueError(f"rule {text!r}: {toks[pos][1]!r} not understood here")
    return lambda n: main(n) if all(c(n) for c in conds) else None


def run_rules(rows: list[dict], rules: list) -> list[dict]:
    """Each rule with the rows that break it and the number of rows it says something about."""
    if not isinstance(rules, list) or not all(isinstance(r, str) and r.strip() for r in rules):
        raise ValueError('schema: "rows" is a list of rules such as "start <= end"')
    names, cols, out = dict.fromkeys(c for r in rows for c in r), {}, []

    def column(c, gone=None):
        if c not in names:
            gone.append(c)
            return {"kind": "text", "v": [None] * len(rows), "odd": set(), "raw": []}
        if c not in cols:
            cols[c] = rule_column(rows, c)
        used.append(c)
        return cols[c]
    for text in rules:
        gone, used = [], []
        f = row_rule(text, lambda c: column(c, gone))
        res = [] if gone else [f(n) for n in range(len(rows))]
        out.append({"rule": text, "broken": [n for n, ok in enumerate(res) if ok is False], "tested": sum(ok is not None for ok in res),
                    "odd": len(set().union(*(cols[c]["odd"] for c in used))) if used and not gone else 0, "missing": gone if rows else [], "columns": list(dict.fromkeys(used))})
    return out


OPPOSITES = [("start", "end"), ("begin", "end"), ("from", "to"), ("min", "max"), ("minimum", "maximum"), ("low", "high"), ("lower", "upper"), ("first", "last"), ("net", "gross"), ("opened", "closed"), ("used", "total")]
SHARE_NAME = re.compile(r"%|percent|pct|(?:^|[^a-z])(?:rate|ratio|share)(?:[^a-z]|$)", re.I)
PLAIN_WORDS = {"the", "of", "and", "in", "to", "by", "num", "number", "count", "code", "id", "class", "type", "name", "no", "value", "data"}


def quoted(c: str) -> str:
    m = RULE_TOKEN.fullmatch(c)
    return c if m and m[5] and c.lower() not in RULE_WORDS else f"`{c}`"


def name_words(c: str) -> set:
    return {t for t in re.split(r"[^a-z0-9]+", re.sub(r"([a-z])([A-Z])", r"\1 \2", str(c)).lower()) if len(t) > 1}


def related(x: set, y: set, common: set) -> int:
    """2 when two names are opposites (start and end), 1 when they share a word that few others have: two columns on one scale."""
    return 2 if any(p in x and q in y for p, q in OPPOSITES) else 1 if (x & y) - PLAIN_WORDS - common else 0


def find_order(x: list, y: list, close: int, most: float) -> list[int] | None:
    """The rows that break x <= y, or None when that is no rule: too many break it, chance alone would give few breaks,
    or the breaks are the thin end of a spread that runs on across zero (last year's price above this year's)."""
    p = [(a, b, i) for i, (a, b) in enumerate(zip(x, y)) if a is not None and b is not None]
    n = len(p)
    if n < 30 or sum(a > b for a, b, _ in p[::n // 100 or 1]) > 8 + 2 * most * 100:
        return None
    bad = [i for a, b, i in p if a > b]
    level = sum(a == b for a, b, _ in p)
    if len(bad) > most * n or level == n or close < 2 and level < 0.01 * n:
        return None
    ys = sorted(b for _, b, _ in p)
    chance = sum(bisect.bisect_left(ys, a) for a, _, _ in p) / n
    if chance < 20 or len(bad) > 0.1 * chance:
        return None
    if bad:
        gaps = sorted(x[i] - y[i] for i in bad)
        mid = gaps[(len(gaps) - 1) // 2]
        if sum(0 <= b - a <= mid for a, b, _ in p) < 20 * sum(g <= mid for g in gaps):
            return None
    return bad


def find_rules(rows: list[dict], most: float = 0.02) -> list[dict]:
    """Rules between columns that hold in all but a few rows, found without being asked for: one column never above another,
    one the sum, difference, product or quotient of others, and columns that are blank or zero together."""
    names = [c for c in dict.fromkeys(c for r in rows for c in r) if isinstance(c, str) and c.strip() and "`" not in c]
    cols = {c: k for c, k in ((c, rule_column(rows, c)) for c in names) if any(v is not None for v in k["v"])}
    n, out = len(rows), []
    pick = random.Random(1).sample(range(n), min(n, 60))
    nums = [c for c in cols if cols[c]["kind"] == "number"]
    places = {}
    for c in nums:                                                             # as nearly every value has them: one cell with a long tail must not undo the rounding of the rest
        long = sorted(len(str(v).strip().partition(".")[2].rstrip("0")) for v in cols[c]["raw"] if not is_null(v) and "e" not in str(v).lower())
        places[c] = min(6, long[int((1 - most) * (len(long) - 1))]) if long else 0
    kinds = {c: len({v for v in cols[c]["v"] if v is not None}) for c in cols}

    def keep(kind, text, broken, tested, used, **more):
        out.append({"rule": text, "kind": kind, "broken": broken, "tested": tested, "columns": used, **more})
    same = set()
    for kind in ("number", "date"):                                            # one fact in two columns
        cs = [c for c in cols if cols[c]["kind"] == kind and kinds[c] > 10]
        for k, a in enumerate(cs):
            for b in cs[k + 1:]:
                x, y = cols[a]["v"], cols[b]["v"]
                if a in same or b in same or sum(x[i] == y[i] and x[i] is not None for i in pick) < 0.8 * sum(x[i] is not None and y[i] is not None for i in pick) or sum(x[i] is not None and y[i] is not None for i in pick) < 10:
                    continue
                res = [x[i] == y[i] for i in range(n) if x[i] is not None and y[i] is not None]
                bad = [i for i in range(n) if x[i] is not None and y[i] is not None and x[i] != y[i]]
                top = Counter(v for v in y if v is not None).most_common(1)[0][1]
                if len(res) >= 30 and len(bad) <= most * 2.5 * len(res) and top < 0.5 * len(res):
                    keep("equal", f"{quoted(b)} = {quoted(a)}", bad, len(res), [b, a])
                    same.add(b)
        cs = [c for c in cs if c not in same]
        words = {c: name_words(c) for c in cs}
        common = {w for w, k in Counter(w for s in words.values() for w in s).items() if k > 6}
        for a in cs:
            for b in cs:
                if a != b and (close := 2 if kind == "date" else 0 if bool(SHARE_NAME.search(a)) != bool(SHARE_NAME.search(b)) else related(words[a], words[b], common)):   # a percentage and its count are on two scales
                    bad = find_order(cols[a]["v"], cols[b]["v"], close, most)
                    if bad is not None:
                        keep("order", f"{quoted(a)} <= {quoted(b)}", bad, sum(p is not None and q is not None for p, q in zip(cols[a]["v"], cols[b]["v"])), [a, b])
    find_formulas(cols, [c for c in nums if kinds[c] > 5 and c not in same][:80], places, pick, n, most, keep)
    find_together(cols, n, most, keep)
    clean = {tuple(r["columns"]) for r in out if r["kind"] == "order" and not r["broken"]}
    mid = {c for p in clean for c in p}
    return [r for r in out if not (tuple(r["columns"]) in clean and any((r["columns"][0], m) in clean and (m, r["columns"][1]) in clean for m in mid))]   # a <= b and b <= c say a <= c


def find_formulas(cols: dict, nums: list[str], places: dict, pick: list[int], n: int, most: float, keep) -> None:
    if len(nums) < 3:
        return
    at = {i: sorted((cols[c]["v"][i], c) for c in nums if cols[c]["v"][i] is not None) for i in pick}
    tol = {c: 0.5 * 10.0 ** -places[c] * 1.0001 for c in nums}
    wide, done = max(tol.values()), set()

    def fits(z, parts):
        hit, tried, got = Counter(), 0, []
        for i in pick:
            v = z(i)
            if v is None:
                continue
            tried += 1
            got.append((i, v))
            k = bisect.bisect_left(at[i], (v - wide - 1e-9 * abs(v),))
            while k < len(at[i]) and at[i][k][0] <= v + wide + 1e-9 * abs(v):
                y, c = at[i][k]
                hit[c] += c not in parts and abs(y - v) <= tol[c] + 1e-9 * abs(v)
                k += 1
            if tried == 6 and max(hit.values(), default=0) < 3:
                return []
        luck = lambda c: sum(abs(v - y) <= tol[c] for (_, v), (i, _) in zip(got, got[1:] + got[:1]) if (y := cols[c]["v"][i]) is not None)   # the next row's value fits too: near zero everything does
        return [c for c, h in hit.items() if tried >= 8 and h >= 0.7 * tried and luck(c) <= 0.4 * tried]

    def settle(c, text, parts, exact):
        if (what := frozenset([c, *parts])) in done:
            return
        rule = f"{quoted(c)} = {text}" + ("" if exact else f" within {tol[c]:.2g}")
        f = row_rule(rule, cols.__getitem__)
        res = [(i, ok) for i in range(n) if (ok := f(i)) is not None]
        bad = [i for i, ok in res if not ok]
        if len(res) < 30 or len(bad) > 2.5 * most * len(res):
            return
        value, mixed = row_rule(text, cols.__getitem__, value=True), [cols[c]["v"][i] for i, _ in res]
        random.Random(2).shuffle(mixed)                                       # would the result fit another row as well? then it says nothing
        if sum(abs(value(i) - y) <= tol[c] for (i, _), y in zip(res, mixed)) > 0.2 * len(res):
            return
        done.add(what)
        keep("formula", rule, bad, len(res), [c, *parts])

    for i0, _ in enumerate(nums):                                              # a total of three or more neighbours
        run = dict.fromkeys(pick, 0.0)
        for j in range(i0, len(nums)):
            for i in pick:
                run[i] += cols[nums[j]]["v"][i] or 0.0
            part = nums[i0:j + 1]
            if len(part) > 2:
                for c in fits(lambda i: run[i] if sum(bool(cols[p]["v"][i]) for p in part) > 1 else None, part):
                    settle(c, f"sum({', '.join(map(quoted, part))})", part, all(places[p] <= places[c] for p in part))
    for ia, a in enumerate(nums):
        for ib, b in enumerate(nums):
            x, y = cols[a]["v"], cols[b]["v"]
            for op in "+-*/%":
                if a == b or op in "+*" and ib < ia:
                    continue

                def z(i):
                    p, q = x[i], y[i]
                    if p is None or q is None or p == 0 or q == 0 or op in "*/%" and q == 1 or op == "*" and p == 1:   # x + 0 and x * 1 fit without being a rule
                        return None
                    return p + q if op == "+" else p - q if op == "-" else p * q if op == "*" else p / q * (100 if op == "%" else 1)
                for c in fits(z, (a, b)):
                    settle(c, f"100 * {quoted(a)} / {quoted(b)}" if op == "%" else f"{quoted(a)} {op} {quoted(b)}", (a, b), op in "+-" and max(places[a], places[b]) <= places[c] or op == "*" and places[a] + places[b] <= places[c])


def find_together(cols: dict, n: int, most: float, keep) -> None:
    for word in ("blank", "0"):
        sets = {}
        for c, k in cols.items():
            if word == "0" and k["kind"] != "number":
                continue
            s = {i for i, v in enumerate(k["v"]) if (v is None and i not in k["odd"] if word == "blank" else v == 0)}
            if 30 <= len(s) <= n - 30:
                sets[c] = s
        left = sorted(sets, key=lambda c: list(cols).index(c))
        while left:
            a, *rest = left
            group = [a]
            for b in rest:
                off = sets[a] ^ sets[b]
                if word == "0":
                    off = {i for i in off if cols[a]["v"][i] is not None and cols[b]["v"][i] is not None}
                if len(off) <= most * min(len(sets[a]), len(sets[b]), n - len(sets[a]), n - len(sets[b])):
                    group.append(b)
            left = [c for c in left if c not in group]
            if len(group) > 1:
                share = lambda i: [i in sets[c] for c in group if word == "blank" or cols[c]["v"][i] is not None]
                bad = [i for i in sorted(set().union(*(sets[c] for c in group))) if len(set(share(i))) > 1]
                keep("together", f"{', '.join(map(quoted, group))} are {word} together", bad, len(set().union(*(sets[c] for c in group))), group,
                     rules=[f"{quoted(p)} = {word} when {quoted(q)} = {word}" for c in group[1:] for p, q in ((c, a), (a, c))])


def cmd_rules(a) -> int:
    rows = load(a.file)
    if not 0 <= a.most < 0.5:
        raise ValueError("--most is a share of the rows, 0 or more and under 0.5")
    found = sorted(find_rules(rows, a.most), key=lambda r: len(r["broken"]) / r["tested"])
    if a.cols:
        want = {c.strip() for c in a.cols.split(",")}
        if lost := want - {c for r in rows for c in r}:
            raise ValueError(f"no column {', '.join(sorted(lost))}")
        found = [r for r in found if want & set(r["columns"])]
    if a.schema:
        p = Path(a.schema)
        sch = json.loads(p.read_text(encoding="utf-8")) if p.exists() else {"columns": {}}
        if not isinstance(sch, dict) or not isinstance(sch.get("rows") or [], list):
            raise ValueError(f"{a.schema} is no schema: an object with columns and a list of rows was expected")
        have = sch.get("rows") or []
        new = [t for r in found for t in r.get("rules", [r["rule"]]) if t not in have]
        p.write_text(json.dumps({**sch, "rows": have + new}, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    if a.json:
        print(json.dumps([{**r, "broken": [n + 1 for n in r["broken"]]} for r in found], indent=2, ensure_ascii=False))
        return 0
    key = [k.strip() for k in a.key.split(",")] if a.key else None
    bad, good = [r for r in found if r["broken"]], [r for r in found if not r["broken"]]
    print(f"{len(rows):,} rows: {len(bad)} rules between columns hold in nearly every row, {len(good)} in every row")
    for r in bad[:a.show]:
        cs = r["columns"] if len(r["columns"]) <= 5 else r["columns"][:4]
        print(f"  {r['rule']}: broken by {len(r['broken']):,} of {r['tested']:,}")
        for n in r["broken"][:3]:
            who = key_label(rows[n], key) if key else f"row {n + 1}"
            print(f"    {who}: " + ", ".join(f"{c} {'(blank)' if is_null(rows[n].get(c)) else str(rows[n].get(c))[:40]}" for c in cs) + (" ..." if len(cs) < len(r["columns"]) else ""))
    if len(bad) > a.show:
        print(f"  ... {len(bad) - a.show} more (--show)")
    if good and a.all:
        print("in every row:")
        for r in good:
            print(f"  {r['rule']} ({r['tested']:,})")
    if found:
        print("A lead, not proof: ask of each rule whether it must hold." + (f" {a.schema} has them for check: delete those that need not." if a.schema else " --schema FILE saves them for check."))
    return 0


def qi(name: str) -> str:
    return '"' + str(name).replace('"', '""') + '"'


def count_in(d: dict, c: str) -> None:
    d[c] = d.get(c, 0) + 1


def is_empty(v) -> bool:
    return v is None or not str(v).strip()


def by_column(d: dict) -> str:
    return ", ".join(f"{c} {n}" for c, n in d.items())


def upsert(rows: list[dict], db: str, table: str, key: list[str], delete: bool = False, max_drop: float = 0.2, keep_filled: bool = False) -> dict:
    """`blanked` counts, by column, the values of the table that an empty one of ROWS replaced; with KEEP_FILLED they stay and count as `kept`.
    A word such as N/A over a value is written either way and counts in `null_words`: NA may be North America."""
    cols = []
    for r in rows:
        cols += [c for c in r if c not in cols]
    missing = [k for k in key if k not in cols]
    if rows and missing:
        raise ValueError(f"key {missing} not in columns {cols}")
    seen = set()
    for r in rows:
        k = key_of(r, key)
        if any(is_null(r.get(c)) for c in key):
            raise ValueError(f"empty key in row {r}")
        if k in seen:
            raise ValueError(f"duplicate key {list(k)}; dedupe before upserting")
        seen.add(k)
    res = {"table": table, "rows": len(rows), "inserted": 0, "updated": 0,
           "unchanged": 0, "added_columns": [], "blanked": {}, "kept": {}, "null_words": {}}
    con = sqlite3.connect(db)
    try:
        with con:
            con.execute("BEGIN")
            have = [r[1] for r in con.execute(f"PRAGMA table_info({qi(table)})")]
            if not have:
                defs = ", ".join(f"{qi(c)} TEXT" for c in cols)
                con.execute(f"CREATE TABLE {qi(table)} ({defs}, UNIQUE ({', '.join(map(qi, key))}))")
                have = list(cols)
            elif any(k not in have for k in key):
                raise ValueError(f"table {table} has no key column(s) {key}")
            for c in cols:
                if c not in have:
                    con.execute(f"ALTER TABLE {qi(table)} ADD COLUMN {qi(c)} TEXT")
                    have.append(c)
                    res["added_columns"].append(c)
            where = " AND ".join(f"{qi(k)} IS ?" for k in key)
            typed = [r[1] for r in con.execute(f"PRAGMA table_info({qi(table)})") if r[1] in key and r[2].upper() != "TEXT"]
            if delete or typed:
                names, marks = ", ".join(map(qi, key)), ", ".join("?" * len(key))
                con.execute(f"CREATE TEMP TABLE dw_file_keys AS SELECT {names} FROM {qi(table)} WHERE 0")       # the types of the table: 7 in an INTEGER key is the file's "7"
                con.executemany(f"INSERT INTO dw_file_keys VALUES ({marks})", ([str(r[c]) for c in key] for r in rows))
                new = {}
                for k, r in zip(con.execute("SELECT * FROM dw_file_keys ORDER BY rowid").fetchall(), rows):
                    if k in new:
                        raise ValueError(f"keys {[str(new[k][c]) for c in key]} and {[str(r[c]) for c in key]} are one key in {table}, where {', '.join(typed)} holds numbers; nothing was written")
                    new[k] = r
            if delete:                                                         # ROWS is all there is: what the table holds beyond it goes
                old = {}
                for vals in con.execute(f"SELECT {', '.join(map(qi, have))} FROM {qi(table)} ORDER BY {_rowid(have)}"):
                    row = dict(zip(have, vals))
                    old[tuple(row[c] for c in key)] = row
                why = "" if max_drop >= 1 else "; ".join(filter(None, (cut_line(rows), cut_short(old, new, max_drop))))
                if why:
                    raise ValueError(f"the file may not be a whole pull: {why}. Nothing was written. If they are really gone: --max-drop 1")
                gone = [k for k in old if k not in new]
                con.executemany(f"DELETE FROM {qi(table)} WHERE {where}", gone)
                res["deleted"] = len(gone)
            for r in rows:
                vals = {c: (None if r.get(c) is None else str(r[c])) for c in cols}
                kv = [vals[k] for k in key]
                cur = con.execute(f"SELECT {', '.join(map(qi, cols))} FROM {qi(table)} WHERE {where}", kv).fetchone()
                if cur is None:
                    con.execute(f"INSERT INTO {qi(table)} ({', '.join(map(qi, cols))}) VALUES ({', '.join('?' * len(cols))})",
                                [vals[c] for c in cols])
                    res["inserted"] += 1
                    continue
                for c, was in zip(cols, cur):
                    if is_empty(vals[c]) and not is_empty(was):
                        count_in(res["kept" if keep_filled else "blanked"], c)
                        if keep_filled:
                            vals[c] = was
                    elif is_null(vals[c]) and not is_null(was):
                        count_in(res["null_words"].setdefault(c, {}), vals[c].strip())
                if list(cur) == [vals[c] for c in cols]:
                    res["unchanged"] += 1
                else:
                    sets = ", ".join(f"{qi(c)} = ?" for c in cols if c not in key)
                    con.execute(f"UPDATE {qi(table)} SET {sets} WHERE {where}",
                                [vals[c] for c in cols if c not in key] + kv)
                    res["updated"] += 1
    finally:
        con.close()
    return res


def cmd_upsert(a) -> int:
    key = [k.strip() for k in a.key.split(",") if k.strip()]
    try:
        if not 0 <= a.max_drop <= 1:
            raise ValueError("--max-drop is a share from 0 to 1")
        r = upsert(load(a.file), a.db, a.table, key, a.delete, a.max_drop, a.keep_filled)
    except sqlite3.Error as e:
        raise ValueError(f"sqlite: {e}")
    if a.json:
        print(json.dumps(r, indent=2))
    else:
        print(f"{r['table']}: {r['rows']} rows -> inserted {r['inserted']}  updated {r['updated']}  unchanged {r['unchanged']}" + (f"  deleted {r['deleted']}" if a.delete else ""))
        if r["added_columns"]:
            print("  added columns: " + ", ".join(r["added_columns"]))
        if r["blanked"]:
            print(f"  warn values lost to a blank in the file: {by_column(r['blanked'])}. If a blank means that the value was not sent: restore the table and use --keep-filled")
        if r["kept"]:
            print(f"  kept, the file has a blank there: {by_column(r['kept'])}")
        for c, words in r["null_words"].items():
            print(f"  warn written over a value of {c}: " + ", ".join(f'"{w}" {n}' for w, n in words.items()) + ". Is that word a value here, or does it mean none?")
    return 0


# harvestwright: Needham, Hunger and Simons, DuckDB in Action, ch. 5.2; Aubury and Letcher, Getting Started with DuckDB, ch. 2 - 2026-12-30
SNIFF = 20480  # DuckDB guesses the types of a CSV file from this many rows
CODE = re.compile(r"[+-]?0\d+|\d+[eE]\d+|0[xX][0-9a-fA-F]+")  # text that a number type would change: 00501, 12E4, 0x1F
GUESS = "no value says which part is the day, so DuckDB guesses (a plain date day first)"
SLASHED = re.compile(r"\s*(\d{1,2})[/.-](\d{1,2})[/.-](\d{4}|\d{2})(?=[\sT]|$)")


def _open_csv(path: str, encoding: str):
    return (gzip.open if str(path).lower().endswith(".gz") else open)(path, "rt", encoding=encoding, newline="")


def _csv_encoding(path: str) -> str:
    """Decodes the whole file: DuckDB refuses it over one late byte."""
    with (gzip.open if str(path).lower().endswith(".gz") else open)(path, "rb") as f:
        if f.read(2) in (b"\xff\xfe", b"\xfe\xff"):
            return "utf-16"
    for name in ("utf-8-sig", "cp1252"):
        try:
            with _open_csv(path, name) as f:
                while f.read(1 << 20):
                    pass
            return name
        except UnicodeDecodeError:
            pass
    return "latin-1"  # takes every byte


def _is_float(v: str) -> bool:
    try:
        return math.isfinite(float(v.replace(",", "")))
    except ValueError:
        return False


def csv_layout(path: str, header: str = "auto") -> dict:
    """Encoding, delimiter, the lines above the table, and its names, judged on the first 2,000 rows."""
    encoding, best = _csv_encoding(path), None
    for delim in ",;\t|":
        with _open_csv(path, encoding) as f:
            r = csv.reader(f, delimiter=delim)
            rows = [(r.line_num, row) for row in itertools.islice(r, 2000)]
        widths = Counter(len(row) for _, row in rows if row)
        if not widths:
            raise ValueError(f"{path} is empty")
        width, n = max(widths.items(), key=lambda w: (w[1], w[0]))
        score = (width > 1, n / sum(widths.values()), width)
        if best is None or score > best[0]:
            best = (score, delim, width, rows)
    _, delim, width, rows = best
    top = next((i for i, (_, row) in enumerate(rows) if len(row) >= width and not (row[0].startswith("#") and i + 1 < len(rows))), 0)
    first = rows[top][1]
    body = [row for _, row in rows[top + 1:] if len(row) == len(first)]
    numeric = [i for i, col in enumerate(zip(*body)) if (full := [v for v in col if v.strip()]) and all(map(_is_float, full))]
    figures = [first[i].strip() for i in numeric if _is_float(first[i])]
    years = len(set(figures)) == len(figures) and all(re.fullmatch(r"(1[89]|20|21)\d\d", v) for v in figures)
    names = header == "yes" or header == "auto" and (not figures or years and len(figures) < len(first))
    return {"encoding": encoding, "delim": delim, "header": names, "names": first, "skip": rows[top - 1][0] if top else 0, "above": [", ".join(row) for _, row in rows[:top] if row]}


def csv_rows(path: str, layout: dict):
    """The rows under the header as Python's csv module reads them, with their line numbers; empty lines are no rows."""
    with _open_csv(path, layout["encoding"]) as f:
        for _ in range(layout["skip"]):
            f.readline()
        r = csv.reader(f, delimiter=layout["delim"])
        if layout["header"]:
            next((row for row in r if row), None)
        for row in r:
            if row:
                yield layout["skip"] + r.line_num, row


def duck_options(path: str, layout: dict) -> tuple[list[tuple[str, str]], int, int]:
    """What DuckDB has to be told about this file, each with its reason; then the rows and the width."""
    names, n, width, odd, hashes = layout["names"], 0, len(layout["names"]), [], []
    codes, dates, late = {}, {}, set()                                         # per column: the first value that a number would change; how its dates read
    text, points = [False] * width, [False] * width
    for line, row in csv_rows(path, layout):
        n += 1
        if len(row) != len(names):
            odd.append((line, len(row)))
            width = max(width, len(row))
        if row[0].startswith("#"):
            hashes.append(line)
        for i, v in enumerate(row[:len(names)]):
            s = v.strip()
            if not s or text[i]:
                continue
            if i not in codes and CODE.fullmatch(s):
                codes[i] = (s, line)
            points[i] = points[i] or "." in s
            d = SLASHED.match(s)
            if d:
                a, b = int(d[1]), int(d[2])
                seen = dates.setdefault(i, [0, 0, 0, s])
                seen[0] += a > 12
                seen[1] += b > 12
                seen[2] += 1
            elif not _is_float(s) and not CODE.fullmatch(s):
                text[i] = True                                                 # DuckDB keeps the column as text, if it sees this row
                if n > SNIFF:
                    late.add(i)
    codes = {i: c for i, c in codes.items() if not text[i] and not (points[i] and "e" in c[0].lower() and "x" not in c[0].lower())}      # 1.5 and 2e3 are measurements
    layout["codes"] = set(codes)
    q = lambda s: "'" + str(s).replace("'", "''") + "'"
    out = []
    if layout["encoding"] != "utf-8-sig":
        out.append((f"encoding={q({'cp1252': 'CP1252', 'utf-16': 'UTF-16'}.get(layout['encoding'], layout['encoding']))}", "the file is not UTF-8"))
    out.append((f"delim={q(layout['delim'])}, header={str(layout['header']).lower()}", "as found in the file"))
    if layout["skip"]:
        out.append((f"skip={layout['skip']}", f"{layout['skip']} line(s) above the table" + (f", the last one {layout['above'][-1][:60]!r}" + ("; if that is the name of a single column, load the file without options" if len(layout["above"]) == 1 and layout["skip"] == 1 else "") if layout["above"] else "")))
    if odd:
        out.append(("null_padding=true", f"{len(odd):,} row(s) with more or fewer than {len(names)} fields, the first at line {odd[0][0]} with {odd[0][1]}"))
    if hashes:
        out.append(("comment=''", f"{len(hashes):,} row(s) begin with #, the first at line {hashes[0]}: DuckDB drops them as comments"))
    if n > SNIFF:
        out.append(("sample_size=-1", f"the types are guessed from the first {SNIFF:,} of {n:,} rows" + (f"; {', '.join(names[i] for i in sorted(late))} turns to text after them" if late else "")))
    types = {names[i]: f"{v} at line {line} would lose its text" for i, (v, line) in codes.items()}
    types |= {names[i]: f"{v} and the others: {GUESS}. Once you know, use dateformat='%m/%d/%Y' or '%d/%m/%Y'" for i, (day, month, _, v) in dates.items() if not text[i] and not (day or month)}
    if types and layout["header"]:
        out.append(("types={" + ", ".join(f"{q(c.strip())}: 'VARCHAR'" for c in types) + "}", "; ".join(f"{c}: {why}" for c, why in types.items())))
    return out, n, width


def duck_try(con, path: str, options: list[str], layout: dict, n: int, width: int) -> tuple[int, str]:
    """Reads the file with DuckDB beside Python's csv module. 0: the same; 1: every row, but a value differs; 2: refused, or other rows or columns."""
    call = f"SELECT * FROM read_csv({', '.join(['?'] + options)})"
    layout["words"] = []
    try:
        cur = con.execute(call, [str(path)])
        got = [str(d[1]) for d in cur.description]
        names = [d[0] for d in cur.description]
        if len(names) != width:
            return 2, f"{len(names)} column(s), the file has {width}"
        if layout["header"]:
            for a, b in zip(layout["names"], names):
                if a.strip() and a.strip().lower() != b.strip().lower() and not re.sub(r"_\d+$", "", b).strip().lower() == a.strip().lower():
                    return 2, f"the column {a.strip()} is called {b}"
        count, rows, first, words = 0, csv_rows(path, layout), None, {}
        while chunk := cur.fetchmany(5000):
            for row in chunk:
                count += 1
                line, want = next(rows, (None, None))
                if want is None or first:
                    continue
                for i, (v, kind) in enumerate(zip(row, got)):
                    w = want[i] if i < len(want) else ""
                    if kind == "BOOLEAN" and i not in words and w.strip().lower() not in ("", "true", "false"):
                        words[i] = (names[i], w.strip())
                    if _cell_differs(w, v, kind, i in layout["codes"]):
                        k = max(0, len(os.path.commonprefix([w, str(v)])) - 8)
                        first = f"line {line}, {names[i]}: {w[k:k + 40]!r} became {str(v)[k:k + 40]!r}"
                        break
        layout["words"] = list(words.values())
        return (2, f"{count:,} of {n:,} rows") if count != n else (1, first) if first else (0, "the same")
    except Exception as e:                                                     # duckdb.Error, or a value Python cannot hold
        said = [s.strip() for s in str(e).splitlines() if s.strip()]
        return 2, "refused: " + " ".join(said[:1] + [s for s in said[1:4] if not s.startswith(("Possible", "Original"))])[:200]


def _cell_differs(want: str, v, kind: str, code: bool) -> bool:
    s = want.strip()
    if v is None:
        return bool(s)
    if kind == "VARCHAR":
        bare = lambda x: re.sub(r'["\s]+', " ", x).strip()                      # broken quotes and line ends: neither reader is the judge
        return str(v) != want and bare(str(v)) != bare(want)
    if kind in ("BIGINT", "INTEGER", "HUGEINT", "BIGNUM", "DOUBLE") or kind.startswith("DECIMAL"):
        if code and CODE.fullmatch(s):
            return True
        try:
            return float(s.replace(",", "")) != float(v) and not (float(v) != float(v) and s.lower().endswith("nan")) or kind == "DOUBLE" and s.lstrip("+-").isdigit() and int(s) != int(v)
        except (ValueError, OverflowError):
            return True
    d = SLASHED.match(want)
    if d and hasattr(v, "month") and max(int(d[1]), int(d[2])) > 12:
        return v.month != min(int(d[1]), int(d[2]))
    return False


def duck(path: str, header: str = "auto") -> dict:
    layout = csv_layout(path, header)
    options, n, width = duck_options(path, layout)
    res = {"file": str(path), "rows": n, "columns": width, "encoding": layout["encoding"], "options": [o for o, _ in options], "why": [w for _, w in options], "version": None, "plain": None, "tried": None, "words": []}
    try:
        import duckdb  # only to prove the call
    except ImportError:
        duckdb = None
    if duckdb:
        res["version"] = duckdb.__version__
        con = duckdb.connect()
        try:
            res["plain"] = duck_try(con, path, [], layout, n, width)[1]
            words = layout.get("words", [])
            if res["plain"] == "the same" and any(GUESS in w for w in res["why"]):
                res["plain"] = GUESS
            have, why, best = res["options"], res["why"], None
            loose, quotes, pad, text, one = "strict_mode=false", "quote='\"', escape='\"'", "null_padding=true", "all_varchar=true", "parallel=false"
            calls = [have + [e for e in extra if e not in have] for extra in (
                [], [loose], [quotes], [loose, quotes], [pad], [pad, one], [loose, pad], [loose, quotes, pad, one], [text], [text, loose], [text, loose, quotes], [text, loose, quotes, pad, one])]
            names, spelled = layout["names"] if layout["header"] else [], []
            for i in range(width):                                             # the last way out: nothing left to guess, and every column as text
                name = names[i].strip() if i < len(names) and names[i].strip() else f"column{i}"
                spelled.append(name if name.lower() not in map(str.lower, spelled) else f"{name}_{i}")
            spelled = [o for o in have if not o.startswith(("types=", "sample_size=", pad))] + ["auto_detect=false", quotes, "columns={" + ", ".join("'" + s.replace("'", "''") + "': 'VARCHAR'" for s in spelled) + "}", pad, one]
            for call in calls + [spelled, spelled + [loose]]:
                level, said = duck_try(con, path, call, layout, n, width)
                if best is None or level < best[0]:
                    best, best_words = (level, said, call), layout.get("words", [])
                if not level:
                    break
            res["tried"], res["options"] = best[1:]
            res["words"] = words if res["plain"] == "the same" else best_words
            reason = {**dict(zip(have, why)), loose: "quotes inside a field, or line ends of two kinds", pad: "rows with fewer fields than the others", one: "short rows and line breaks inside quotes cannot be read in parallel"}
            res["why"] = [reason.get(o, "without it DuckDB does not read the file as it stands") for o in res["options"]]
        finally:
            con.close()
    quoted = res["quoted"] = "'" + str(path).replace("'", "''") + "'"
    res["call"] = f"read_csv({', '.join([quoted] + res['options'])})"
    return res


def cmd_duck(a) -> int:
    if Path(a.file).suffix.lower() in (".json", ".jsonl", ".ndjson", ".parquet"):
        raise ValueError("duck is for CSV files: JSON and Parquet carry their own types")
    r = duck(a.file, a.header)
    if a.json:
        print(json.dumps(r, ensure_ascii=False, indent=2))
    else:
        print(f"{a.file}: {r['rows']:,} rows, {r['columns']} columns, {'UTF-8' if r['encoding'] == 'utf-8-sig' else r['encoding']} (Python's csv module)")
        if r["plain"] == "the same":
            print(f"DuckDB {r['version']} reads it the same without options: FROM {r['quoted']}")
        else:
            print(f"\nFROM {r['call']}\n")
            for o, w in zip(r["options"], r["why"]):
                print(f"  {o}\n      {w}")
            if r["version"]:
                print(f"\nDuckDB {r['version']} without options: {r['plain']}")
                print("with this call: " + ("every row and value as in the file" if r["tried"] == "the same" else f"NOT PROVEN, {r['tried']}"))
            else:
                print(f"\nnot tried, this Python has no duckdb package: compare count(*) with {r['rows']:,}")
        if r["words"]:
            print("true/false now, words in the file: " + ", ".join(f"{name} ({word})" for name, word in r["words"]) + ". types={'NAME': 'VARCHAR'} keeps the words; do that when NO is Norway")
    if r["plain"] == "the same":
        return 0
    return 1 if r["tried"] in ("the same", None) else 2


FAR = "9999-12-31"
SPAN = ("valid_from", "valid_to")


def stamp(v, day_first: bool = False) -> str | None:
    """A day, or a day and time in UTC, as ISO text that sorts by time; midnight is the day itself."""
    s = str(v).strip()
    if len(s) > 10:
        try:
            d = datetime.fromisoformat(s[:-1] + "+00:00" if s[-1:] in "Zz" else s)
            if d.tzinfo:
                d = d.astimezone(timezone.utc).replace(tzinfo=None)
            return d.date().isoformat() if d == datetime(d.year, d.month, d.day) else d.isoformat()
        except (ValueError, OverflowError):
            pass
    d = to_day(s, day_first)
    return d.isoformat() if d else None


def day_first_in(texts) -> bool:
    return any(m[7] and int(m[7]) > 12 for m in (DAY.match(str(t).strip()) for t in texts if t is not None) if m)


def order_unknown(texts) -> bool:
    """Dates such as 03/04/2026 are among them, and no part over 12 tells the day from the month."""
    parts = [(int(m[7]), int(m[8])) for m in (DAY.match(str(t).strip()) for t in texts if t is not None) if m and m[7]]
    return bool(parts) and max(map(max, parts)) <= 12


def pull_date(path: str) -> str | None:
    m = re.findall(r"(?<!\d)((?:19|20)\d\d)([-_.]?)(\d\d)\2(\d\d)(?!\d)", Path(path).name)
    try:
        return date(int(m[-1][0]), int(m[-1][2]), int(m[-1][3])).isoformat() if m else None
    except ValueError:
        return None


def _keyed(rows: list[dict], key: list[str], what: str) -> dict:
    """Rows by key; a missing column, an empty key or the same key twice is refused, as in upsert."""
    out = {}
    for r in rows:
        if any(is_null(r.get(c)) for c in key):
            raise ValueError(f"{what}: " + (f"no column {next(c for c in key if c not in r)!r}" if any(c not in r for c in key) else f"empty key in row {r}"))
        k = tuple(norm_key(r[c]) for c in key)
        if k in out:
            raise ValueError(f"{what}: duplicate key {list(k)}; dedupe first")
        out[k] = r
    return out


def _table_columns(con, table: str) -> list[str]:
    return [r[1] for r in con.execute(f"PRAGMA table_info({qi(table)})")]


def _rowid(cols: list[str]) -> str:
    """A name for sqlite's own row number that no column of the table hides."""
    names = {c.lower() for c in cols}
    if free := next((n for n in ("rowid", "_rowid_", "oid") if n not in names), None):
        return free
    raise ValueError("the pull has columns rowid, _rowid_ and oid; rename one")


def versions_add(pulls: list, db: str, table: str, key: list[str], track: list[str] | None = None, ignore: list[str] | None = None,
                 columns_changed: bool = False, partial: bool = False, max_drop: float = 0.2) -> list[dict]:
    """Put dated pulls [(day, rows)] into a history: one row per key and period, valid_from included, valid_to excluded.
    A key whose tracked columns changed gets a new row, one that is gone from a full pull is closed. All pulls or none."""
    log, res, fresh = table + "_pulls", [], not Path(db).exists()
    con = sqlite3.connect(db)
    try:
        with con:
            con.execute("BEGIN")
            have = _table_columns(con, table)
            if have and (any(c not in have for c in SPAN) or not _table_columns(con, log)):
                raise ValueError(f"table {table} was not made by `versions add`; use another --table")
            con.execute(f"CREATE TABLE IF NOT EXISTS {qi(log)} (pulled TEXT PRIMARY KEY, content TEXT, rows INTEGER, options TEXT)")
            done = dict(con.execute(f"SELECT pulled, content FROM {qi(log)}"))
            kept = con.execute(f"SELECT options FROM {qi(log)} ORDER BY pulled DESC LIMIT 1").fetchone()
            asked = {"key": key, "track": track, "ignore": ignore, "partial": partial}
            if kept:
                old = json.loads(kept[0])
                for o, v in asked.items():
                    if v and v != old[o]:
                        raise ValueError(f"{table} was built with --{o} {old[o]}, now {v}; a history needs the same rule throughout: build it again from all pulls")
                asked = old
            key, track, ignore, partial = asked["key"], asked["track"], asked["ignore"] or [], asked["partial"]
            cols = [c for c in have if c not in SPAN]
            now, ever = {}, {}  # open rows by key; how the table spells each key it has had
            if set(ignore) & set(key):
                raise ValueError("--ignore names a key column")
            if have:
                for r in con.execute(f"SELECT DISTINCT {', '.join(map(qi, key))} FROM {qi(table)}"):
                    ever.setdefault(tuple(map(norm_key, r)), list(r))
                for rowid, *vals in con.execute(f"SELECT {_rowid(cols)}, {', '.join(map(qi, cols))} FROM {qi(table)} WHERE valid_to = ? ORDER BY 1", (FAR,)):
                    r = dict(zip(cols, vals))
                    now[tuple(norm_key(r[c]) for c in key)] = (rowid, r)
            for on, rows in sorted(pulls, key=lambda p: p[0]):
                what = f"pull of {on}"
                new = _keyed(rows, key, what)
                fields = [c for c in dict.fromkeys(c for r in rows for c in r) if c is not None and c not in ignore]
                if set(fields) & set(SPAN):
                    raise ValueError(f"{what} has a column {' or '.join(SPAN)}: it is a history already; `versions check` reads it")
                content = hashlib.sha1("".join(sorted(fingerprint(r, sorted(fields)) for r in rows)).encode()).hexdigest()
                n = {"pulled": on, "rows": len(new), "new": 0, "changed": 0, "back": 0, "dropped": 0, "overwritten": 0, "moved": {}, "blanked": {}, "blanked_everywhere": {}, "columns": []}
                if on in done:
                    if done[on] != content:
                        raise ValueError(f"{what} is loaded already with other rows; give the second pull of a day its time with --on, or build the history again")
                    res.append({**n, "loaded_before": True})
                    continue
                if done and on < max(done):
                    raise ValueError(f"{what} is older than the newest one loaded ({max(done)}); build the history again from all pulls: the files are the record")
                lost = [k for k in now if k not in new]
                why = "" if partial or max_drop >= 1 or not now else "; ".join(filter(None, (cut_line(rows), cut_short({k: r for k, (_, r) in now.items()}, new, max_drop))))
                if why:
                    raise ValueError(f"{what}: {why}. Was it cut short? If they are really gone: --max-drop 1; if a pull holds only changes: --partial")
                differ = [c for c in fields if c not in cols] + [c for c in cols if c not in fields]
                if cols and rows and differ:
                    if not columns_changed:
                        raise ValueError(f"{what} has other columns than the history: {', '.join(differ)}. A renamed column: rename it in the file. "
                                         "One you do not need: --ignore from the first pull on. Else --columns-changed: each key gets a new version")
                    n["columns"] = differ
                for c in fields:
                    if c not in cols:
                        if have:
                            con.execute(f"ALTER TABLE {qi(table)} ADD COLUMN {qi(c)} TEXT")
                        cols.append(c)
                if not have:
                    if not cols:
                        raise ValueError(f"{what} is empty, and there is no history yet")
                    for c in track or []:
                        if c not in cols:
                            raise ValueError(f"--track: no column {c!r} in {what}")
                    con.execute(f"CREATE TABLE {qi(table)} ({', '.join(qi(c) + ' TEXT' for c in cols)}, valid_from TEXT NOT NULL, valid_to TEXT NOT NULL)")
                    con.execute(f"CREATE INDEX {qi(table + '_key')} ON {qi(table)} ({', '.join(map(qi, key))}, valid_from)")
                    have = cols
                row_no = _rowid(cols)
                same_key = " AND ".join(f"{qi(c)} IS ?" for c in key)
                for k, r in new.items():
                    vals = {c: None if r.get(c) is None else str(r[c]) for c in cols}
                    if k in now:
                        rowid, cur = now[k]
                        moved = [c for c in cols if c not in key and norm(cur.get(c)) != norm(vals[c])]
                        opens = [c for c in moved if track is None or c in track]
                        for c in moved:
                            count_in(n["moved"], c)
                            if c in fields and is_empty(vals[c]):       # a tracked value stands in the older version, any other is lost
                                count_in(n["blanked" if c in opens else "blanked_everywhere"], c)
                        over = [c for c in moved if c not in opens]
                        if over:
                            con.execute(f"UPDATE {qi(table)} SET {', '.join(qi(c) + ' = ?' for c in over)} WHERE {same_key}", [vals[c] for c in over] + [cur[c] for c in key])
                            n["overwritten"] += 1
                            now[k] = (rowid, {**cur, **{c: vals[c] for c in over}})
                        if not opens:
                            continue
                        con.execute(f"UPDATE {qi(table)} SET valid_to = ? WHERE {row_no} = ?", (on, rowid))
                        vals.update({c: cur[c] for c in key})  # 101 and 101.0 stay one key in the file too
                        n["changed"] += 1
                    elif k in ever:
                        vals.update(zip(key, ever[k]))
                        n["back"] += 1
                    else:
                        n["new"] += 1
                    ever[k] = [vals[c] for c in key]
                    put = con.execute(f"INSERT INTO {qi(table)} ({', '.join(map(qi, cols))}, valid_from, valid_to) VALUES ({', '.join('?' * (len(cols) + 2))})",
                                      [vals[c] for c in cols] + [on, FAR])
                    now[k] = (put.lastrowid, vals)
                if not partial:
                    for k in lost:
                        con.execute(f"UPDATE {qi(table)} SET valid_to = ? WHERE {row_no} = ?", (on, now.pop(k)[0]))
                    n["dropped"] = len(lost)
                con.execute(f"INSERT INTO {qi(log)} VALUES (?, ?, ?, ?)", (on, content, len(new), json.dumps(asked)))
                done[on] = content
                res.append(n)
    finally:
        con.close()
        if fresh and Path(db).exists() and not Path(db).stat().st_size:
            Path(db).unlink()  # nothing was written
    return res


def versions_rows(source: str, table: str | None, start: str = SPAN[0], end: str = SPAN[1], closed: bool = False) -> tuple[list[dict], list[str], int]:
    """(rows with valid_from and valid_to as sortable text, days of the pulls when known, rows with an unreadable date)
    of a history in sqlite or in a file somebody else made. closed: the end day still belongs to the row."""
    if Path(source).suffix.lower() in (".csv", ".json", ".jsonl", ".ndjson"):
        rows, pulls = load(source), []
        for c in (start, end):
            if rows and not any(c in r for r in rows):
                raise ValueError(f"{source}: no column {c!r}; name the two with --from and --to")
    else:
        if not Path(source).is_file():
            raise ValueError(f"{source} not found; `versions add` makes it")
        con = sqlite3.connect(source)
        try:
            tables = [r[0] for r in con.execute("SELECT name FROM sqlite_master WHERE type = 'table'") if set((start, end)) <= set(_table_columns(con, r[0]))]
            if table not in tables:
                if table or len(tables) != 1:
                    raise ValueError(f"{source}: " + (f"no history {table!r}; " if table else "") + (f"--table one of {', '.join(tables)}" if tables else "it holds no history"))
                table = tables[0]
            cur = con.execute(f"SELECT * FROM {qi(table)}")
            names = [d[0] for d in cur.description]
            rows = [dict(zip(names, r)) for r in cur]
            pulls = [r[0] for r in con.execute(f"SELECT pulled FROM {qi(table + '_pulls')} ORDER BY pulled")] if _table_columns(con, table + "_pulls") else []
        finally:
            con.close()
    first, out, bad = day_first_in([r.get(c) for r in rows for c in (start, end)]), [], 0
    for r in rows:
        a = stamp(r.get(start), first) if not is_null(r.get(start)) else None
        b = FAR if is_null(r.get(end)) else stamp(r[end], first)
        if a is None or b is None:
            bad += 1
            continue
        if closed and b < FAR:
            b = (date.fromisoformat(b[:10]) + timedelta(days=1)).isoformat() if len(b) == 10 else b
        out.append({**{c: v for c, v in r.items() if c not in (start, end)}, "valid_from": a, "valid_to": b})
    return out, pulls, bad


def by_key(rows: list[dict], key: list[str], what: str) -> dict:
    out: dict = {}
    for c in key:
        if rows and c not in rows[0]:
            raise ValueError(f"{what}: no column {c!r}; it has {', '.join(map(str, rows[0]))}")
    for r in rows:
        out.setdefault(tuple(norm_key(r.get(c)) for c in key), []).append(r)
    return out


def versions_check(rows: list[dict], key: list[str]) -> dict:
    """What makes a history give two answers or none for one date: overlaps, two open rows, an end before its start."""
    res = {"rows": len(rows), "keys": 0, "backwards": [], "overlap": [], "two_open": [], "gaps": [], "repeats": 0}
    for k, vs in by_key(rows, key, "history").items():
        res["keys"] += 1
        res["backwards"] += [[list(k), v["valid_from"], v["valid_to"]] for v in vs if v["valid_from"] >= v["valid_to"]]
        vs = sorted((v for v in vs if v["valid_from"] < v["valid_to"]), key=lambda v: (v["valid_from"], v["valid_to"]))
        if sum(v["valid_to"] >= FAR for v in vs) > 1:
            res["two_open"].append([list(k), sum(v["valid_to"] >= FAR for v in vs)])
        reach = None
        for v in vs:
            if reach is not None and v["valid_from"] < reach["valid_to"]:
                res["overlap"].append([list(k), v["valid_from"], reach["valid_to"]])
            elif reach is not None and v["valid_from"] > reach["valid_to"]:
                res["gaps"].append([list(k), reach["valid_to"], v["valid_from"]])
            elif reach is not None:
                res["repeats"] += all(norm(v.get(c)) == norm(reach.get(c)) for c in v if c not in SPAN)
            if reach is None or v["valid_to"] > reach["valid_to"]:
                reach = v
    return res


def versions_at(rows: list[dict], on: str) -> list[dict]:
    return [r for r in rows if r["valid_from"] <= on < r["valid_to"]]


def versions_join(rows: list[dict], pulls: list[str], facts: list[dict], key: list[str], fact_key: list[str], when: str,
                  from_start: bool = False) -> tuple[list[dict], dict]:
    """Each fact with the version of its own date. The summary counts the facts without one, by reason, and those that
    today's version would have described differently."""
    if facts and any(c not in facts[0] for c in [when, *fact_key]):
        raise ValueError(f"the facts have no column {next(c for c in [when, *fact_key] if c not in facts[0])!r}")
    hist = by_key(rows, key, "history")
    begin = min(pulls or [r["valid_from"] for r in rows], default=FAR)
    starts = {}
    for k, vs in hist.items():
        vs.sort(key=lambda v: v["valid_from"])
        if from_start and vs[0]["valid_from"] == begin:
            vs[0] = {**vs[0], "valid_from": ""}
        starts[k] = [v["valid_from"] for v in vs]
    more = list(dict.fromkeys(c for r in rows for c in r if c not in key and c not in SPAN))
    taken = set(facts[0]) if facts else set()
    names = {c: c if c not in taken else next(n for n in (c + "_then" + "_" * i for i in range(99)) if n not in taken) for c in [*more, "valid_from"]}
    first = day_first_in([f.get(when) for f in facts])
    n = {"facts": len(facts), "matched": 0, "no such key": 0, "before the history begins": 0, "key not there on that date": 0, "date not readable": 0,
         "between_pulls": 0, "not_today": 0, "differs": {}}
    out = []
    for f in facts:
        k, d, v = tuple(norm_key(f.get(c)) for c in fact_key), stamp(f.get(when), first) if not is_null(f.get(when)) else None, None
        vs = hist.get(k)
        if d is None:
            n["date not readable"] += 1
        elif vs is None:
            n["no such key"] += 1
        else:
            i = bisect.bisect_right(starts[k], d) - 1
            if i >= 0 and d < vs[i]["valid_to"]:
                v = vs[i]
            elif d < begin:
                n["before the history begins"] += 1
            else:
                n["key not there on that date"] += 1
        if v:
            n["matched"] += 1
            if v["valid_to"] < FAR:
                j = bisect.bisect_left(pulls, v["valid_to"])
                n["between_pulls"] += bool(j and d > pulls[j - 1])
            last = vs[-1]
            if last["valid_to"] < FAR:
                n["not_today"] += 1
            for c in more:
                if norm(v.get(c)) != norm(last.get(c)):
                    n["differs"][c] = n["differs"].get(c, 0) + 1
        out.append({**f, **{names[c]: (v or {}).get(c) for c in more}, names["valid_from"]: (v or {}).get("valid_from")})
    return out, n


def _split(text: str | None) -> list[str] | None:
    return [c.strip() for c in text.split(",") if c.strip()] if text else None


def _write_rows(path: str, rows: list[dict], cols: list[str]) -> None:
    with open(path, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def cmd_versions(a) -> int:
    key = _split(a.key)
    if not key:
        raise ValueError("--key names no column")
    if a.out and Path(a.out).exists() and any(Path(f).exists() and Path(a.out).samefile(f) for f in [a.db, *a.args]):
        raise ValueError(f"--out {a.out} is one of the files read: give another name")
    if a.action == "add":
        if not a.args or not a.table:
            raise ValueError("add needs one or more pulls and --table")
        if a.on and len(a.args) > 1:
            raise ValueError("--on dates one pull; several need the date in their file names")
        if not 0 <= a.max_drop <= 1:
            raise ValueError("--max-drop is a share from 0 to 1")
        pulls = []
        for f in a.args:
            on = stamp(a.on) if a.on else pull_date(f)
            if not on:
                raise ValueError(f"--on {a.on}: not a date" if a.on else f"{f}: no date like 2026-12-29 in the file name; give it with --on")
            if on in [p[0] for p in pulls]:
                raise ValueError(f"two pulls dated {on}; add them one by one, each with its time: --on {on}T18:00")
            pulls.append((on, load(f)))
        res = versions_add(pulls, a.db, a.table, key, _split(a.track), _split(a.ignore), a.columns_changed, a.partial, a.max_drop)
        if a.json:
            print(json.dumps(res, indent=2))
            return 0
        for r in res:
            print(f"{r['pulled']}: {r['rows']} rows -> " + ("loaded before, nothing to do" if r.get("loaded_before") else
                  f"new {r['new']}  changed {r['changed']}  gone {r['dropped']}" + (f"  back {r['back']}" if r["back"] else "")
                  + (f"  overwritten {r['overwritten']}" if r["overwritten"] else "")))
            if r["columns"]:
                print(f"  columns changed: {', '.join(r['columns'])}")
            if r["blanked"]:
                print(f"  blank now: {by_column(r['blanked'])} (the version before has the value)")
            if r["blanked_everywhere"]:
                print(f"  warn blank now in every version, the value is lost: {by_column(r['blanked_everywhere'])}. To keep such values, build again with these columns under --track")
            shared = r["rows"] - r["new"] - r["back"]
            for c, m in r["moved"].items():
                if shared >= 10 and m > 0.5 * shared and c not in r["columns"]:
                    print(f"  warn {c}: changed in {m} of {shared} rows. A fetch time, a counter? Build again with --ignore {c}, or name the columns that matter with --track")
        return 0
    if a.action in ("at", "join") and len(a.args) != 1:
        raise ValueError("at needs a date" if a.action == "at" else "join needs the file with the facts")
    rows, pulls, bad = versions_rows(a.db, a.table, a.start, a.end, a.closed)
    if a.action == "check":
        r = {**versions_check(rows, key), "unreadable": bad}
        wrong = [w for w in ("backwards", "overlap", "two_open") if r[w]]
        if a.json:
            print(json.dumps(r, indent=2))
            return 1 if wrong or bad else 0
        print(f"{r['rows']} rows, {r['keys']} keys" + (f", {len(pulls)} pulls from {pulls[0]} to {pulls[-1]}" if pulls else ""))
        for w, text in (("backwards", "rows that end before they start, or on the same day"), ("overlap", "times two rows hold on one date"), ("two_open", "keys with more than one open row")):
            if r[w]:
                print(f"  FAIL {len(r[w])} {text}, e.g. " + "; ".join(f"{'|'.join(x[0])} {' '.join(map(str, x[1:]))}" for x in r[w][:a.show]))
        if bad:
            print(f"  FAIL {bad} rows without a readable date")
        if r["gaps"]:
            print(f"  note {len(r['gaps'])} gaps: the key was away for a time, e.g. " + "; ".join(f"{'|'.join(x[0])} {x[1]} to {x[2]}" for x in r["gaps"][:a.show]))
        if r["repeats"]:
            print(f"  note {r['repeats']} rows say the same as the row before them")
        if not wrong and not bad:
            print("  each key has at most one row for any date")
        return 1 if wrong or bad else 0
    if bad:
        raise ValueError(f"{bad} rows of the history have no readable date; `versions check` first")
    cols = list(dict.fromkeys(c for r in rows for c in r))
    if a.action == "at":
        on = stamp(a.args[0])
        if not on:
            raise ValueError(f"{a.args[0]}: not a date")
        got = versions_at(rows, on)
        if a.out:
            _write_rows(a.out, got, cols)
        if a.json:
            print(json.dumps(got, indent=2))
        else:
            print(f"{len(got)} rows on {on}" + (f" -> {a.out}" if a.out else ""))
            begin = min(pulls or [r["valid_from"] for r in rows], default=None)
            if begin and on < begin:
                print(f"  the history begins on {begin}")
            for r in got[: 0 if a.out else a.show]:
                print("  " + "  ".join(f"{c}={r[c]}" for c in cols if not is_null(r.get(c))))
        return 0
    if not a.when:
        raise ValueError("join needs --date, the column with the day of each fact")
    wrong = versions_check(rows, key)
    if wrong["overlap"] or wrong["backwards"]:
        raise ValueError("the history has two rows for one date; `versions check` lists them")
    facts = load(a.args[0])
    out, n = versions_join(rows, pulls, facts, key, _split(a.fact_key) or key, a.when, a.from_start)
    if a.out:
        _write_rows(a.out, out, list(dict.fromkeys(c for r in out for c in r if c is not None)))
    if a.json:
        print(json.dumps(n, indent=2))
    else:
        print(f"{n['facts']} facts, {n['matched']} with the version of their date" + (f" -> {a.out}" if a.out else ""))
        for why in ("no such key", "before the history begins", "key not there on that date", "date not readable"):
            if n[why]:
                print(f"  {n[why]} without one: {why}" + (" (--from-start takes the first version for them)" if why.startswith("before") and not a.from_start else ""))
        if order_unknown([f.get(a.when) for f in facts]):
            print(f"  note {a.when}: dates such as 03/04/2026 were read month first, and no row says which it is. Day first? Write them as 2026-04-03")
        if n["differs"]:
            print("  today's version says something else for " + ", ".join(f"{c} {m} ({m / n['matched']:.0%})" for c, m in sorted(n["differs"].items(), key=lambda x: -x[1])[:8]))
        if n["not_today"]:
            print(f"  {n['not_today']} belong to a key that is gone today: a join with the newest pull loses them")
        if n["between_pulls"]:
            print(f"  {n['between_pulls']} fall between two pulls that differ for their key: the change may have come before them")
    return 1 if n["matched"] < n["facts"] else 0


def cmd_diff(a) -> int:
    old, new = load(a.old), load(a.new)
    key = [k.strip() for k in a.key.split(",") if k.strip()]
    fields = [f.strip() for f in a.fields.split(",")] if a.fields else None
    for label, rows in (("OLD", old), ("NEW", new)):
        if rows and any(k not in rows[0] for k in key):
            print(f"error: key {key} not in {label} columns {list(rows[0])}", file=sys.stderr)
            return 2
    r = diff(old, new, key, fields, a.move)
    n_change = len(r["new"]) + len(r["dropped"]) + len(r["changed"])
    thin = min(r["old_rows"], r["new_rows"]) < a.min_rows
    if a.json:
        r["thin"] = thin
        print(json.dumps(r, indent=2, default=str))
    else:
        print(f"old {r['old_rows']} rows, new {r['new_rows']} rows, key {','.join(key)}")
        print(f"new {len(r['new'])}  dropped {len(r['dropped'])}  changed {len(r['changed'])}  unchanged {r['unchanged']}")
        if r["short"]:
            print(f"cut short? NEW may not be a whole pull: {r['short']}. Do not take the dropped rows for deleted until you know")
        if r["one_number"]:
            print(f"keys: {len(r['dropped']):,} dropped; {one_number_says(r['one_number'])}")
        for f in r["fields"]:
            if r["appeared"][f] or r["gone"][f] or r["moved"][f]:
                print(f"  {f}: appeared {r['appeared'][f]}  gone {r['gone'][f]}  changed {r['moved'][f]}")
        for c in r["changed"][: a.show]:
            print(f"  ~ {c['key']}: " + "; ".join(f"{k} {v[0]!r} -> {v[1]!r}" for k, v in c["fields"].items()))
        if thin:
            print(f"thin: fewer than {a.min_rows} rows on one side; counts are not a trend")
    return 1 if n_change else 0


def cmd_same(a) -> int:
    listed = lambda text: [c.strip() for c in text.split(",") if c.strip()]
    if not 0 <= a.tol < 1:
        raise ValueError("--tol is a fraction, 0 or more and under 1")
    if not listed(a.key):
        raise ValueError("--key names no column")
    r = same_result(load(a.old), load(a.new), listed(a.key), listed(a.fields) if a.fields else None, a.tol)
    if a.json:
        r["examples"] = r["examples"][:a.show]
        print(json.dumps(r, indent=2, default=str))
        return 0 if r["same"] else 1
    few = f"few: with {r['old_rows']} rows a wrong filter or window may not show. Run both on the whole input" if r["old_rows"] < 30 else ""
    if r["same"]:
        print(f"same result: {r['old_rows']:,} rows and {r['compared']} columns agree by {','.join(a.key.split(','))}"
              + (f"; numbers differ by {r['rounding']:.1g} of their size at most" if r["rounding"] else "") + ". The order of the rows was not compared")
        for c, z in r["near_zero"].items():
            print(f"  {c}: {z['values']:,} small values lie up to {z['largest_step']:.2g} apart, such as {z['example'][0]} and {z['example'][1]}. Beside the largest one ({z['of']:.2g}) that is rounding if they are sums that cancel out, and a finding if not")
        print(few, end="\n" if few else "")
        return 0
    if not r["old_rows"] and not r["new_rows"]:
        print("both results are empty: that proves nothing")
        return 1
    print(f"not the same: OLD {r['old_rows']:,} rows, NEW {r['new_rows']:,}, {r['rows_that_differ']:,} rows with the same key hold other values")
    such = lambda keys: ", such as " + "; ".join(",".join(k) or "(blank)" for k in keys[:3])
    for keys, text in ((r["missing"], "rows missing from NEW"), (r["extra"], "rows only in NEW"), ([k for k, _ in r["repeated"]], "keys that NEW holds more than once (a join with several partners?)")):
        if keys:
            print(f"  {text}: {len(keys):,}{such(keys)}")
    for side, cols in (("OLD", r["only_old"]), ("NEW", r["only_new"])):
        if cols:
            print(f"  columns only in {side}: {', '.join(map(str, cols))}")
    for c, d in r["columns"].items():
        parts = [f"{d['differ']:,} differ" + (f", by up to {100 * d['largest_gap']:.2g}% of the value" if d["largest_gap"] else "") if d["differ"] else "",
                 f"{d['blank_in_new']:,} blank in NEW only" if d["blank_in_new"] else "", f"{d['blank_in_old']:,} blank in OLD only" if d["blank_in_old"] else ""]
        print(f"  {'(cells past the last column)' if c is None else c}: " + "; ".join(filter(None, parts)))
    for e in r["examples"][:a.show]:
        print(f"  ~ {','.join(e['key']) or '(blank)'}: " + "; ".join(f"{k} {v[0]!r} -> {v[1]!r}" for k, v in e["fields"].items()))
    print("which slip leaves which trace: DW about same")
    return 1


def tally_group(v, per: str | None, day_first: bool = False) -> str:
    """The group a value falls in; with PER, dates of any spelling (2026-03, 20260309, 3/9/2026 10:15) fall in their period."""
    if per and not is_null(v):
        s = str(v).strip()
        d = to_day(s, day_first)
        if d and per in ("day", "week"):
            return date.fromordinal(period_start(period_of(d.toordinal(), per), per)).isoformat()
        try:
            if d or per not in ("day", "week"):
                return _period(d.isoformat() if d else s, per)
        except ValueError:
            pass
    return str(v).strip() if e_code(v) else one_spelling(norm(v))


def tally_side(rows: list[dict], by: list[str], sums: list[str], count: str | None, per: str | None, side: str) -> tuple[dict, Counter, list[tuple], list[bool]]:
    cols = dict.fromkeys(c for r in rows for c in r)
    if rows and (lost := [c for c in [*by, *sums, *([count] if count else [])] if c not in cols]):
        raise ValueError(f"{', '.join(lost)} not in the columns of {side}: {', '.join(map(str, cols))}")
    first = {c: day_first_in(r.get(c) for r in rows) for c in by} if per else {}
    groups, left = {}, Counter()
    tails = [[str(r.get(c)).strip().partition(".")[2] for r in rows if num(r.get(c)) is not None and "e" not in str(r.get(c)).lower()] for c in sums]
    places = [(max((len(t.rstrip("0")) for t in ts), default=0), max((len(t) for t in ts if t != "0"), default=0)) for ts in tails]   # used, and written: totals that all end in .00 are not rounded to whole numbers
    written = [p[0] <= 6 and not any("e" in str(r.get(c)).lower() for r in rows if num(r.get(c)) is not None) for c, p in zip(sums, places)]   # decimals, not what a float type left
    for r in rows:
        g = groups.setdefault(tuple(tally_group(r.get(c), per, first.get(c, False)) for c in by), {"rows": 0, "sums": [[] for _ in sums]})
        n = num(r.get(count)) if count else 1
        if n is None:
            left[count] += 1
        g["rows"] += n or 0
        for i, c in enumerate(sums):
            v = num(r.get(c))
            if v is None or not math.isfinite(v):
                left[c] += 1
                continue
            g["sums"][i].append(v)
    return groups, left, places, written


# harvestwright: books deciphering-data-architectures-james-serra (Serra, ch. 5 and 15) and dataengineeringbestpractices (Schiller and Larochelle, ch. 4 and 15): the same sums on both sides of a step - 2026-12-31
def tally(a_rows: list[dict], b_rows: list[dict], by: list[tuple], sums: list[tuple] = (), counts: tuple = (None, None), per: str | None = None, limit: float = 0.0) -> dict:
    """Rows and sums per group in two files that need not share a row: a table and what was built from it, or two pulls.
    A column is a pair, its name in A and in B. A sum may differ by what the rounding of the coarser file explains."""
    A, left_a, pa, wa = tally_side(a_rows, [x for x, _ in by], [x for x, _ in sums], counts[0], per, "A")
    B, left_b, pb, wb = tally_side(b_rows, [y for _, y in by], [y for _, y in sums], counts[1], per, "B")
    ca, cb = ({c for r in rows for c in r} for rows in (a_rows, b_rows))
    pulls = ca == cb
    if pulls and sums and ca <= {c for pair in [*by, *sums] for c in pair}:   # a summary that kept the names of its source: one line per group there, many here
        per_a, per_b = (len(rows) / max(len(G), 1) for rows, G in ((a_rows, A), (b_rows, B)))
        pulls = not (min(per_a, per_b) == 1 and max(per_a, per_b) >= 1.5)
    skip_rows = bool(sums) and not pulls and counts == (None, None)      # a summary has fewer lines by design; two pulls have the same columns
    names = ([] if skip_rows else ["rows"]) + [x if x == y else f"{x}={y}" for x, y in sums]
    res = {"groups": len(A.keys() | B.keys()), "only_a": [list(k) for k in A if k not in B], "only_b": [list(k) for k in B if k not in A], "measures": {},
           "rows_compared": not skip_rows, "left_out": {"A": dict(left_a), "B": dict(left_b)}, "differ": [], "under_limit": 0, "newest": None}
    if A and per and pulls:                                              # the date column among those of --by: region,day has it second
        shape = {"year": r"\d{4}", "quarter": r"\d{4}-Q\d", "month": r"\d{4}-\d\d"}.get(per, r"\d{4}-\d\d-\d\d")
        when = next((i for i in range(len(by)) if any(k[i] for k in A) and all(re.fullmatch(shape, k[i]) for k in A if k[i])), None)
        res["newest"], res["when"] = (None, None) if when is None else (max(k[when] for k in A), when)
    moved, little = {}, set()
    for m, name in enumerate(names):
        i = m - (not skip_rows)
        val = (lambda g: float(g["rows"])) if i < 0 else (lambda g: math.fsum(g["sums"][i]))
        ta, tb = (math.fsum(val(g) for g in G.values()) for G in (A, B))
        ratios = []
        for k in A.keys() | B.keys():
            x, y = (val(G[k]) if k in G else 0.0 for G in (A, B))
            slack = 0.0                                                  # half a unit of the last place for each number of a rounded summary, or of the pull with fewer places
            if i >= 0 and (pa[i][1] < pb[i][0] or pb[i][1] < pa[i][0]):
                G, p, small = (A, pa[i][1], len(a_rows) < len(b_rows)) if pa[i][1] < pb[i][0] else (B, pb[i][1], len(b_rows) < len(a_rows))
                slack = 0.5 * 10.0 ** -p * len(G[k]["sums"][i]) if k in G and (pulls or small) else 0.0
            if x and y:
                ratios.append(y / x)
            whole = x.is_integer() and y.is_integer() and slack == 0
            parts = math.fsum(abs(v) for G in (A, B) if k in G for v in G[k]["sums"][i]) if i >= 0 and not whole else 0.0   # large parts that cancel out leave noise
            noise = 0.0 if whole else 1e-15 * parts if i >= 0 and wa[i] and wb[i] else 1e-9 * max(abs(x), abs(y)) + 1e-12 * parts   # a cent counts in ten million too
            if abs(x - y) <= noise + slack * (1 + 1e-9):
                continue
            if k in A and k in B and x and abs(y / x - 1) < limit:
                little.add(k)
                continue
            moved.setdefault(k, {})[name] = [x, y]
        ratios.sort()
        same = ratios[0] if len(ratios) >= 3 and ratios[-1] and abs(ratios[0] / ratios[-1] - 1) < 1e-6 and abs(ratios[0] - 1) > 1e-6 else None
        res["measures"][name] = {"a": ta, "b": tb, "one_ratio": same}
    size = {n: max(abs(v["a"]), abs(v["b"]), 1e-300) for n, v in res["measures"].items()}
    res["both"], res["under_limit"] = len(A.keys() & B.keys()), len(little - moved.keys())
    res["differ"] = sorted(({"group": list(k), **v} for k, v in moved.items() if k in A and k in B), key=lambda d: -max(abs(d[n][0] - d[n][1]) / size[n] for n in names if n in d))
    res["alone"] = {s: {n: math.fsum(v[n][w] for k, v in moved.items() if n in v and k not in other) for n in names} for s, w, other in (("A", 0, B), ("B", 1, A))}
    res["agree"] = bool(A) and bool(B) and not (moved or res["only_a"] or res["only_b"])
    return res


def cmd_tally(a) -> int:
    pairs = lambda text: [(x.strip(), (y or x).strip()) for x, _, y in (p.partition("=") for p in (text or "").split(",")) if x.strip()]
    by, sums, count = pairs(a.by), pairs(a.sum), pairs(a.count)
    if not by or len(count) > 1:
        raise ValueError("--by needs a column, --count takes one")
    if not 0 <= a.limit < 1 or a.show < 1:
        raise ValueError("--limit is a fraction, 0 or more and under 1; --show 1 or more")
    ca, cb = count[0] if count else (None, None)
    A, B = load(a.a), load(a.b)
    if count and "=" not in a.count:                                      # the count usually stands in the summary only
        ca, cb = (c if any(c in r for r in rows) else None for c, rows in ((ca, A), (cb, B)))
        if ca is None and cb is None:
            raise ValueError(f"--count {a.count}: no such column in A or B")
    r = tally(A, B, by, sums, (ca, cb), a.per, a.limit)
    if a.json:
        print(json.dumps(r, indent=2))
        return 0 if r["agree"] else 1
    f = lambda x: f"{x:,.10g}" if abs(x) < 1e9 else f"{x:,.2f}".removesuffix(".00")
    gap = lambda x, y: f"{f(x)} -> {f(y)}" + (f" ({y / x - 1:+.2%})" if x and y else "")
    what = a.per or ",".join(x for x, _ in by)
    for n, m in r["measures"].items():
        print(f"{n}: {gap(m['a'], m['b']) if m['a'] != m['b'] else f(m['a']) + ' on both sides'}"
              + (f". B is {m['one_ratio']:.6g} times A in every {what}: another unit or sign?" if m["one_ratio"] else ""))
    if not r["rows_compared"]:
        print("  one file looks like a summary of the other, so their rows were not counted against each other: name a column of B with counts in --count")
    for side, left in r["left_out"].items():
        for c, k in left.items():
            print(f"  {side}: {k:,} rows without a number in {c}, left out of its sum")
    if r["agree"]:
        print(f"every {what} agrees ({r['groups']:,})" + (f"; {r['under_limit']:,} moved by less than {a.limit:.3g}" if r["under_limit"] else ""))
        return 0
    lab = lambda k: ",".join(k) if any(k) else "(blank)"
    if not r["both"]:
        print(f"no {what} stands in both files: A has {', '.join(map(lab, r['only_a'][:3])) or 'none'}; B has {', '.join(map(lab, r['only_b'][:3])) or 'none'}")
        return 1
    for s in "AB":
        if ks := sorted(r[f"only_{s.lower()}"]):
            print(f"only in {s}: {len(ks):,} ({lab(ks[0])}" + (f" to {lab(ks[-1])}" if len(ks) > 1 else "") + "), " + ", ".join(f"{n} {f(v)}" for n, v in r["alone"][s].items()))
    print(f"{len(r['differ']):,} of {r['both']:,} in both files differ" + (", the largest first" if r["differ"] else "") + (f"; {r['under_limit']:,} more moved by less than {a.limit:.3g}" if r["under_limit"] else ""))
    for d in r["differ"][:a.show]:
        k = tuple(d["group"])
        note = "  (the newest of A: still filling?)" if r["newest"] and k[r["when"]] == r["newest"] else ""
        print(f"  {lab(k)}: " + "; ".join(f"{n} {gap(*d[n])}" for n in r["measures"] if n in d) + note)
    if len(r["differ"]) > a.show:
        print(f"  ... {len(r['differ']) - a.show:,} more (--show)")
    return 1


def cmd_profile(a) -> int:
    rows = load(a.file)
    p = profile(rows, a.min_rows)
    if a.schema_out:
        Path(a.schema_out).write_text(json.dumps(make_schema(rows, a.min_rows), indent=2), encoding="utf-8")
        print(f"draft schema written to {a.schema_out}", file=sys.stderr)
    p["totals"] = [f for f in total_rows(rows)["found"] if f["kind"] != "unproved"] if 2 < len(rows) <= 100_000 else []
    if a.json:
        print(json.dumps(p, indent=2, default=str))
        return 0
    print(f"{p['rows']} rows (thin below {a.min_rows} non-null values)")
    for c, i in p["columns"].items():
        extra = f" min {i['min']} max {i['max']}" if "min" in i else ""
        if "median" in i:
            extra += f" median {i['median']:g}"
        print(f"  {c}: {i['type']} nulls {i['nulls']} distinct {i['distinct']}{extra} [{i['status']}]")
        for w in i["warnings"]:
            print(f"    warn {w}")
    if p["totals"]:
        t = p["totals"]
        print(f"  warn a SUM counts things twice: {'; '.join(f['column'] + ' = ' + (f['level'] or '(blank)') for f in t[:3])}{' ...' if len(t) > 3 else ''} hold{'s' if len(t) == 1 else ''} the sum of other rows (dw.py totals)")
    if p.get("wide"):
        print(f"  warn wide table: {len(p['wide'])} columns hold values in their names ({', '.join(p['wide'][:5])}"
              f"{', ...' if len(p['wide']) > 5 else ''}); melt them to long rows (id, period, value) before grouping,"
              " diffing or modelling")
    return 0


def cmd_check(a) -> int:
    schema = json.loads(Path(a.schema).read_text(encoding="utf-8"))
    key = [k.strip() for k in a.key.split(",")] if a.key else None
    r = check(load(a.file), schema, a.min_rows, key, a.show)
    if a.json:
        print(json.dumps(r, indent=2))
    else:
        print(f"{r['rows']} rows: {r['passed']} columns pass, " + (f"{r['rules_passed']} rules between columns pass, " if r.get("rules_passed") else "") + f"{len(r['failed'])} rule failures, "
              f"{len(r['thin'])} thin (below {a.min_rows} non-null)")
        for f in r["failed"]:
            print(f"  FAIL {f['rule'] if f['column'] == '(rows)' else f['column'] + '.' + f['rule']}: {f['count']} rows, e.g. {', '.join(f['sample'])}")
        for c in r["thin"]:
            print(f"  thin {c}")
        for w in r["warnings"]:
            print(f"  warn {w}")
    return 1 if r["failed"] else 0


LEVELS = {"major": 3, "minor": 2, "patch": 1}


# harvestwright: book designing-data-intensive-applications-2nd (Kleppmann and Riccomini, ch. 5): a change has two directions, new code on old data and old code on new data
def schema_diff(old: dict, new: dict, side: str | None = None) -> dict:
    """Each change with whom it breaks: `files` that kept to OLD can fail NEW, `readers` written for OLD can meet what it ruled out.
    With a side, major means that this side breaks."""
    ch = []

    def add(level, where, what, *breaks):
        if side:
            level = "major" if breaks and side in breaks + ("both",) else "patch" if level == "patch" else "minor"
        ch.append({"level": level, "where": where, "change": what, "breaks": list(breaks)})

    def bound(where, k, a, b, tighter):
        if a == b:
            return
        what = f"{k} {a} -> {b}"
        if a is not None and b is not None and isinstance(a, str) + isinstance(b, str):   # "9" -> "10" is a number that grows, a day stays text
            na, nb = num(a), num(b)
            if na is not None and nb is not None:
                a, b = na, nb
            elif not (isinstance(a, str) and isinstance(b, str)):
                add("major", where, f"{what} (a number against text, cannot tell which way)", "files", "readers")
                return
        if b is None:
            add("minor", where, f"{k} {a} removed", "readers")
        elif a is None or tighter(a, b):
            add("major", where, what, "files")
        elif tighter(b, a):
            add("minor", where, what, "readers")
    for h in HEADER + ("tags",):
        if h != "version" and old.get(h) != new.get(h):
            add("patch", "(header)", f"{h} changed")
    oc, nc = old.get("columns", {}), new.get("columns", {})
    for c in oc:
        if c not in nc:
            add("major", c, "column removed", *(["readers"] if oc[c].get("required") is not False else []))
    for c in nc:
        if c not in oc:
            add("minor", c, "column added", *(["files"] if nc[c].get("required") is not False else []))
    for c in oc:
        if c not in nc:
            continue
        a, b = oc[c], nc[c]
        if a.get("type") != b.get("type"):
            add("major", c, f"type {a.get('type')} -> {b.get('type')}", *(["files"] if b.get("type") not in (None, "text") and a.get("type") != "number" else []),
                *(["readers"] if a.get("type") not in (None, "text") else []))   # text, or no type at all, rules nothing out; a number can stand where a day did, as 2026
        if a.get("nullable") is not False and b.get("nullable") is False:
            add("major", c, "nullable turned off", "files")
        elif a.get("nullable") is False and b.get("nullable") is not False:
            add("minor", c, "nullable turned on", "readers")
        if a.get("required") is False and b.get("required") is not False:
            add("major", c, "required turned on", "files")
        elif a.get("required") is not False and b.get("required") is False:
            add("minor", c, "required turned off", "readers")
        if bool(a.get("unique")) != bool(b.get("unique")):
            add("minor", c, "unique " + ("added" if b.get("unique") else "removed"), "files" if b.get("unique") else "readers")
        bound(c, "min", a.get("min"), b.get("min"), lambda x, y: y > x)
        bound(c, "max", a.get("max"), b.get("max"), lambda x, y: y < x)
        bound(c, "max_null_share", a.get("max_null_share"), b.get("max_null_share"), lambda x, y: y < x)
        if "pattern" in a and "pattern" in b:
            bound(c, "max_invalid_share", a.get("max_invalid_share") or 0.0, b.get("max_invalid_share") or 0.0,
                  lambda x, y: y < x)
        al, bl = a.get("allowed"), b.get("allowed")
        if al != bl:
            if bl is None:
                add("minor", c, "allowed set removed", "readers")
            elif al is None:
                add("major", c, "allowed set added", "files")
            else:
                gone = sorted({norm(v) for v in al} - {norm(v) for v in bl})
                more = sorted({norm(v) for v in bl} - {norm(v) for v in al})
                if gone:
                    add("major", c, f"allowed narrowed, dropped {', '.join(gone)}", "files")
                if more:
                    add("minor", c, f"allowed widened, added {', '.join(more)}", "readers")
        if a.get("pattern") != b.get("pattern"):
            if a.get("pattern") is None:
                add("minor", c, "pattern added", "files")
            elif b.get("pattern") is None:
                add("minor", c, "pattern removed", "readers")
            else:
                add("major", c, "pattern changed (cannot prove it is wider)", "files", "readers")
        for k in ("description", "tags"):
            if a.get(k) != b.get(k):
                add("patch", c, f"{k} changed")
    ow, nw = old.get("rows") or [], new.get("rows") or []
    for t in ow:
        if t not in nw:
            add("minor", "(rows)", f"rule {t!r} removed", "readers")
    for t in nw:
        if t not in ow:
            add("major", "(rows)", f"rule {t!r} added", "files")
    od, nd = old.get("dataset") or {}, new.get("dataset") or {}
    bound("(dataset)", "min_rows", od.get("min_rows"), nd.get("min_rows"), lambda x, y: y > x)
    of, nf = od.get("fresh") or {}, nd.get("fresh") or {}
    if of and nf and of.get("column") != nf.get("column"):
        add("major", "(dataset)", f"fresh column {of.get('column')} -> {nf.get('column')}", "files", "readers")
    bound("(dataset)", "fresh.max_age_days", of.get("max_age_days"), nf.get("max_age_days"), lambda x, y: y < x)
    level = max((LEVELS[x["level"]] for x in ch), default=0)
    bump = {3: "major", 2: "minor", 1: "patch", 0: "none"}[level]
    out = {"changes": ch, "bump": bump, "old_version": old.get("version"), "new_version": new.get("version")}
    m = re.fullmatch(r"v?(\d+)\.(\d+)\.(\d+)", str(old.get("version") or ""))
    if m and level:
        x, y, z = map(int, m.groups())
        out["suggested"] = {3: f"{x + 1}.0.0", 2: f"{x}.{y + 1}.0", 1: f"{x}.{y}.{z + 1}"}[level]
    return out


def cmd_schema_diff(a) -> int:
    def read(path):
        d = json.loads(Path(path).read_text(encoding="utf-8-sig"))
        if not isinstance(d, dict) or not isinstance(d.get("columns", {}), dict):
            raise ValueError(f"{path}: expected a schema object with a columns map")
        odd = [c for c, rule in d.get("columns", {}).items() if not isinstance(rule, dict)]
        if odd:
            raise ValueError(f"{path}: the rules of a column are an object, as in {{\"type\": \"number\"}}; not so: {', '.join(odd)}")
        odd = [f"{c}.allowed" for c, rule in d.get("columns", {}).items() if not isinstance(rule.get("allowed"), (list, type(None)))]
        odd += [f"{c}.{k}" for c, rule in d.get("columns", {}).items() for k in ("min", "max", "max_null_share", "max_invalid_share") if isinstance(rule.get(k), (list, dict))]
        ds = d.get("dataset") or {}
        odd += ["rows"] if not isinstance(d.get("rows") or [], list) else []
        odd += ["dataset"] if not isinstance(ds, dict) else ["dataset.fresh"] if not isinstance(ds.get("fresh") or {}, dict) else []
        if odd:
            raise ValueError(f"{path}: wrong kind of value (allowed and rows are lists, dataset and fresh objects, a limit one value): {', '.join(odd)}")
        return d
    r = schema_diff(read(a.old), read(a.new), a.side)
    if a.json:
        print(json.dumps(r, indent=2))
    else:
        for x in sorted(r["changes"], key=lambda x: -LEVELS[x["level"]]):
            print(f"  {x['level']:5} {x['where']}: {x['change']}")
        line = f"bump: {r['bump']}"
        if r.get("suggested"):
            line += f" ({r['old_version']} -> {r['suggested']})"
            if r.get("new_version") and str(r["new_version"]).lstrip("v") != r["suggested"]:
                line += f"; NEW says {r['new_version']}"
        print(f"{len(r['changes'])} change(s); {line}" + (f", judged for {a.side}" if a.side else ""))
        for who, what in (("files", "files that kept to OLD can fail NEW"), ("readers", "programs written for OLD can meet something it ruled out")):
            hit = list(dict.fromkeys(x["where"] for x in r["changes"] if who in x["breaks"]))
            if hit:
                print(f"{what}: {', '.join(hit)}")
    return 1 if r["bump"] == "major" else 0


def sign_test_p(above: int, below: int) -> float:
    """Exact two-sided binomial sign test, ties dropped."""
    n = above + below
    if n == 0:
        return 1.0
    k = min(above, below)
    tail = sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n
    return min(1.0, 2 * tail)


def bh_adjust(ps: list[float]) -> list[float]:
    """Benjamini-Hochberg adjusted p-values, same order as the input."""
    m = len(ps)
    order = sorted(range(m), key=lambda i: ps[i])
    adj = [1.0] * m
    best = 1.0
    for rank in range(m, 0, -1):
        i = order[rank - 1]
        best = min(best, ps[i] * m / rank)
        adj[i] = best
    return adj


def groups(rows: list[dict], group: str, value: str, min_rows: int = 30, fdr: float = 0.10,
           boot: int = 1000, seed: int = 0) -> dict:
    by: dict[str, list[float]] = {}
    skipped = {"empty_group": 0, "non_numeric": 0}
    for r in rows:
        v = num(r.get(value))
        if is_null(r.get(group)):
            skipped["empty_group"] += 1
            continue
        if v is None:
            skipped["non_numeric"] += 1
            continue
        by.setdefault(str(r[group]).strip(), []).append(v)
    allv = [v for vs in by.values() for v in vs]
    if not allv:
        raise ValueError(f"no numeric values in column {value!r}")
    overall = statistics.median(allv)
    rng = random.Random(seed)
    out, tested = [], []
    for g, vs in sorted(by.items()):
        med = statistics.median(vs)
        row = {"group": g, "rows": len(vs), "median": med,
               "ratio": (med / overall) if overall else None}
        if len(vs) < min_rows:
            row["status"] = "thin"
        else:
            meds = [statistics.median(rng.choices(vs, k=len(vs))) for _ in range(boot)]
            row["se"] = statistics.pstdev(meds)
            row["p"] = sign_test_p(sum(v > overall for v in vs), sum(v < overall for v in vs))
            tested.append(row)
        out.append(row)
    for row, q in zip(tested, bh_adjust([r["p"] for r in tested])):
        row["q"] = q
        row["status"] = "flagged" if q <= fdr else "ok"
    return {"rows": len(allv), "overall_median": overall, "groups": out, "tested": len(tested),
            "thin": sum(r["status"] == "thin" for r in out),
            "flagged": [r["group"] for r in out if r["status"] == "flagged"],
            "chance_hits_at_05": round(0.05 * len(tested), 1), "fdr": fdr, "skipped": skipped}


def cmd_groups(a) -> int:
    r = groups(load(a.file), a.group, a.value, a.min_rows, a.fdr, a.boot, a.seed)
    if a.json:
        print(json.dumps(r, indent=2))
    else:
        print(f"{r['rows']} rows, overall median {r['overall_median']:g}; {r['tested']} groups tested, "
              f"{r['thin']} thin (below {a.min_rows} rows, not tested)")
        sk = r["skipped"]
        if sk["empty_group"] or sk["non_numeric"]:
            print(f"skipped {sk['non_numeric']} rows with a non-numeric value and {sk['empty_group']} with an empty group")
        print(f"at p<0.05 uncorrected, about {r['chance_hits_at_05']} groups would pass by chance; "
              f"flagged below use a false discovery rate of {a.fdr:g}")
        for g in r["groups"]:
            if g["status"] == "thin":
                print(f"  {g['group']}: n {g['rows']} median {g['median']:g} [thin]")
            else:
                print(f"  {g['group']}: n {g['rows']} median {g['median']:g} ratio {g['ratio']:.3f} "
                      f"se {g['se']:.3g} p {g['p']:.3g} q {g['q']:.3g} [{g['status']}]")
    return 1 if r["flagged"] else 0


# harvestwright: jpr-spatial-level https://doi.org/10.1080/09599916.2023.2206823 method only (closed paper, abstract read), 2026-12-22
LEVEL_KS = (0.5, 1, 2, 3, 5, 8, 12, 20, 30, 50, 100)


def level(rows: list[dict], value: str, levels: list[str], key: list[str] | None = None, relative: bool = False,
          min_rows: int = 30, seed: int = 0, folds: int = 5) -> dict:
    """Held-out error of a row's group median at each level of a hierarchy (broad to fine), and of a blend of all levels."""
    cols = {c for r in rows for c in r}
    gone = [c for c in [value, *levels, *(key or [])] if c not in cols]
    if gone:
        raise ValueError(f"no column {', '.join(map(repr, gone))}" if rows else "no rows")
    if len(set(levels)) < len(levels) or value in levels or not levels:
        raise ValueError("--levels needs different columns, broad to fine, without the value column")
    if min_rows < 1:
        raise ValueError("--min-rows must be at least 1")
    data, warn, blank, below = [], [], 0, 0
    for i, r in enumerate(rows):
        v = num(r.get(value))
        if v is None or not math.isfinite(v):
            continue
        if relative and v <= 0:
            below += 1
            continue
        path = []
        for c in levels:  # a level counts within its parent, so one name under two parents is two groups
            if is_null(r.get(c)) or is_null(str(r[c])):  # a JSON NaN is empty too
                blank += 1
                break
            path.append(str(r[c]).strip())
        k = "\x1f".join(key_of(r, key or []))
        data.append((i, tuple(path), math.log(v) if relative else v, k if k.strip("\x1f") else f"\x1frow {i}"))
    if below:
        raise ValueError(f"{below} values of {value!r} are 0 or below: filter them out (a sale of 0 is not a price) or drop --relative")
    n = len(data)
    if n < 30:
        raise ValueError(f"{n} rows with a number in {value!r}: too few to compare levels (30 or more)")
    if len({y for _, _, y, _ in data}) == 1:
        raise ValueError(f"every value of {value!r} is the same")
    fold = [int(split_bucket(k, str(seed)) * folds) for *_, k in data]
    if len(set(fold)) < folds:
        raise ValueError(f"--key {','.join(key or [])} has too few different values to hold rows out")
    if n < len(rows):
        warn.append(f"{len(rows) - n} rows without a number in {value!r} left out")
    if blank:
        warn.append(f"{blank} rows have an empty level: they use the levels above it")
    if key and (lone := sum(k.startswith("\x1frow ") for *_, k in data)):
        warn.append(f"{lone} rows have an empty {','.join(key)}: each counts as a unit of its own")
    if long := sum(None in r for r in rows):
        warn.append(f"{long} rows have more cells than the header: an unquoted comma may have shifted their columns "
                    "(--out leaves the extra cells off)")
    alone = [rows[i] for i, *_, k in data if k.startswith("\x1frow ")]  # rows no key holds together
    if alone:
        reps = len(alone) - len({repr(sorted(map(str, r.items()))) for r in alone})
        if reps:
            warn.append(f"{reps} rows repeat another row exactly: if they are one record twice, the finest level looks "
                        "better than it is; dedupe first or give --key")
    paths = [len({p[:d] for _, p, _, _ in data if len(p) >= d}) for d in range(len(levels) + 1)]
    for d, c in enumerate(levels, 1):
        names = {p[d - 1] for _, p, _, _ in data if len(p) >= d}
        above: dict[str, set] = {}
        for _, p, _, _ in data:
            if d > 1 and len(p) >= d:
                above.setdefault(p[d - 1], set()).add(p[:d - 1])
        if many := sum(len(x) > 1 for x in above.values()):
            up = len({p[d - 2] for _, p, _, _ in data if len(p) >= d})
            warn.append(f"{many} of {len(names)} {c!r} names occur under more than one {levels[d - 2]!r} and count as different "
                        "groups there: right for local names (district 1 of each city), wrong if they are one thing"
                        + (f"; {c!r} has fewer names than {levels[d - 2]!r}, so is the order broad to fine?" if len(names) < up else ""))
        if d > 1 and paths[d] <= paths[d - 1]:
            warn.append(f"{c!r} adds no groups below {levels[d - 2]!r}: is the order broad to fine?")
        if len({" ".join(norm(x).split()).casefold() for x in names}) < len(names):
            warn.append(f"{c!r} has names that differ only by case, spaces or how a number is written (7, 07, 7.0): "
                        "they count as different groups; see normalize")
    D = len(levels)
    err = {("level", d): [0.0] * n for d in range(D + 1)} | {("min", 0): [0.0] * n} | {("k", k): [0.0] * n for k in LEVEL_KS}
    blend, reach, chains = {k: [0.0] * n for k in LEVEL_KS}, [0] * (D + 1), [()] * n
    for z in range(folds):
        by: dict[tuple, list[float]] = {}
        for (_, p, y, _), f in zip(data, fold):
            if f != z:
                for d in range(len(p) + 1):
                    by.setdefault(p[:d], []).append(y)
        med = {g: (statistics.median(ys), len(ys)) for g, ys in by.items()}
        for j, (_, p, y, _) in enumerate(data):
            if fold[j] != z:
                continue
            chain = [med[p[:d]] for d in range(len(p) + 1) if p[:d] in med]
            chains[j] = chain
            for d in range(D + 1):
                reach[d] += d < len(chain)
                err["level", d][j] = abs(y - chain[min(d, len(chain) - 1)][0])
            err["min", 0][j] = abs(y - next((m for m, c in reversed(chain) if c >= min_rows), chain[0][0]))
            for k in LEVEL_KS:
                e = chain[0][0]
                for m, c in chain[1:]:
                    e += (m - e) * c / (c + k)
                blend[k][j], err["k", k][j] = e, abs(y - e)
    tot = {m: sum(e) for m, e in err.items()}
    if not all(map(math.isfinite, tot.values())):
        raise ValueError(f"values of {value!r} are too large to add up")
    # each fold is scored with the k the other folds chose, so choosing k does not flatter the blend
    part = {k: [sum(e for e, f in zip(err["k", k], fold) if f == z) for z in range(folds)] for k in LEVEL_KS}
    pick = [min(LEVEL_KS, key=lambda k: tot["k", k] - part[k][z]) for z in range(folds)]
    honest = [err["k", pick[f]][j] for j, f in enumerate(fold)]
    k = min(LEVEL_KS, key=lambda k: tot["k", k])
    clus = next((d for d in range(1, D + 1) if paths[d] >= 20), D)

    def gain(a, b):  # mean of a - b and its standard error, rows of one area counted together
        g, m = {}, sum(x - y for x, y in zip(a, b)) / n
        for (_, p, _, _), x, y in zip(data, a, b):
            g[p[:clus]] = g.get(p[:clus], 0.0) + x - y - m
        return {"gain": m, "se": math.sqrt(sum(x * x for x in g.values()) * len(g) / max(1, len(g) - 1)) / n}

    low = min(range(D + 1), key=lambda d: (tot["level", d], d))
    # the broadest level that misses at most 2% more than the lowest, by no more than one standard error. The error alone
    # is not enough: when a few groups carry the whole gain it is as large as the gain, however clear the case
    near = [d for d in range(D + 1) if d == low or (g := gain(err["level", d], err["level", low]))["gain"] <= g["se"]]
    best = next(d for d in near if tot["level", d] <= 1.02 * tot["level", low])
    if near[0] < best:
        warn.append(f"a few groups carry the lead of {levels[best - 1]!r} over {['overall', *levels][near[0]]!r} "
                    f"({paths[best]} groups): true of these rows, weak evidence for new groups")
    for d in range(1, D + 1):
        if not reach[d] and paths[d]:
            warn.append(f"no row has another row in its {levels[d - 1]!r} once its own fold is held out: that level is not tested")
    worst = sorted(err["level", best], reverse=True)[:max(1, n // 100)]
    if sum(worst) > 0.25 * tot["level", best]:
        warn.append(f"the {len(worst)} largest misses make up {sum(worst) / tot['level', best]:.0%} of the total: look for typing "
                    "errors in those values" + ("" if relative else ", or use --relative if they are prices or durations"))
    own = [c[D][1] if len(c) > D else 0 for c in chains]
    bands = []
    for lo, hi in ((0, 0), (1, 2), (3, 9), (10, 29), (30, None)):
        js = [j for j in range(n) if own[j] >= lo and (hi is None or own[j] <= hi)]
        if js:
            bands.append({"own_rows": f"{lo}+" if hi is None else str(lo) if lo == hi else f"{lo}-{hi}", "rows": len(js),
                          **{name: sum(e[j] for j in js) / len(js) for name, e in
                             (("parent", err["level", D - 1]), ("finest", err["level", D]), ("blend", honest))}})
    vs_level, vs_min = gain(err["level", best], honest), gain(err["min", 0], honest)
    if 0.02 * tot["level", best] / n < vs_level["gain"] <= 2 * vs_level["se"]:
        warn.append(f"the blend missed by {vs_level['gain'] * n / tot['level', best]:.0%} less than the advised level, "
                    "but within two standard errors: not advised, not ruled out")
    use = "blend" if vs_level["gain"] > 2 * vs_level["se"] else (levels[best - 1] if best else "overall")
    names = ["overall", *levels]

    def expect(j):  # what the advice in use gives for a row, from rows outside its fold: value, level, rows behind it
        d = len(chains[j]) - 1 if use == "blend" else min(best, len(chains[j]) - 1)
        e = blend[k][j] if use == "blend" else chains[j][d][0]
        return {"expected": repr(math.exp(e) if relative else e), "expected_from": "blend" if use == "blend" else names[d],
                "expected_rows": chains[j][d][1]}
    return {"rows": n, "relative": relative, "use": use, "k": k, "best_level": names[best], "min_rows": min_rows,
            "levels": [{"level": names[d], "groups": paths[d], "reached": reach[d] / n, "error": tot["level", d] / n}
                       for d in range(D + 1)],
            "min_rows_error": tot["min", 0] / n, "blend_error": sum(honest) / n,
            "blend_vs_best_level": vs_level, "blend_vs_min_rows": vs_min, "by_own_rows": bands, "warnings": warn,
            "expected": {i: expect(j) for j, (i, *_) in enumerate(data)}}


def cmd_level(a) -> int:
    rows = load(a.file)
    split_cols = lambda s: [c.strip() for c in s.split(",") if c.strip()]
    r = level(rows, a.value, split_cols(a.levels), split_cols(a.key or ""), a.relative, a.min_rows, a.seed)
    exp = r.pop("expected")
    if a.out:
        new = dict.fromkeys(("expected", "expected_from", "expected_rows"), "")
        if any(c in row for row in rows for c in new):
            raise ValueError(f"the file already has a column named {', '.join(new)}")
        if Path(a.out).exists() and Path(a.out).samefile(a.file):
            raise ValueError("--out is the input file: give another name")
        write_rows(a.out, [{**{c: v for c, v in row.items() if c is not None}, **exp.get(i, new)} for i, row in enumerate(rows)])
    if a.json:
        print(json.dumps(r, indent=2))
        return 0
    show = (lambda e: f"{math.expm1(e):.1%}") if a.relative else (lambda e: f"{e:.4g}")
    print(f"{r['rows']} rows, each predicted from the others (5 folds); average miss of the group median at each level:")
    for x in r["levels"]:
        print(f"  {x['level']}: {show(x['error'])}  ({x['groups']} groups, {x['reached']:.0%} of rows have one with other rows)")
    print(f"  finest level with {r['min_rows']}+ rows: {show(r['min_rows_error'])}")
    print(f"  blend of all levels: {show(r['blend_error'])}  (a group of n rows weighs n/(n+{r['k']:g}) against the levels above)")
    print("by rows in the finest group, miss of the level above / finest / blend:")
    for b in r["by_own_rows"]:
        print(f"  {b['own_rows']}: {show(b['parent'])} / {show(b['finest'])} / {show(b['blend'])}  ({b['rows']} rows)")
    g = r["blend_vs_best_level"]
    print(f"blend against {r['best_level']}: {g['gain']:+.4g} (standard error {g['se']:.2g}{', in logs' if a.relative else ''}); "
          f"use: {r['use']}")
    for w in r["warnings"]:
        print(f"! {w}")
    return 0


def chi2_sf(x: float, df: int) -> float:
    """Survival function of chi-square for small integer df (series for the regularized gamma)."""
    if x <= 0:
        return 1.0
    a, t = df / 2, x / 2
    term = total = 1 / a
    k = 0
    while term > 1e-12 * total and k < 1000:
        k += 1
        term *= t / (a + k)
        total += term
    return max(0.0, 1 - math.exp(-t + a * math.log(t) - math.lgamma(a)) * total)


def compare(rows: list[dict], group: str, value: str, ratio: list[float] | None = None,
            key: list[str] | None = None, stat: str = "mean", perm: int = 2000, boot: int = 2000,
            min_rows: int = 30, seed: int = 0) -> dict:
    by: dict[str, list[float]] = {}
    seen: dict[str, set] = {}
    for r in rows:
        if is_null(r.get(group)):
            continue
        g = str(r[group]).strip()
        if key:
            seen.setdefault(key_label(r, key), set()).add(g)
        v = num(r.get(value))
        by.setdefault(g, [])
        if v is not None:
            by[g].append(v)
    if len(by) != 2:
        raise ValueError(f"compare needs exactly two groups in {group!r}, found {len(by)}: {sorted(by)[:5]}")
    (ga, a), (gb, b) = sorted(by.items())
    counts = [sum(1 for r in rows if str(r.get(group, "")).strip() == g) for g in (ga, gb)]
    w = ratio or [1.0, 1.0]
    if len(w) != 2 or min(w) <= 0:
        raise ValueError("--ratio needs two positive parts, e.g. 50:50")
    if boot < 1 or perm < 0:
        raise ValueError("--boot must be at least 1 and --perm at least 0")
    exp = [sum(counts) * x / sum(w) for x in w]
    chi = sum((o - e) ** 2 / e for o, e in zip(counts, exp))
    srm_p = chi2_sf(chi, 1)
    f = statistics.median if stat == "median" else statistics.fmean
    res = {"groups": {ga: {"rows": counts[0], "values": len(a)}, gb: {"rows": counts[1], "values": len(b)}},
           "srm_p": srm_p, "srm": srm_p < 0.001,
           "keys_in_both": sum(len(v) > 1 for v in seen.values()) if key else None,
           "stat": stat}
    if not a or not b:
        raise ValueError(f"no numeric values in {value!r} for one group")
    res["thin"] = min(len(a), len(b)) < min_rows
    d = f(b) - f(a)
    res.update(**{ga: f(a), gb: f(b)}, diff=d, pct=(d / f(a) * 100) if f(a) else None)
    rng = random.Random(seed)
    pool, na = a + b, len(a)
    hits = 0
    for _ in range(perm):
        rng.shuffle(pool)
        if abs(f(pool[na:]) - f(pool[:na])) >= abs(d) - 1e-12:
            hits += 1
    res["perm_p"], res["perm_hits"] = (hits + 1) / (perm + 1), hits
    sa, sb = (statistics.variance(x) if len(x) > 1 else 0.0 for x in (a, b))
    sp = math.sqrt(((len(a) - 1) * sa + (len(b) - 1) * sb) / max(1, len(a) + len(b) - 2))
    res["cohens_d"] = (statistics.fmean(b) - statistics.fmean(a)) / sp if sp else None
    ds = sorted(f(rng.choices(b, k=len(b))) - f(rng.choices(a, k=len(a))) for _ in range(boot))
    res["ci95"] = [ds[int(0.025 * boot)], ds[int(0.975 * boot) - 1]]
    if res["srm"]:
        res["verdict"] = "untrustworthy: group sizes do not match the planned split"
    elif res["keys_in_both"]:
        res["verdict"] = "untrustworthy: some keys appear in both groups"
    elif res["perm_p"] < 0.05:
        res["verdict"] = "difference unlikely by chance"
    else:
        res["verdict"] = "inconclusive: not 'no effect'" + ("; groups are thin" if res["thin"] else "")
    return res


def cmd_compare(a) -> int:
    ratio = [float(x) for x in a.ratio.split(":")] if a.ratio else None
    key = [k.strip() for k in a.key.split(",")] if a.key else None
    r = compare(load(a.file), a.group, a.value, ratio, key, a.stat, a.perm, a.boot, a.min_rows, a.seed)
    if a.json:
        print(json.dumps(r, indent=2))
    else:
        (ga, ia), (gb, ib) = r["groups"].items()
        print(f"{ga}: {ia['rows']} rows, {a.stat} {r[ga]:g}; {gb}: {ib['rows']} rows, {a.stat} {r[gb]:g}")
        print(f"planned split {ga}:{gb} = {':'.join(f'{x:g}' for x in (ratio or [1, 1]))} (groups in name order)")
        print(f"sample ratio test p {r['srm_p']:.3g}" + (" SRM: stop and find the cause" if r["srm"] else ""))
        if r["keys_in_both"] is not None:
            print(f"keys in both groups: {r['keys_in_both']}")
        pct = f" ({r['pct']:+.1f}%)" if r["pct"] is not None else ""
        pfmt = "not run" if not a.perm else f"< 1/{a.perm}" if r["perm_hits"] == 0 else f"{r['perm_p']:.3g}"
        print(f"difference {r['diff']:+.4g}{pct}, 95% bootstrap CI [{r['ci95'][0]:.4g}, {r['ci95'][1]:.4g}], "
              f"permutation p {pfmt}" + (f", Cohen's d {r['cohens_d']:+.2f}" if r["cohens_d"] is not None else ""))
        print(r["verdict"])
    return 1 if r["srm"] or r["keys_in_both"] else 0


def join_report(left: list[dict], right: list[dict], lkey: list[str], rkey: list[str],
                expect: str | None = None, show: int = 5) -> dict:
    def counts(rows, key):
        c: dict[tuple, int] = {}
        empty = 0
        for r in rows:
            k = key_of(r, key)
            if any(v == "" for v in k):
                empty += 1
                continue
            c[k] = c.get(k, 0) + 1
        return c, empty
    lc, le = counts(left, lkey)
    rc, re_ = counts(right, rkey)
    ldup = {k: n for k, n in lc.items() if n > 1}
    rdup = {k: n for k, n in rc.items() if n > 1}
    shared = lc.keys() & rc.keys()
    inner = sum(lc[k] * rc[k] for k in shared)
    lab = lambda ks: ["|".join(k) for k in sorted(ks)[:show]]
    need = {"one-to-one": (True, True), "many-to-one": (False, True), "one-to-many": (True, False)}
    problems = []
    if expect:
        lu, ru = need[expect]
        if lu and ldup:
            problems.append(f"left has {len(ldup)} duplicate keys")
        if ru and rdup:
            problems.append(f"right has {len(rdup)} duplicate keys")
    return {"left_rows": len(left), "right_rows": len(right), "left_empty_keys": le, "right_empty_keys": re_,
            "left_duplicate_keys": len(ldup), "right_duplicate_keys": len(rdup),
            "left_duplicate_sample": lab(ldup), "right_duplicate_sample": lab(rdup),
            "left_only": len(lc.keys() - rc.keys()), "right_only": len(rc.keys() - lc.keys()),
            "left_only_sample": lab(lc.keys() - rc.keys()), "right_only_sample": lab(rc.keys() - lc.keys()),
            "shared_keys": len(shared), "inner_join_rows": inner,
            "left_join_rows": inner + sum(n for k, n in lc.items() if k not in rc) + le,
            "one_number": [[list(x), list(y)] for x, y in one_number(lc.keys() - rc.keys(), rc.keys() - lc.keys())],
            "expect": expect, "problems": problems}


def cmd_join(a) -> int:
    lk = [k.strip() for k in a.key.split(",")]
    rk = [k.strip() for k in a.right_key.split(",")] if a.right_key else lk
    r = join_report(load(a.left), load(a.right), lk, rk, a.expect)
    if a.json:
        print(json.dumps(r, indent=2))
    else:
        print(f"left {r['left_rows']} rows, right {r['right_rows']} rows, {r['shared_keys']} shared keys")
        print(f"inner join -> {r['inner_join_rows']} rows, left join -> {r['left_join_rows']} rows")
        for side in ("left", "right"):
            if r[f"{side}_duplicate_keys"]:
                print(f"  {side}: {r[side + '_duplicate_keys']} duplicate keys, e.g. {', '.join(r[side + '_duplicate_sample'])}")
            if r[f"{side}_empty_keys"]:
                print(f"  {side}: {r[side + '_empty_keys']} rows with an empty key")
            if r[f"{side}_only"]:
                print(f"  {side} only: {r[side + '_only']} keys, e.g. {', '.join(r[side + '_only_sample'])}")
        if r["one_number"]:
            print(f"  without a partner: {one_number_says(r['one_number'])}")
        for pr in r["problems"]:
            print(f"  FAIL {a.expect}: {pr}")
    return 1 if r["problems"] else 0


def parse_time(v):
    """(epoch seconds, utc offset minutes or None, epoch unit or None), or None if unparsable."""
    s = str(v).strip()
    if len(s) == 8 and s.isdigit() and 1800 <= int(s[:4]) <= 2200:
        try:  # compact YYYYMMDD, not epoch seconds in 1970
            return datetime.strptime(s, "%Y%m%d").replace(tzinfo=timezone.utc).timestamp(), None, None
        except ValueError:
            pass
    m = s.lstrip("-")
    if m.replace(".", "", 1).isdigit() and m[:1].isdigit():
        n = float(s) if "." in s else int(s)
        unit = next((u for u, lim in (("s", 1e11), ("ms", 1e14), ("us", 1e17)) if abs(n) < lim), "ns")
        return n / {"s": 1, "ms": 1e3, "us": 1e6, "ns": 1e9}[unit], 0, unit
    try:
        d = datetime.fromisoformat(s[:-1] + "+00:00" if s[-1:] in "Zz" else s)
    except ValueError:
        return None
    if d.tzinfo is None:
        return d.replace(tzinfo=timezone.utc).timestamp(), None, None
    return d.timestamp(), int(d.utcoffset().total_seconds() // 60), None


def series(rows: list[dict], time: str, key: list[str] | None = None, show: int = 5) -> dict:
    if rows and time not in rows[0]:
        raise ValueError(f"no column {time!r}")
    by: dict[str, list] = {}
    for i, r in enumerate(rows, 1):
        by.setdefault(key_label(r, key) if key else "", []).append((i, r))
    numeric = [c for c in (rows[0] if rows else {}) if c != time and c not in (key or [])
               and sum(num(r.get(c)) is not None for r in rows) >= 0.9 * max(1, sum(not is_null(r.get(c)) for r in rows)) > 0]
    out, bad = {}, False
    for g, items in by.items():
        empty, unparsed, pts, offs, units = 0, [], [], Counter(), Counter()
        for i, r in items:
            if is_null(r.get(time)):
                empty += 1
                continue
            pt = parse_time(r[time])
            if pt is None:
                unparsed.append(i)
                continue
            pts.append((pt[0], i, r))
            offs["naive" if pt[1] is None else pt[1]] += 1
            if pt[2]:
                units[pt[2]] += 1
        seen, dups, ooo, last = set(), [], [], None
        for t, i, _ in pts:
            if t in seen:
                dups.append(i)
            seen.add(t)
            if last is not None and t < last:
                ooo.append(i)
            last = t if last is None else max(last, t)
        ts = sorted(seen)
        gaps = [b - a for a, b in zip(ts, ts[1:])]
        med = statistics.median(gaps) if gaps else None
        big = [x for x in gaps if med and x > 2 * med]
        runs, order = {}, [r for _, _, r in sorted(pts, key=lambda x: x[0])]
        for c in numeric:
            best = cur = 0
            prev = object()
            for r in order:
                v = num(r.get(c))
                cur = cur + 1 if v is not None and v == prev else 1
                prev, best = v, max(best, cur if v is not None else 0)
            runs[c] = {"longest_run": best, "warn": len(order) >= 10 and best >= max(3, 0.1 * len(order))}
        s = {"rows": len(items), "parsed": len(pts), "empty": empty, "unparsed": len(unparsed),
             "unparsed_rows": unparsed[:show], "duplicates": len(dups), "duplicate_rows": dups[:show],
             "out_of_order": len(ooo), "out_of_order_rows": ooo[:show], "median_interval_s": med,
             "gaps_over_2x": len(big), "largest_gap_s": max(gaps) if gaps else None,
             "offsets": {str(k): n for k, n in offs.items()}, "mixed_offsets": len(offs) > 1,
             "epoch_unit": units.most_common(1)[0][0] if units else None, "runs": runs}
        bad = bad or bool(dups or unparsed or ooo)
        out[g] = s
    return {"time": time, "key": key, "series": out, "problems": bad}


def cmd_series(a) -> int:
    key = [k.strip() for k in a.key.split(",")] if a.key else None
    r = series(load(a.file), a.time, key)
    if a.json:
        print(json.dumps(r, indent=2))
        return 1 if r["problems"] else 0
    for g, s in r["series"].items():
        print(f"{(g + ': ') if key else ''}{s['rows']} rows, {s['parsed']} parsed, {s['empty']} empty, "
              f"{s['unparsed']} unparsed" + (f" (rows {s['unparsed_rows']})" if s["unparsed"] else ""))
        if s["epoch_unit"]:
            print(f"  integer epoch, unit looks like {s['epoch_unit']}")
        print(f"  duplicates {s['duplicates']}" + (f" (rows {s['duplicate_rows']})" if s["duplicates"] else "")
              + f", out of order {s['out_of_order']}" + (f" (rows {s['out_of_order_rows']})" if s["out_of_order"] else ""))
        if s["median_interval_s"] is not None:
            print(f"  median interval {s['median_interval_s']:g}s, {s['gaps_over_2x']} gaps over 2x median, "
                  f"largest {s['largest_gap_s']:g}s")
        if s["mixed_offsets"]:
            print(f"  warn mixed UTC offsets {s['offsets']}: localize, then store UTC")
        for c, x in s["runs"].items():
            if x["warn"]:
                print(f"  warn {c}: {x['longest_run']} identical values in a row (stuck sensor or filled gap?)")
    return 1 if r["problems"] else 0


UNIT = {"day": 1, "week": 7, "month": 30, "quarter": 91, "year": 365}  # days in a period, about
RECENT = {"day": 28, "week": 13, "month": 6, "quarter": 4, "year": 3}  # earlier periods that say what is still to come


def period_of(o: int, by: str) -> int:
    """Number of the day, week (from Monday), month, quarter or year that holds this day ordinal."""
    if by in ("day", "week"):
        return (o - 1) // UNIT[by]
    d = date.fromordinal(o)
    return (d.year * 12 + d.month - 1) // {"month": 1, "quarter": 3, "year": 12}[by]


def period_start(p: int, by: str) -> int:
    if by in ("day", "week"):
        return p * UNIT[by] + 1
    m = p * {"month": 1, "quarter": 3, "year": 12}[by]
    return date(m // 12, m % 12 + 1, 1).toordinal()


def to_day(text: str, day_first: bool = False) -> date | None:
    """The day of a date, a timestamp or an epoch number; a number too small for an epoch is no date."""
    m = DAY.match(text[:8] if len(text) == 14 and text.isdigit() else text)  # 20261222153000
    if m:
        return day_of(m, day_first)
    try:
        p = parse_time(text)
        if p and not (p[2] and p[0] < 1e8):
            return datetime.fromtimestamp(p[0], timezone.utc).date()
    except (ValueError, OverflowError, OSError):
        pass
    return None


def arrivals(rows, event: str, arrived: str, count: str | None = None) -> tuple[Counter, Counter]:
    """Rows per (event day, arrival day) as ordinals, and the rows left out by reason; holds one row at a time."""
    raw, left, pairs, read = Counter(), Counter(), Counter(), []
    for i, r in enumerate(rows):
        for c in (event, arrived, count) if not i else ():
            if c and c not in r:
                raise ValueError(f"no column {c!r}")
        w = num(r.get(count)) if count else 1
        if w is None or not 0 <= w < math.inf:
            left[f"no usable {count}"] += 1
            continue
        w = int(w) if w == int(w) else w
        texts = ["" if is_null(v) else str(v).strip() for v in (r.get(event), r.get(arrived))]
        raw[tuple(m[0] if (m := DAY.match(t)) else t for t in texts)] += w  # without the time of day
    if not raw:
        raise ValueError("no rows" + (f" with a usable {count}" if left else ""))
    for i, c in enumerate((event, arrived)):
        n = Counter()
        for pair, w in raw.items():
            if pair[i]:
                n[pair[i]] += w
        day_first = any(int(m[7]) > 12 for m in map(DAY.match, n) if m and m[7])
        read.append({t: to_day(t, day_first) for t in n})
        bad = [t for t, d in read[i].items() if d is None]
        lost, of = sum(n[t] for t in bad), sum(n.values())
        if not n:
            raise ValueError(f"{c}: every value is empty")
        if lost > 0.1 * of:
            raise ValueError(f"{c}: {lost:,.0f} of {of:,.0f} values are not dates, e.g. {bad[0]!r}")
    for (e, a), w in raw.items():
        x, y = read[0].get(e), read[1].get(a)
        if x and y and y not in STAND_INS:  # an arrival in 1900 says "not recorded", and is no first arrival
            pairs[x.toordinal(), y.toordinal()] += w
        else:
            left[f"no {arrived if x else event} date"] += w
    return pairs, left


def late(pairs: dict, by: str = "month", as_of: int | None = None, since: int | None = None,
         horizon: int | None = None, enough: float = 0.95, show: int = 6) -> dict:
    """How much of each recent period is in, from rows per (event day, arrival day).

    A row that came before its event counts from the event day on. Periods that began before the first arrival are not
    used: when their early rows came is unknown. The growth from one age to a later one is the median over the last
    RECENT periods that have reached it, so one odd month cannot bend it; the steps double, and their product is the
    growth still to come. The range is the 90% rank of what the same sum missed on up to 24 earlier periods at the
    same age, each time with only the rows that had arrived by then."""
    came, happened, n, lags, notes = Counter(), Counter(), Counter(), {}, []
    for (_, a), w in pairs.items():
        if a <= (as_of or date.today().toordinal() + 1):  # a later one is a typing error
            came[a] += w
    if not sum(came.values()):
        raise ValueError("no row has an arrival date up to then" if pairs else "no rows with both dates")
    if not as_of:
        *before, as_of = sorted(came)
        usual = statistics.median(came[d] for d in before[-28:]) if before else 0
        if came[as_of] < usual / 2:
            notes.append(f"part-day:{came.pop(as_of):,.0f} rows came on {date.fromordinal(as_of)}, usually {usual:,.0f}; "
                         "taken as a day still running and left out (--as-of DATE to choose)")
            as_of -= 1
    for (e, a), w in pairs.items():
        n["after" if a > as_of else "early" if a < e else "same day" if a == e else "late"] += w
    total = sum(came.values())
    start = since or min(came)
    load, most = came.most_common(1)[0]
    if not since and len(came) >= 10 and most >= 0.2 * total:
        start = load + 1
        notes.append(f"bulk-load:{most:,.0f} of {total:,.0f} rows came on {date.fromordinal(load)}; only what happened "
                     "after that day is used (--since DATE to choose)")
    if n["early"] > n["late"]:
        notes.append(f"early:{n['early']:,.0f} rows arrived before the day they happened, {n['late']:,.0f} after it; "
                     "are the columns swapped?")
    span = as_of - start
    horizon = horizon or max(1, min(365, span // 3))
    if span <= horizon:
        raise ValueError(f"{max(0, span)} days of arrivals since {date.fromordinal(start)} are too few for a horizon of "
                         f"{horizon}; the arrival day is when a row first came in" + "".join("; " + x for x in notes))
    for (e, a), w in pairs.items():
        if a > as_of or e < start:
            continue
        lag = max(0, a - e)
        n["future" if e > as_of else "later" if lag > horizon else "used"] += w
        if e <= as_of:
            happened[date.fromordinal(e)] += w
            if lag <= horizon:
                lags.setdefault(e, Counter())[lag] += w
    sums = {e: (ds := sorted(c), list(itertools.accumulate(c[d] for d in ds))) for e, c in lags.items()}
    notes += day_warnings(happened, 30)
    end = functools.lru_cache(None)(lambda p: period_start(p + 1, by) - 1)

    @functools.lru_cache(None)
    def at(p: int, age: int) -> float:
        """Rows of a period that were in this many days after it ended."""
        got = 0
        for e in range(period_start(p, by), end(p) + 1):
            if e in sums:
                i = bisect.bisect_right(sums[e][0], min(horizon, end(p) + age - e))
                got += sums[e][1][i - 1] if i else 0
        return got

    first = period_of(start, by)
    first += period_start(first, by) < start  # the first whole period
    newest = period_of(as_of + 1, by) - 1

    def growth(p: int, age: int, day: int) -> tuple[float, int] | None:
        """Final rows per row in at this age, from the periods before p as they stood on that day; and the fewest
        periods behind a step."""
        g, b, few = 1.0, age, RECENT[by]
        while b < horizon:
            to, seen = min(horizon, 2 * b - age + UNIT[by]), []
            for q in range(p - 1, first - 1, -1):
                if end(q) + to <= day and at(q, b):
                    seen.append(at(q, to) / at(q, b))
                    if len(seen) == RECENT[by]:
                        break
            if not seen:
                return None
            g, b, few = g * statistics.median(seen), to, min(few, len(seen))
        return g, few

    def tried(p: int, age: int) -> list[tuple[float, float]]:
        """What this sum, and the bare count, missed on earlier periods at this age whose final count is known."""
        out = []
        for q in range(p - 1, first - 1, -1):
            if end(q) + horizon <= as_of and at(q, age) and len(out) < 24:
                g = growth(q, age, end(q) + age)
                if g is None:
                    break
                out.append((at(q, age) * g[0] / at(q, horizon) - 1, at(q, age) / at(q, horizon) - 1))
        return out

    age = as_of - end(newest)
    now = growth(newest, age, as_of) if newest >= first else None
    if now is None:
        raise ValueError(f"no earlier {by} has {horizon} days behind it; try a finer --by or a shorter --horizon")
    if now[1] < 3 and age < horizon:
        notes.append(f"thin:only {now[1]} earlier {by}(s) to learn the delay from")
    usual = statistics.median(at(q, horizon) for q in range(max(first, newest - RECENT[by]), newest + 1))
    if usual < 30:
        notes.append(f"thin:a {by} holds about {usual:g} rows, so few that counts move by chance; try a coarser --by")
    periods = []
    for p in range(max(first, newest - show + 1), newest + 1):
        old, seen = as_of - end(p), at(p, as_of - end(p))
        g, misses = growth(p, old, as_of), sorted(abs(m) for m, _ in tried(p, old)) if old < horizon else []
        miss = 0 if old >= horizon else misses[min(len(misses), math.ceil(0.9 * (len(misses) + 1))) - 1] if len(misses) > 2 else None
        want = g and seen * g[0]
        periods.append({"period": date.fromordinal(period_start(p, by)).isoformat(), "age_days": old, "seen": seen,
                        "same_age": at(p, age), "share_in": g and 1 / g[0], "expected": want,
                        "low": None if want is None or miss is None else max(seen, want * (1 - miss)),
                        "high": None if want is None or miss is None else want * (1 + miss)})
    lo, hi = 0, horizon
    while lo < hi:
        mid = (lo + hi) // 2
        g = growth(newest + 1, mid, as_of)
        lo, hi = (lo, mid) if g and 1 / g[0] >= enough else (mid + 1, hi)
    known = Counter()
    for e, c in lags.items():
        if e + horizon <= as_of:
            known.update(c)
    waits, got = {}, 0
    for d in sorted(known):
        got += known[d]
        for q in (0.5, 0.9, 0.95):
            if got >= q * sum(known.values()):
                waits.setdefault(q, d)
    tests = tried(newest, age) if age < horizon else []
    current = {"period": date.fromordinal(end(newest) + 1).isoformat(), "days": age, "of": end(newest + 1) - end(newest),
             "seen": at(newest + 1, as_of - end(newest + 1))} if age else None
    return {"by": by, "as_of": date.fromordinal(as_of).isoformat(), "since": date.fromordinal(start).isoformat(),
            "horizon": horizon, "rows": n["used"], "later": n["later"], "future": n["future"], "after": n["after"],
            "waits": waits, "periods": periods, "so_far": current, "enough": enough, "days_to_enough": lo,
            "tests": len(tests), "miss": statistics.median(abs(m) for m, _ in tests) if tests else None,
            "worst": max(abs(m) for m, _ in tests) if tests else None,
            "short": statistics.median(abs(b) for _, b in tests) if tests else None,
            "warnings": notes, "in": all(p["share_in"] is None or p["share_in"] >= enough for p in periods)}


def cmd_late(a) -> int:
    day = {}
    for name in ("as_of", "since"):
        text = getattr(a, name)
        d = to_day(text.strip()) if text else None
        if text and not d:
            raise ValueError(f"--{name.replace('_', '-')}: {text!r} is not a date")
        day[name] = d and d.toordinal()
    if a.horizon is not None and a.horizon < 1 or a.show < 1 or not 0 < a.enough < 1:
        raise ValueError("--horizon and --show must be 1 or more, --enough between 0 and 1")
    pairs, left = arrivals(iter_rows(a.file) if a.arrived else first_runs(a.file), a.event, a.arrived or "run", a.count)
    r = late(pairs, a.by, day["as_of"], day["since"], a.horizon, a.enough, a.show)
    r["left_out"] = dict(left)
    if a.json:
        print(json.dumps(r, indent=2))
        return 0 if r["in"] else 1
    name = lambda iso: iso if a.by in ("day", "week") else _period(iso, a.by)
    num0 = lambda x: "-" if x is None else f"{x:,.0f}"
    print(f"{r['rows']:,.0f} rows since {r['since']}, as of {r['as_of']}; in = arrived within {r['horizon']} days of the event"
          + (f" ({r['later']:,.0f} came later and are not counted)" if r["later"] else ""))
    if r["waits"]:
        print(f"  half arrived within {r['waits'][0.5]} days, 90% within {r['waits'][0.9]}, 95% within {r['waits'][0.95]}")
    for why, k in {**left, "an event after the last arrival": r["future"], "an arrival after that day": r["after"]}.items():
        if k:
            print(f"  left out {k:,.0f}: {why}")
    newest = r["periods"][-1]
    head = [a.by, "seen", f"at {newest['age_days']} days", "share in", "expected", "range"]
    rows = [[name(p["period"]), num0(p["seen"]), num0(p["same_age"]), "-" if p["share_in"] is None else f"{p['share_in']:.1%}",
             num0(p["expected"]), "-" if p["low"] is None else f"{p['low']:,.0f} to {p['high']:,.0f}"] for p in r["periods"]]
    wide = [max(len(x[i]) for x in [head, *rows]) for i in range(6)]
    for x in [head, *rows]:
        print("  " + "  ".join(v.ljust(w) if i in (0, 5) else v.rjust(w) for i, (v, w) in enumerate(zip(x, wide))).rstrip())
    if r["so_far"]:
        s = r["so_far"]
        print(f"  {name(s['period']).ljust(wide[0])}  {num0(s['seen']).rjust(wide[1])}  ({s['days']} of {s['of']} days so far, not judged)")
    if len(r["periods"]) > 1 and r["periods"][-2]["seen"] and r["periods"][-2]["same_age"]:
        last = r["periods"][-2]
        bare, fair = newest["seen"] / last["seen"] - 1, newest["seen"] / last["same_age"] - 1
        way = lambda x: f"{abs(x):.1%} {'below' if x < 0 else 'above'}"
        print(f"  {name(newest['period'])} is {way(bare)} {name(last['period'])} as the file stands, {way(fair)} it at the same age")
    print(f"  a {a.by} is {a.enough:.0%} in about {r['days_to_enough']} days after it ends")
    if r["tests"]:
        print(f"  tried on {r['tests']} earlier {a.by}s at this age: expected missed by {r['miss']:.1%} (median) and "
              f"{r['worst']:.1%} (worst); the bare count was {r['short']:.1%} short")
    for w in r["warnings"]:
        print(f"  warn {w}")
    return 0 if r["in"] else 1


def ranks(xs: list[float]) -> list[float]:
    o = sorted(range(len(xs)), key=lambda i: xs[i])
    r = [0.0] * len(xs)
    i = 0
    while i < len(o):
        j = i
        while j + 1 < len(o) and xs[o[j + 1]] == xs[o[i]]:
            j += 1
        for k in range(i, j + 1):
            r[o[k]] = (i + j) / 2 + 1
        i = j + 1
    return r


def pearson(x: list[float], y: list[float]) -> float | None:
    if len(x) < 3:
        return None
    try:
        mx, my = statistics.fmean(x), statistics.fmean(y)
        sxy = sum((a - mx) * (b - my) for a, b in zip(x, y))
        sxx, syy = sum((a - mx) ** 2 for a in x), sum((b - my) ** 2 for b in y)
    except OverflowError:       # values like 1e200: the scale does not matter
        tx, ty = max(map(abs, x)) or 1.0, max(map(abs, y)) or 1.0
        return pearson([a / tx for a in x], [b / ty for b in y])
    return None if sxx == 0 or syy == 0 else sxy / math.sqrt(sxx * syy)


def numeric_cols(rows: list[dict], cols: list[str] | None = None) -> list[str]:
    cols = cols or list(rows[0]) if rows else []
    out = []
    for c in cols:
        present = [r.get(c) for r in rows if not is_null(r.get(c))]
        if present and sum(num(v) is not None for v in present) >= 0.9 * len(present):
            out.append(c)
    return out


def corr(rows: list[dict], cols: list[str] | None = None, min_r: float = 0.9, perm: int = 0,
         seed: int = 0) -> dict:
    cs = numeric_cols(rows, cols)
    rng = random.Random(seed)
    pairs, absr = [], {c: [] for c in cs}
    for i, a in enumerate(cs):
        for b in cs[i + 1:]:
            xy = [(num(r.get(a)), num(r.get(b))) for r in rows]
            xy = [(x, y) for x, y in xy if x is not None and y is not None]
            x, y = [p[0] for p in xy], [p[1] for p in xy]
            pr = pearson(x, y)
            if pr is None:
                continue
            sr = pearson(ranks(x), ranks(y)) or 0.0
            absr[a].append(abs(pr)); absr[b].append(abs(pr))
            pp = None
            if perm:
                ys, hits = y[:], 0
                for _ in range(perm):
                    rng.shuffle(ys)
                    hits += abs(pearson(x, ys) or 0) >= abs(pr) - 1e-12
                pp = (hits + 1) / (perm + 1)
            pairs.append({"a": a, "b": b, "n": len(x), "pearson": pr, "spearman": sr, "perm_p": pp,
                          "nonlinear": abs(pr - sr) > 0.1 and max(abs(pr), abs(sr)) >= 0.3})
    mean = {c: statistics.fmean(v) if v else 0.0 for c, v in absr.items()}
    high = [p for p in pairs if max(abs(p["pearson"]), abs(p["spearman"])) >= min_r]
    for p in high:
        p["drop"] = p["a"] if mean[p["a"]] >= mean[p["b"]] else p["b"]
    return {"columns": cs, "pairs": pairs, "high": high, "min": min_r,
            "nonlinear": [p for p in pairs if p["nonlinear"]], "mean_abs_corr": mean}


# harvestwright: information-theory-tools-for-visualization Chen and others, Information Theory Tools for Visualization (2016), ch. 6 tier A 2027-01-01
SHAPE_ROWS = 60          # fewer rows cannot tell a curve from chance
SHAPE_GAIN = 0.1         # share of the order of Y that the bins explain and a line does not
ROW_ID = {"id", "oid", "fid", "gid", "objectid", "uuid", "nr", "no", "number", "index", "key", "code"}
SHAPE_SAMPLE = 5000      # more rows change no finding of this size


def is_row_id(name: str, vals: list[float]) -> bool:
    """Whole numbers that never repeat and either run without large gaps or are called an id: they say nothing by their size."""
    words = [w.lower() for w in re.findall(r"[A-Z]+(?![a-z])|[A-Z]?[a-z]+", name)]
    return len(set(vals)) == len(vals) and all(v.is_integer() for v in vals) and (max(vals) - min(vals) < 2 * len(vals) or bool(words) and words[-1] in ROW_ID)


def shape(rows: list[dict], cols: list[str] | None = None, gain: float = SHAPE_GAIN, fdr: float = 0.05, to: str | None = None,
          seed: int = 0) -> dict:
    """Pairs that belong together in a way `corr` cannot see: a curve that turns, a category that sets a number, two
    categories. The mutual information of the binned pair, tested against chance (G = 2 n I or Pearson's X2, the smaller one, on
    chi-square: G alone calls up to 27 of 100 unrelated pairs related when a category has 20 values) and corrected for all pairs; then the size: what the bins explain beyond a line, or Cramer's V for two categories (both corrected for chance).
    TO: only the pairs with this column, the best first, and those that a line sees as well."""
    cols = list(cols or (list(rows[0]) if rows else []))
    if to and to not in cols:
        cols.append(to)
    nums, kinds, left = set(numeric_cols(rows, cols)), {}, {}
    for c in cols:
        vals = [r.get(c) for r in rows]
        seen = Counter(str(v).strip() for v in vals if not is_null(v))
        n = sum(seen.values())
        if n < SHAPE_ROWS:
            left[c] = "too few values"
        elif len(seen) < 2:
            left[c] = "one value"
        elif c in nums and c != to and is_row_id(c, [v for v in map(num, vals) if v is not None]):
            left[c] = "a row number or id"
        elif c in nums and len(seen) >= (3 if c == to else 10):
            kinds[c] = ("number", [v if v is None or math.isfinite(v) else None for v in map(num, vals)])
        elif len(seen) <= 50 and n >= 5 * len(seen):
            keep = {v for v, k in seen.most_common(20) if k >= 10}
            kinds[c] = ("category", [None if is_null(v) else str(v).strip() if str(v).strip() in keep else "(other)" for v in vals])
        else:
            left[c] = "a name or text"
    if to and to not in kinds:
        raise ValueError(f"--to {to}: {left[to]}")
    if len(rows) > SHAPE_SAMPLE:
        pick = sorted(random.Random(seed).sample(range(len(rows)), SHAPE_SAMPLE))
        kinds = {c: (k, [v[i] for i in pick]) for c, (k, v) in kinds.items()}

    def drifts(c: str) -> bool:
        """Each value is close to the one in the row before: rows in time or place order, which make two unrelated columns look related."""
        if kinds[c][0] == "category":       # sorted by it: the same value in the next row far more often than chance gives
            v = [x for x in kinds[c][1] if x is not None]
            chance = sum((k / len(v)) ** 2 for k in Counter(v).values()) if v else 1.0
            return chance < 1 and (sum(a == b for a, b in zip(v, v[1:])) / max(1, len(v) - 1) - chance) / (1 - chance) > 0.5
        v = ranks([x for x in kinds[c][1] if x is not None])
        return len(v) > 2 and (pearson(v[:-1], v[1:]) or 0.0) > 0.5

    follows = {c for c in kinds if drifts(c)}

    def cut(kind: str, v: list) -> list[int]:
        if kind == "category":
            ids = {x: i for i, x in enumerate(dict.fromkeys(v))}
            return [ids[x] for x in v]
        k = min(8, max(3, int(math.sqrt(len(v) / 8))))
        return [min(k - 1, int((r - 0.5) * k / len(v))) for r in ranks(v)]

    def explained(bins: list[int], y: list[float]) -> float:
        """Share of the variance of Y between the bins, less what chance gives (omega squared)."""
        by: dict[int, list[float]] = {}
        for b, v in zip(bins, y):
            by.setdefault(b, []).append(v)
        mean, total = statistics.fmean(y), 0.0
        total = sum((v - mean) ** 2 for v in y)
        between = sum(len(g) * (statistics.fmean(g) - mean) ** 2 for g in by.values())
        if not total or len(y) <= len(by):
            return 0.0
        mse = (total - between) / (len(y) - len(by))
        return max(0.0, (between - (len(by) - 1) * mse) / (total + mse))

    tested = []
    names = list(kinds)
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            if to and to not in (a, b):
                continue
            both = [(x, y) for x, y in zip(kinds[a][1], kinds[b][1]) if x is not None and y is not None]
            n = len(both)
            if n < SHAPE_ROWS:
                continue
            ka, kb = kinds[a][0], kinds[b][0]
            xs, ys = [p[0] for p in both], [p[1] for p in both]
            bx, by = cut(ka, xs), cut(kb, ys)
            cx, cy, cells = Counter(bx), Counter(by), Counter(zip(bx, by))
            df = (len(cx) - 1) * (len(cy) - 1)
            if not df:
                continue
            bits = sum(c / n * math.log2(c * n / (cx[p] * cy[q])) for (p, q), c in cells.items())
            phi2 = sum(c * c / (cx[p] * cy[q]) for (p, q), c in cells.items()) - 1
            g = min(2 * n * bits * math.log(2), n * phi2)
            p_value = 0.0 if g > df + 30 * math.sqrt(2 * df) + 60 else chi2_sf(g, df)
            t = {"a": a, "b": b, "n": n, "bits": bits, "p": p_value, "line": None, "in_order": a in follows and b in follows}
            if ka == kb == "category":
                phi = max(0.0, phi2 - df / (n - 1))
                r_, c_ = len(cx) - (len(cx) - 1) ** 2 / (n - 1), len(cy) - (len(cy) - 1) ** 2 / (n - 1)
                t.update(kind="two categories", size=min(1.0, math.sqrt(phi / max(1e-9, min(r_, c_) - 1))), x=a, y=b)
                t["over"] = t["size"] - 0.2
            elif ka == kb:
                rx, ry = ranks(xs), ranks(ys)
                line = max(pearson(xs, ys) or 0.0, pearson(rx, ry) or 0.0, key=abs)
                sizes = sorted([s for s in ((explained(bx, ry), a, b), (explained(by, rx), b, a)) if to in (None, s[2])], reverse=True)
                t.update(kind="curve", size=sizes[0][0], x=sizes[0][1], y=sizes[0][2], line=line, over=sizes[0][0] - line * line)
            else:
                x, y, bins_, v = (a, b, bx, ys) if ka == "category" else (b, a, by, xs)
                t.update(kind="category and number", size=explained(bins_, ranks(v)), x=x, y=y)
                t["over"] = t["size"] - 0.1
            if to:
                t["curve"] = t["line"] is not None and t["size"] >= t["line"] ** 2 + gain
                t["size"] = max(t["size"], (t["line"] or 0.0) ** 2)
                t["over"] = t["size"]
            tested.append(t)
    for t, q in zip(tested, bh_adjust([t["p"] for t in tested])):
        t["adj_p"] = q
    found = sorted((t for t in tested if t["adj_p"] < fdr and t["over"] >= (0.01 if to else gain)), key=lambda t: -t["over"])
    return {"columns": names, "left_out": left, "rows": len(rows), "used": min(len(rows), SHAPE_SAMPLE), "tested": len(tested), "found": found,
            "to_kind": kinds[to][0] if to else None, "nothing": [c for c in names if c != to and not any(c in (t["a"], t["b"]) for t in found)] if to else None}


def print_shape(r: dict, to: str | None, show: int) -> None:
    sample = f", on {r['used']} of {r['rows']} rows" if r["used"] < r["rows"] else ""
    print(f"{len(r['columns'])} columns, {r['tested']} pairs tested{sample}: {len(r['found'])} " + (f"say something about {to}" if to else "go together in a way corr does not show"))
    parts = ((None, "how far each goes with " + to + ": of a number the share of its order, of a category Cramer's V" if r["to_kind"] == "category" else "what each says alone, as a share of the order of " + to),) if to else (
        ("curve", "curves: the bins of X explain far more of Y than a line does"), ("category and number", "a category that goes with a number"), ("two categories", "two categories that go together"))
    for kind, text in parts:
        hits = [t for t in r["found"] if kind in (None, t["kind"])]
        if not hits:
            continue
        print(f"  {text}")
        for t in hits[:show]:
            size = f"Cramer's V {t['size']:.2f}" if t["kind"] == "two categories" else f"{t['size']:.0%}" + (f", a line {t['line'] ** 2:.0%}" if t["line"] is not None and t.get("curve", True) else "")
            print(f"    {(t['b'] if t['a'] == to else t['a']) if to else t['x']}{'' if to else ' -> ' + t['y']}: {size}, n {t['n']}{' *' if t['in_order'] else ''}")
        if len(hits) > show:
            print(f"    and {len(hits) - show} more (--show N)")
    if any(t["in_order"] for t in r["found"]):
        print("  * both columns drift down the file or come in blocks, as rows in the order of time or place do. Two unrelated columns can look like this too")
    if r["nothing"]:
        print("  nothing found for: " + ", ".join(r["nothing"][:20]) + (" ..." if len(r["nothing"]) > 20 else ""))
    if r["left_out"]:
        print("  not tested: " + ", ".join(f"{c} ({why})" for c, why in list(r["left_out"].items())[:12]) + (" ..." if len(r["left_out"]) > 12 else ""))
    first = next((t for t in r["found"] if t.get("curve", t["kind"] == "curve")), None)
    if first:
        print(f"  look at one: dw.py bins FILE --x \"{first['x']}\" --y \"{first['y']}\"")


def cmd_corr(a) -> int:
    cols = [c.strip() for c in a.cols.split(",")] if a.cols else None
    if a.perm < 0:
        raise ValueError("--perm must be at least 0")
    if a.to or a.shape:
        if a.show < 1:
            raise ValueError("--show must be at least 1")
        rows = load(a.file)
        for c in (cols or []) + ([a.to] if a.to else []):
            if not any(c in row for row in rows[:1]):
                raise ValueError(f"no column {c!r} in {a.file}")
        r = shape(rows, cols, to=a.to, seed=a.seed)
        print(json.dumps(r, indent=2)) if a.json else print_shape(r, a.to, a.show)
        return 1 if r["found"] else 0
    r = corr(load(a.file), cols, a.min, a.perm, a.seed)
    if a.json:
        print(json.dumps(r, indent=2))
        return 1 if r["high"] else 0
    fmt = lambda p: (f"{p['a']} ~ {p['b']}: pearson {p['pearson']:+.3f} spearman {p['spearman']:+.3f} n {p['n']}"
                     + (f" perm p {p['perm_p']:.3g}" if p["perm_p"] is not None else ""))
    print(f"{len(r['columns'])} numeric columns, {len(r['pairs'])} pairs, {len(r['high'])} with |r| >= {a.min:g}")
    for p in r["high"]:
        print(f"  {fmt(p)} -> a greedy filter drops {p['drop']}")
    for p in r["nonlinear"]:
        print(f"  warn {fmt(p)}: Pearson and Spearman differ by > 0.1 (nonlinear or outliers)")
    return 1 if r["high"] else 0


# harvestwright: paper W1974148837 (Non-linearity in race and FHA mortgage lending, Atlanta 1994) - 2026-12-20
def bins(rows: list[dict], x: str, y: str, n_bins: int = 10, min_rows: int = 30, by: str | None = None) -> dict:
    """Mean of Y (a rate when Y is 0/1) per quantile bin of X, with 95% intervals, beside the straight-line
    slope. A reversal is a pair of bins whose step runs against the overall slope with intervals that do not
    overlap: the shape a linear term hides (lending fell then rose again as neighbourhood share grew)."""
    groups: dict = {}
    for r in rows:
        xv, yv = num(r.get(x)), num(r.get(y))
        if xv is None or yv is None:
            continue
        groups.setdefault(str(r.get(by, "")).strip() if by else "all", []).append((xv, yv))
    out = {}
    for g, pts in sorted(groups.items()):
        pts.sort()
        ys = [v for _, v in pts]
        binary = set(ys) <= {0.0, 1.0}
        k = max(1, min(n_bins, len(pts) // max(min_rows, 1)))
        cells = []
        for i in range(k):
            chunk = pts[i * len(pts) // k:(i + 1) * len(pts) // k]
            m = len(chunk)
            mean = sum(v for _, v in chunk) / m
            if binary:  # Wilson score interval
                z, c = 1.96, 1.96 ** 2
                mid = (mean + c / (2 * m)) / (1 + c / m)
                half = z * math.sqrt(mean * (1 - mean) / m + c / (4 * m * m)) / (1 + c / m)
                lo, hi = mid - half, mid + half
            else:
                sd = math.sqrt(sum((v - mean) ** 2 for _, v in chunk) / (m - 1)) if m > 1 else 0.0
                lo, hi = mean - 1.96 * sd / math.sqrt(m), mean + 1.96 * sd / math.sqrt(m)
            cells.append({"x_lo": chunk[0][0], "x_hi": chunk[-1][0], "n": m, "mean": mean, "lo": lo, "hi": hi})
        n = len(pts)
        mx, my = sum(a for a, _ in pts) / n, sum(ys) / n
        sxx = sum((a - mx) ** 2 for a, _ in pts)
        slope = sum((a - mx) * (b - my) for a, b in pts) / sxx if sxx else 0.0
        sign = 1 if slope > 0 else -1 if slope < 0 else 0
        rev = []
        for i in range(len(cells)):  # any later bin clearly against the slope's direction from an earlier one
            for j in range(i + 1, len(cells)):
                a, b = cells[i], cells[j]
                if sign >= 0 and b["hi"] < a["lo"] or sign <= 0 and b["lo"] > a["hi"]:
                    rev.append((i, j))
        best = max(range(len(cells)), key=lambda i: cells[i]["mean"]) if cells else None
        worst = min(range(len(cells)), key=lambda i: cells[i]["mean"]) if cells else None
        out[g] = {"n": n, "binary": binary, "slope": slope, "bins": cells, "reversals": rev[:10],
                  "reversal_count": len(rev), "peak_bin": best, "trough_bin": worst,
                  "thin": k < n_bins}
    return {"x": x, "y": y, "by": by, "groups": out}


def cmd_bins(a) -> int:
    r = bins(load(a.file), a.x, a.y, a.bins, a.min_rows, a.by)
    if a.json:
        print(json.dumps(r, indent=2))
        return 1 if any(g["reversal_count"] for g in r["groups"].values()) else 0
    bad = 0
    for g, d in r["groups"].items():
        what = "rate" if d["binary"] else "mean"
        print(f"{(g + ': ') if a.by else ''}{a.y} {what} by {len(d['bins'])} quantile bins of {a.x} "
              f"(n {d['n']}); straight-line slope {d['slope']:+.4g} per unit")
        for i, c in enumerate(d["bins"]):
            print(f"  {c['x_lo']:>10.4g} .. {c['x_hi']:<10.4g} n {c['n']:>5}  {c['mean']:.4g} [{c['lo']:.4g}, {c['hi']:.4g}]"
                  + ("  peak" if i == d["peak_bin"] else "  trough" if i == d["trough_bin"] else ""))
        if d["thin"]:
            print(f"  warn fewer than {a.bins} bins: under {a.min_rows} rows a bin")
        if d["reversal_count"]:
            bad += 1
            i, j = d["reversals"][0]
            print(f"  warn {d['reversal_count']} bin pairs run against the slope with non-overlapping 95% intervals "
                  f"(e.g. bin {i + 1} vs {j + 1}): a single linear term misstates this; model the shape "
                  f"(splines, bins, trees) or report it by segment")
    return 1 if bad else 0


def range_check(train: list[dict], new: list[dict], cols: list[str] | None = None,
                key: list[str] | None = None, show: int = 5) -> dict:
    cols = cols or [c for c in (train[0] if train else {}) if new and c in new[0] and c not in (key or [])]
    nums = set(numeric_cols(train, cols))
    lab = lambda i, r: key_label(r, key) if key else str(i)
    out, hits = {}, 0
    for c in cols:
        tv = [r.get(c) for r in train if not is_null(r.get(c))]
        if c in nums:
            xs = [num(v) for v in tv if num(v) is not None]
            lo, hi = min(xs), max(xs)
            below = [lab(i, r) for i, r in enumerate(new, 1) if num(r.get(c)) is not None and num(r.get(c)) < lo]
            above = [lab(i, r) for i, r in enumerate(new, 1) if num(r.get(c)) is not None and num(r.get(c)) > hi]
            out[c] = {"type": "number", "train_min": lo, "train_max": hi, "below": len(below), "above": len(above),
                      "sample": (below + above)[:show]}
            hits += len(below) + len(above)
        else:
            known = {str(v).strip() for v in tv}
            if len(known) > 50:
                out[c] = {"type": "text", "skipped": f"{len(known)} distinct in train (> 50)"}
                continue
            un = [(lab(i, r), str(r[c]).strip()) for i, r in enumerate(new, 1)
                  if not is_null(r.get(c)) and str(r[c]).strip() not in known]
            out[c] = {"type": "text", "unseen": len(un), "unseen_values": sorted({v for _, v in un})[:show],
                      "sample": [k for k, _ in un][:show]}
            hits += len(un)
    return {"columns": out, "problems": hits}


def cmd_range(a) -> int:
    cols = [c.strip() for c in a.cols.split(",")] if a.cols else None
    key = [k.strip() for k in a.key.split(",")] if a.key else None
    train = load(a.train)
    if not train:
        raise ValueError(f"{a.train} has no rows; nothing to compare against")
    r = range_check(train, load(a.new), cols, key)
    if a.json:
        print(json.dumps(r, indent=2))
        return 1 if r["problems"] else 0
    for c, x in r["columns"].items():
        if x.get("skipped"):
            print(f"{c}: skipped, {x['skipped']}")
        elif x["type"] == "number":
            print(f"{c}: train [{x['train_min']:g}, {x['train_max']:g}], {x['below']} below, {x['above']} above"
                  + (f", e.g. {', '.join(x['sample'])}" if x["sample"] else ""))
        else:
            print(f"{c}: {x['unseen']} rows with categories unseen in train"
                  + (f" {x['unseen_values']}, e.g. {', '.join(x['sample'])}" if x["unseen"] else ""))
    print(f"{r['problems']} new rows/values outside train; predictions for them are extrapolation")
    return 1 if r["problems"] else 0


POS_LABELS = {"1", "true", "yes", "y", "pos", "positive"}
NEG_LABELS = {"0", "false", "no", "n", "neg", "negative"}


def label01(v):
    if is_null(v):
        return None
    t = str(v).strip().lower()
    if t in POS_LABELS:
        return 1
    if t in NEG_LABELS:
        return 0
    n = num(v)
    return int(n) if n in (0.0, 1.0) else None


def auc_ranksum(scores: list[float], labels: list[int]) -> float | None:
    """Area under the ROC curve from the rank sum of the positives; tied scores share their mean rank."""
    p = sum(labels)
    q = len(labels) - p
    if not p or not q:
        return None
    r = ranks(scores)
    return (sum(x for x, y in zip(r, labels) if y) - p * (p + 1) / 2) / (p * q)


def lift(rows: list[dict], score: str, label: str, depths: list[float] | None = None,
         benefit: list[float] | None = None, budget: int | None = None,
         deploy_rate: float | None = None) -> dict:
    pairs, skipped, bad_label, bad_score = [], 0, 0, 0
    for r in rows:
        s, y = num(r.get(score)), label01(r.get(label))
        if s is not None and not math.isfinite(s):
            s = None
            bad_score += 1
        if y is None and not is_null(r.get(label)):
            bad_label += 1
        if s is None or y is None:
            skipped += 1
        else:
            pairs.append((s, y))
    if not pairs:
        raise ValueError(f"no rows with a numeric {score!r} and a 0/1 {label!r}")
    n = len(pairs)
    pos = sum(y for _, y in pairs)
    base = pos / n
    out = {"rows": n, "skipped": skipped, "positives": pos, "base_rate": base,
           "majority_accuracy": max(base, 1 - base),
           "auc": auc_ranksum([s for s, _ in pairs], [y for _, y in pairs]), "warnings": []}
    if bad_label:
        out["warnings"].append(f"label:{bad_label} rows have a label other than 0/1, yes/no or true/false; skipped")
    if bad_score:
        out["warnings"].append(f"score:{bad_score} rows have an infinite or NaN score; skipped")
    if pos in (0, n):
        out["warnings"].append("one-class:only one class present; AUC, lift and cut-offs mean nothing")
    pairs.sort(key=lambda t: -t[0])
    out["depths"] = []
    for d in depths or [0.05, 0.1, 0.2]:
        k = max(1, min(n, round(d * n)))
        # rows tied at the boundary score share credit: take their mean label for the slots left
        edge = pairs[k - 1][0]
        above = [y for s, y in pairs if s > edge]
        tied = [y for s, y in pairs if s == edge]
        hits = sum(above) + (k - len(above)) * sum(tied) / len(tied)
        out["depths"].append({"depth": d, "rows": k, "hits": hits, "hit_rate": hits / k,
                              "lift": (hits / k) / base if base else None})
    scores = [s for s, _ in pairs]
    if 0 <= min(scores) and max(scores) <= 1 and max(scores) < 0.5:
        out["warnings"].append("cutoff-0.5:no row scores 0.5 or more, so a 0.5 cut-off predicts no positives; "
                               "rank by score or pick the cut-off from costs")
    rate = base if deploy_rate is None else deploy_rate
    out["rate_used"] = rate
    if deploy_rate is not None and abs(deploy_rate - base) > 0.01 and abs(deploy_rate - base) > 0.1 * base:
        out["warnings"].append(f"deploy-rate:deployment rate {deploy_rate:g} differs from this file's "
                               f"{base:.3g} (balanced or oversampled file?); profits use {deploy_rate:g}")
    # one cut-off per distinct score: predict positive when score >= cut
    cuts, tp, fp, i = [], 0, 0, 0
    neg = n - pos
    while i < n:
        s = pairs[i][0]
        while i < n and pairs[i][0] == s:
            tp += pairs[i][1]
            fp += 1 - pairs[i][1]
            i += 1
        cuts.append({"cutoff": s, "predicted": tp + fp, "tp": tp, "fp": fp, "fn": pos - tp, "tn": neg - fp})
    if benefit:
        btp, bfp, bfn, btn = benefit
        if bfn and btp:
            out["warnings"].append("double-count:FN is nonzero while TP already earns the benefit; a miss is "
                                   "usually 0 against doing nothing, else the gain is counted twice")
        if btn and bfp:
            out["warnings"].append("double-count:TN is nonzero while FP already carries the cost; a correct "
                                   "pass is usually 0 against doing nothing")
        for c in cuts:
            tpr = c["tp"] / pos if pos else 0.0
            fpr = c["fp"] / neg if neg else 0.0
            c["profit_per_row"] = (rate * (tpr * btp + (1 - tpr) * bfn)
                                   + (1 - rate) * (fpr * bfp + (1 - fpr) * btn))
        nothing = rate * bfn + (1 - rate) * btn
        best = max(cuts, key=lambda c: c["profit_per_row"])
        out["best"] = best if best["profit_per_row"] > nothing else None
        out["target_nobody_profit"] = nothing
    if budget is not None:
        ok = [c for c in cuts if c["predicted"] <= budget]
        if ok:
            out["budget_cut"] = max(ok, key=lambda c: c["profit_per_row"]) if benefit else ok[-1]
        else:
            out["budget_cut"] = None
            out["warnings"].append(f"budget:{cuts[0]['predicted']} rows tie at the top score, over the budget of {budget}")
    out["cutoffs"] = cuts
    return out


def cmd_lift(a) -> int:
    depths = [float(x) for x in a.depths.split(",")] if a.depths else None
    benefit = [float(x) for x in a.benefit.split(",")] if a.benefit else None
    if benefit is not None and len(benefit) != 4:
        raise ValueError("--benefit takes four numbers: TP,FP,FN,TN")
    if a.deploy_rate is not None and not 0 < a.deploy_rate < 1:
        raise ValueError("--deploy-rate must be between 0 and 1")
    r = lift(load(a.file), a.score, a.label, depths, benefit, a.budget, a.deploy_rate)
    if a.json:
        print(json.dumps(r, indent=2))
        return 1 if r["warnings"] else 0
    auc = "n/a (one class)" if r["auc"] is None else f"{r['auc']:.3f}"
    print(f"{r['rows']} rows ({r['skipped']} skipped), {r['positives']} positive, base rate {r['base_rate']:.3f}")
    print(f"baseline: always predicting the majority class is {r['majority_accuracy']:.1%} accurate; AUC {auc} (0.5 = chance)")
    for d in r["depths"]:
        lf = "n/a" if d["lift"] is None else f"{d['lift']:.2f}"
        print(f"top {d['depth']:.0%} ({d['rows']} rows): {d['hits']:g} hits, hit rate {d['hit_rate']:.3f}, lift {lf}")
    if "best" in r:
        b = r["best"]
        if b:
            print(f"best cut-off: score >= {b['cutoff']:g} targets {b['predicted']} rows, "
                  f"expected profit {b['profit_per_row']:.4g} per row (targeting nobody: {r['target_nobody_profit']:.4g})")
        else:
            print("best: target nobody; no cut-off beats doing nothing")
    if "budget_cut" in r and r["budget_cut"]:
        c = r["budget_cut"]
        extra = f", profit {c['profit_per_row']:.4g} per row" if "profit_per_row" in c else ""
        print(f"under budget {a.budget}: score >= {c['cutoff']:g} targets {c['predicted']} rows, {c['tp']} hits{extra}")
    for w in r["warnings"]:
        print(f"warn {w}")
    return 1 if r["warnings"] else 0


def psi(expected: list[float], actual: list[float], eps: float = 1e-4) -> float:
    return sum((max(a, eps) - max(e, eps)) * math.log(max(a, eps) / max(e, eps)) for e, a in zip(expected, actual))


def drift(old: list[dict], new: list[dict], cols: list[str] | None = None, warn_psi: float = 0.2) -> dict:
    oc = list(old[0]) if old else []
    nc = list(new[0]) if new else []
    cols = cols or [c for c in oc if c in nc]
    if not cols:
        raise ValueError("OLD and NEW share no columns")
    out = {"old_rows": len(old), "new_rows": len(new), "columns": {},
           "only_old": [c for c in oc if c not in nc], "only_new": [c for c in nc if c not in oc], "warnings": 0}
    for c in cols:
        ov = [r.get(c) for r in old]
        nv = [r.get(c) for r in new]
        op = [v for v in ov if not is_null(v)]
        np_ = [v for v in nv if not is_null(v)]
        x = {"empty_old": 1 - len(op) / len(ov) if ov else 0.0, "empty_new": 1 - len(np_) / len(nv) if nv else 0.0,
             "warn": []}
        x["empty_change"] = x["empty_new"] - x["empty_old"]
        if abs(x["empty_change"]) > 0.1:
            x["warn"].append(f"empty share moved {x['empty_change']:+.1%}")
        onum = [y for y in (num(v) for v in op) if y is not None]
        nnum = [y for y in (num(v) for v in np_) if y is not None]
        if not op or not np_:
            x["type"] = "empty"
        elif len(onum) == len(op) and nnum and len(set(onum)) > 10:
            x["type"] = "number"
            x["unparsed_old"], x["unparsed_new"] = 0, len(np_) - len(nnum)
            if x["unparsed_new"]:
                share = x["unparsed_new"] / len(nv)
                x["warn"].append(f"{x['unparsed_new']} new values ({share:.1%}) do not parse as numbers"
                                 + ("; share jumped over 10%" if share > 0.1 else ""))
            edges = sorted(set(statistics.quantiles(onum, n=10, method="inclusive")))

            def shares(xs):
                cnt = [0] * (len(edges) + 1)
                for v in xs:
                    cnt[sum(v > e for e in edges)] += 1
                return [k / len(xs) for k in cnt]
            x["psi"] = psi(shares(onum), shares(nnum))
            sd = statistics.pstdev(onum)
            x["shift_sd"] = (statistics.fmean(nnum) - statistics.fmean(onum)) / sd if sd else None
        else:
            x["type"] = "category"
            oc_, nc_ = Counter(norm(v) for v in op), Counter(norm(v) for v in np_)
            cats = sorted(set(oc_) | set(nc_))
            x["psi"] = psi([oc_[k] / len(op) for k in cats], [nc_[k] / len(np_) for k in cats])
            newc = {k: v for k, v in nc_.items() if k not in oc_}
            x["new_categories"] = sorted(newc)[:10]
            x["new_category_rows"] = sum(newc.values())
            if newc and sum(newc.values()) >= max(1, 0.01 * len(np_)):
                x["warn"].append(f"{len(newc)} new categories in {sum(newc.values())} rows")
        if x.get("psi") is not None and x["psi"] > warn_psi:
            x["warn"].append(f"PSI {x['psi']:.2f} > {warn_psi:g}")
        out["warnings"] += bool(x["warn"])
        out["columns"][c] = x
    return out


def cmd_drift(a) -> int:
    cols = [c.strip() for c in a.cols.split(",")] if a.cols else None
    old, new = load(a.old), load(a.new)
    if not old or not new:
        raise ValueError("both files need rows")
    r = drift(old, new, cols, a.psi)
    if a.json:
        print(json.dumps(r, indent=2))
        return 1 if r["warnings"] else 0
    print(f"old {r['old_rows']} rows, new {r['new_rows']} rows")
    for k in ("only_old", "only_new"):
        if r[k]:
            print(f"columns {k.replace('_', ' ')}: {', '.join(r[k])}")
    for c, x in r["columns"].items():
        parts = [f"empty {x['empty_old']:.1%} -> {x['empty_new']:.1%}"]
        if "psi" in x:
            parts.append(f"PSI {x['psi']:.3f}")
        if x.get("shift_sd") is not None:
            parts.append(f"centre {x['shift_sd']:+.2f} old sd")
        if x.get("new_categories"):
            parts.append(f"new {x['new_categories']}")
        print(f"{c} ({x['type']}): " + ", ".join(parts) + ("  WARN " + "; ".join(x["warn"]) if x["warn"] else ""))
    print(f"{r['warnings']} columns warn (PSI over {a.psi:g} is an industry convention, not a test)")
    return 1 if r["warnings"] else 0


def split_bucket(key: str, seed: str) -> float:
    h = hashlib.sha256(f"{seed}\x1f{key}".encode("utf-8")).digest()
    return int.from_bytes(h[:8], "big") / 2 ** 64


def split(rows: list[dict], key: list[str], test: float, seed: str = "0") -> dict:
    train, tst, empty = [], [], 0
    seen = Counter()
    for r in rows:
        k = "\x1f".join(key_of(r, key))
        if not k.strip("\x1f"):
            empty += 1
        seen[k] += 1
        side = "\x1f".join(norm(r.get(c)) for c in key)                        # not k: a key with a zero in front keeps the side it had in older versions
        (tst if split_bucket(side, seed) < test else train).append(r)
    dups = {k: v for k, v in seen.items() if v > 1}
    return {"train": train, "test": tst, "empty_keys": empty, "duplicate_keys": len(dups),
            "duplicate_rows": sum(dups.values()), "duplicate_sample": sorted(dups)[:5]}


def write_rows(path: str, rows: list[dict]) -> None:
    cols = []
    for r in rows:
        cols += [c for c in r if c not in cols]
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(rows)


def cmd_split(a) -> int:
    if not 0 < a.test < 1:
        raise ValueError("--test must be between 0 and 1")
    key = [k.strip() for k in a.key.split(",")]
    rows = load(a.file)
    if rows and any(k not in rows[0] for k in key):
        raise ValueError(f"key {a.key!r} not in {a.file}")
    r = split(rows, key, a.test, str(a.seed))
    write_rows(a.out_train, r["train"])
    write_rows(a.out_test, r["test"])
    n = len(rows)
    print(f"{n} rows -> train {len(r['train'])}, test {len(r['test'])} "
          f"({len(r['test']) / n if n else 0:.1%}; target {a.test:.0%}); stable per key and seed {a.seed}")
    if r["duplicate_keys"]:
        print(f"warn {r['duplicate_keys']} keys repeat over {r['duplicate_rows']} rows (kept on one side), "
              f"e.g. {[s.replace(chr(31), ',') for s in r['duplicate_sample']]}")
    if r["empty_keys"]:
        print(f"warn {r['empty_keys']} rows have an empty key; they all land on one side")
    return 1 if r["duplicate_keys"] or r["empty_keys"] else 0


# harvestwright: book python-for-ai-and-data-analysis (Python for AI and Data Analysis, Schildgen) - 2026-12-12
def dedupe(rows: list[dict], key: list[str], keep: str = "first", show: int = 5) -> dict:
    """One row per key. Exact repeats (every column equal after norm) are dropped quietly;
    keys whose rows differ are conflicts, listed with the columns that differ. merge keeps
    the first row and fills its blanks from later rows, listing every cell it filled."""
    cols = []
    for r in rows:
        cols += [c for c in r if c not in cols]
    groups: dict = {}
    for i, r in enumerate(rows, start=2):  # CSV line numbers: header is line 1
        groups.setdefault(key_of(r, key), []).append((i, r))
    out, exact, conflicts, filled = [], 0, [], []
    for k, members in groups.items():
        seen, distinct = set(), []
        for i, r in members:
            fp = tuple(norm(r.get(c)) for c in cols)
            if fp in seen:
                exact += 1
                continue
            seen.add(fp)
            distinct.append((i, r))
        if len(distinct) > 1:
            differ = [c for c in cols if len({norm(r.get(c)) for _, r in distinct}) > 1]
            clash = [c for c in differ if len({norm(r.get(c)) for _, r in distinct if not is_null(r.get(c))}) > 1]
            conflicts.append({"key": list(k), "lines": [i for i, _ in distinct], "columns": differ, "clash": clash})
        if keep == "last":
            out.append(dict(distinct[-1][1]))
            continue
        row = dict(distinct[0][1])
        if keep == "merge":
            for i, r in distinct[1:]:
                for c in cols:
                    if is_null(row.get(c)) and not is_null(r.get(c)):
                        row[c] = r[c]
                        filled.append({"key": list(k), "column": c, "value": r[c], "from_line": i})
        out.append(row)
    return {"rows": len(rows), "out_rows": len(out), "exact": exact, "conflict": len(conflicts),
            "conflicts": conflicts, "filled": filled, "keep": keep, "out": out,
            "empty_keys": sum(len(m) for k, m in groups.items() if all(v == "" for v in k))}


def cmd_dedupe(a) -> int:
    key = [k.strip() for k in a.key.split(",") if k.strip()]
    rows = load(a.file)
    if rows and any(k not in rows[0] for k in key):
        raise ValueError(f"key {a.key!r} not in {a.file} columns {list(rows[0])}")
    r = dedupe(rows, key, a.keep)
    write_rows(a.out, r.pop("out"))
    if a.json:
        print(json.dumps(r, indent=2, default=str))
    else:
        print(f"{r['rows']} rows -> {r['out_rows']} (keep {a.keep}); exact repeats {r['exact']}  conflicting keys {r['conflict']}")
        for c in r["conflicts"][: a.show]:
            gaps = [x for x in c["columns"] if x not in c["clash"]]
            note = f" (blank on one side only: {','.join(gaps[:8])})" if gaps else ""
            lines = c["lines"][:5] + (["..."] if len(c["lines"]) > 5 else [])
            print(f"  conflict {','.join(c['key'])} ({len(c['lines'])} rows, lines {lines}): {','.join(c['columns'][:8])}"
                  f"{' ...' if len(c['columns']) > 8 else ''}{note}")
        if len(r["conflicts"]) > a.show:
            print(f"  ... {len(r['conflicts']) - a.show} more (--json for all)")
        for f in r["filled"]:  # never fill silently: every filled cell is listed
            print(f"  filled {','.join(f['key'])} {f['column']} = {f['value']!r} from line {f['from_line']}")
        clashing = sum(1 for c in r["conflicts"] if c["clash"])
        if a.keep == "merge" and clashing:
            print(f"warn {clashing} keys have two different values in one column; merge kept the first row's")
        if r["conflict"] and r["conflict"] * 2 > r["out_rows"]:
            print(f"warn {r['conflict']} of {r['out_rows']} keys conflict: {a.key} may not identify one row")
        if r["empty_keys"]:
            print(f"warn {r['empty_keys']} rows have an empty key and were treated as one key")
    return 1 if r["exact"] or r["conflict"] else 0


def fd(rows: list[dict], lhs: list[str], rhs: str) -> dict:
    """Does lhs determine rhs? Groups rows by the lhs values (rows with any empty lhs cell skipped) and
    lists the groups holding more than one non-empty rhs value: duplicated facts that can drift apart in
    a flat export (a partial-key or non-key dependency; Shan, Universal Data Modeling, ch. 2, 7)."""
    def h(v):  # JSON lists and objects compare by their canonical text
        return json.dumps(v, sort_keys=True, default=str) if isinstance(v, (list, dict)) else v
    groups: dict = {}
    for i, r in enumerate(rows, 2):
        k = tuple(h(r.get(c)) for c in lhs)
        if any(is_null(v) for v in k) or is_null(r.get(rhs)):
            continue
        groups.setdefault(k, {}).setdefault(h(r[rhs]), []).append(i)
    bad = [{"key": list(k), "values": {v: ls[:5] for v, ls in sorted(vs.items())}}
           for k, vs in sorted(groups.items(), key=lambda kv: [str(x) for x in kv[0]]) if len(vs) > 1]
    return {"lhs": lhs, "rhs": rhs, "groups": len(groups), "violations": len(bad), "bad": bad,
            "repeats": sum(1 for vs in groups.values() if sum(map(len, vs.values())) > 1)}


def fd_scan(rows: list[dict], cols: list[str]) -> list[dict]:
    """Single-column dependencies that hold with repeats: lookup columns stored in a flat file."""
    out = []
    for a in cols:
        for b in cols:
            if a == b:
                continue
            r = fd(rows, [a], b)
            distinct_b = len({json.dumps(x[b], sort_keys=True, default=str) for x in rows if not is_null(x.get(b))})
            if r["violations"] == 0 and r["repeats"] and distinct_b > 1:
                out.append({"lhs": a, "rhs": b, "groups": r["groups"], "repeats": r["repeats"]})
    return out


def cmd_fd(a) -> int:
    rows = load(a.file)
    cols = list(rows[0]) if rows else []
    if a.scan:
        found = fd_scan(rows, cols)
        if a.json:
            print(json.dumps(found, indent=2))
        else:
            print(f"{len(found)} single-column dependencies hold with repeated keys (lookup facts stored per row):")
            for f in found:
                print(f"  {f['lhs']} -> {f['rhs']}  ({f['groups']} keys, {f['repeats']} repeated)")
        return 0
    if not a.determines or not a.given:
        raise ValueError("give --given COLS and --determines COL, or --scan")
    lhs = [k.strip() for k in a.given.split(",") if k.strip()]
    for c in lhs + [a.determines]:
        if c not in cols:
            raise ValueError(f"column {c!r} not in {a.file} columns {cols}")
    r = fd(rows, lhs, a.determines)
    if a.json:
        print(json.dumps(r, indent=2, default=str))
    else:
        print(f"{','.join(lhs)} -> {a.determines}: {r['groups']} keys, {r['violations']} with more than one value")
        for b in r["bad"][: a.show]:
            print(f"  {','.join(map(str, b['key']))}: " + "; ".join(f"{v!r} lines {ls}" for v, ls in b["values"].items()))
        if r["violations"] > a.show:
            print(f"  ... {r['violations'] - a.show} more (--json for all)")
    return 1 if r["violations"] else 0


def peers(rows: list[dict], by: list[str], source: str, value: str, far: float = 5.0, min_groups: int = 3) -> dict:
    """Sources whose values stand a steady factor away from the other sources of the same groups.
    Judged per source, not per row: one far price is mostly a real price, a far source is mostly a unit."""
    if not (math.isfinite(far) and far > 1):
        raise ValueError("--far must be a number above 1")
    if min_groups < 1:
        raise ValueError("--min-groups must be 1 or more")
    raw: dict = {}
    skipped, seen = 0, set()
    for r in rows:
        k, s, v = tuple(r.get(c) for c in by), r.get(source), num(r.get(value))
        if not is_null(s):
            seen.add(str(s))
        if is_null(s) or any(is_null(x) for x in k) or v is None or not 0 < v < math.inf:
            skipped += 1
            continue
        raw.setdefault(tuple(map(str, k)), {}).setdefault(str(s), []).append(math.log(v))
    table = full = {k: {s: statistics.median(vs) for s, vs in g.items()} for k, g in raw.items()}
    shared = sum(len(g) > 1 for g in table.values())
    if not shared:
        raise ValueError(f"no value of {','.join(by)} has a number from two sources: nothing to compare")
    named, lim = [], math.log(far) - 1e-9
    while True:
        gaps: dict = {}
        for k, g in table.items():
            for s, x in g.items() if len(g) > 1 else ():
                gaps.setdefault(s, []).append((x - statistics.median(y for t, y in g.items() if t != s), k))
        judged = {s: statistics.median(d for d, _ in ds) for s, ds in gaps.items() if len(ds) >= min_groups}
        if not judged and not named:
            raise ValueError(f"no source shares {min_groups} groups with another (--min-groups): nothing was judged")
        # the source with the most disagreement in total goes first: its partners look off only because of it
        bad = sorted((-sum(abs(d) for d, _ in gaps[s] if abs(d) >= lim), s) for s, m in judged.items() if abs(m) >= lim)
        if not bad:
            break
        most, s = bad[0]
        met = [table[k] for d, k in gaps[s] if abs(d) >= lim]
        pair = [s] + [t for n, t in bad[1:] if n - most < 1e-9 and all(t in g and len(g) == 2 for g in met)][:1]
        for s in pair:
            ds = sorted(gaps[s])
            votes: Counter = Counter()  # over the whole table: who stands with s, who with the middle of the others
            for d, k in ds:
                rest = {t: y for t, y in full[k].items() if t != s}
                mid = statistics.median(rest.values())
                if abs(d) >= lim:
                    votes.update({t: (abs(y - full[k][s]) < lim) - (abs(y - mid) < lim) for t, y in rest.items()})
            against = sorted(t for t, n in votes.items() if n < 0)
            most_say = len(against) > 1 + sum(n > 0 for n in votes.values())
            named.append({"source": s, "factor": math.exp(judged[s]), "low": math.exp(ds[0][0]), "high": math.exp(ds[-1][0]),
                          "groups": len(ds), "example": list(ds[len(ds) // 2][1]), "majority": most_say, "or": [] if most_say else against})
        table = {k: {s: x for s, x in g.items() if s not in pair} for k, g in table.items()}
    return {"rows": len(rows), "skipped": skipped, "groups": len(raw), "shared": shared, "sources": len(seen),
            "thin": sorted(seen - set(judged) - {n["source"] for n in named}),
            "unread": sorted(seen - {s for g in raw.values() for s in g}), "named": named}


def cmd_peers(a) -> int:
    rows = load(a.file)
    by = [c.strip() for c in a.by.split(",") if c.strip()]
    cols = list(rows[0]) if rows else []
    if missing := [c for c in by + [a.source, a.value] if c not in cols]:
        raise ValueError(f"column {missing[0]!r} not in {a.file} columns {cols}")
    if not by or a.source in by:
        raise ValueError("--by names what the sources have in common, so it needs a column and not the --source one")
    r = peers(rows, by, a.source, a.value, a.far, a.min_groups)
    if a.json:
        print(json.dumps(r, indent=2))
        return 1 if r["named"] else 0
    print(f"{r['rows']} rows ({r['skipped']} without a positive {a.value}, a source or a key), {r['groups']} groups, "
          f"{r['shared']} with two or more of the {r['sources']} sources; {len(r['thin'])} sources share too few to judge")
    if r["unread"]:
        print(f"  no usable {a.value} at all from {len(r['unread'])}: {', '.join(r['unread'][:5])}{' ...' if len(r['unread']) > 5 else ''}")
    for n in r["named"]:
        other = "" if n["majority"] else "; the others do not agree either, no majority" if not n["or"] else (
            f"; or {', '.join(n['or'][:3])}{' ...' if len(n['or']) > 3 else ''} off instead, no majority says which")
        print(f"  {n['source']}: x{n['factor']:.4g} the others over {n['groups']} groups (x{n['low']:.4g} to x{n['high']:.4g}), "
              f"e.g. {','.join(n['example'])}{other}")
    if not r["named"]:
        print(f"  no source is {a.far:g} times or more off")
    return 1 if r["named"] else 0


def fold(v: str) -> str:
    return " ".join(str(v).split()).casefold()


# harvestwright: ishandutta2007-vishnu https://github.com/ishandutta2007/Vishnu tier - 2026-12-23
def letters(v) -> str:
    """What near compares: folded text without accents, apostrophes or other punctuation."""
    s = "".join(c for c in unicodedata.normalize("NFKD", fold(v)) if not unicodedata.combining(c))
    return " ".join(re.findall(r"[^\W_]+", re.sub("['\u2018\u2019]", "", s)))


def near(rows: list[dict], cols: list[str], least: float = 0.6) -> dict:
    """Pairs of different spellings that may name one thing, closest first; nothing is changed.
    Two spellings are as close as the runs of four letters they share, each weighed by how rare it
    is in this column (tf-idf cosine), so a shared 'llc' or 'school' says little and a shared surname
    a lot. A run too common to lift a pair over `least` alone is only read for pairs found by another.
    A pair whose two spellings are already linked through closer pairs is counted, not listed: saying
    yes to those settles it."""
    units: dict = {}
    for i, r in enumerate(rows, start=2):  # CSV line numbers: header is line 1
        cells = tuple("" if is_null(r.get(c)) else str(r[c]) for c in cols)
        if any(letters(c) for c in cells):
            count, lines = units.setdefault(tuple(fold(c) for c in cells), (Counter(), []))
            count[cells] += 1
            lines.append(i)
    names = sorted(((min(n, key=lambda s: (-n[s], s)), ls) for n, ls in units.values()), key=lambda u: (-len(u[1]), u[0]))
    bags = []
    for cells, _ in names:
        words = [f" {w} " for w in letters(" ".join(cells)).split()]
        bags.append(Counter(w[i:i + 4] for w in words for i in range(max(1, len(w) - 3))))
    held = Counter(g for b in bags for g in b)
    vecs = []
    for b in bags:
        v = {g: (1 + math.log(n)) * math.log(1 + len(bags) / held[g]) for g, n in b.items()}
        size = math.sqrt(sum(x * x for x in v.values()))
        vecs.append({g: x / size for g, x in v.items()})
    top: dict = {}
    for v in vecs:
        for g, x in v.items():
            top[g] = max(x, top.get(g, 0.0))
    seen, rest, pairs, floor = {}, [], [], least - 1e-9
    for i, v in enumerate(vecs):
        score: dict = {}
        for g, x in v.items():
            for j, y in seen.get(g, ()):
                score[j] = score.get(j, 0.0) + x * y
        for j, s in score.items():
            s += sum(y * v.get(g, 0.0) for g, y in rest[j].items())
            if s >= floor:
                pairs.append((min(s, 1.0), i, j))  # names come most rows first, so j is the commoner spelling
        reach, skipped = 0.0, {}
        for g in sorted(v, key=lambda g: (-held[g], g)):
            reach += v[g] * top[g]
            if reach >= floor:
                seen.setdefault(g, []).append((i, v[g]))
            else:
                skipped[g] = v[g]
        rest.append(skipped)
    group, listed = list(range(len(names))), []

    def root(n):
        while group[n] != n:
            group[n] = group[group[n]]
            n = group[n]
        return n
    for s, i, j in sorted(pairs, key=lambda p: (-round(p[0], 3), p[1], p[2])):
        if root(i) != root(j):
            group[root(i)] = root(j)
            listed.append((s, i, j))
    out = [{"column": ",".join(cols), "from": " | ".join(names[i][0]), "to": " | ".join(names[j][0]), "score": round(s, 3),
            "rows_from": len(names[i][1]), "rows_to": len(names[j][1]), "line_from": names[i][1][0],
            "line_to": names[j][1][0], "ok": ""} for s, i, j in listed]
    return {"rows": len(rows), "spellings": len(names), "min": least, "pairs": out, "implied": len(pairs) - len(listed)}


def cmd_near(a) -> int:
    cols = [c.strip() for c in a.cols.split(",") if c.strip()]
    if not cols or not 0 < a.min <= 1 or a.show < 0:
        raise ValueError("give --cols, --min above 0 and at most 1, and --show 0 or more")
    rows = load(a.file)
    if rows and any(c not in rows[0] for c in cols):
        raise ValueError(f"--cols {a.cols!r} not in {a.file} columns {list(rows[0])}")
    r = near(rows, cols, a.min)
    if a.out:
        write_rows(a.out, r["pairs"] or [dict.fromkeys(("column", "from", "to", "ok"), "")])
    if a.json:
        print(json.dumps(r, indent=2, ensure_ascii=False))
        return 1 if r["pairs"] else 0
    print(f"{','.join(cols)}: {r['rows']} rows, {r['spellings']} spellings, {len(r['pairs'])} pairs at {a.min:g} or closer"
          + (f" ({r['implied']} more follow from these)" if r["implied"] else ""))
    for p in r["pairs"][: a.show]:
        print(f"  {p['score']:.2f}  {p['from']!r} ({p['rows_from']} rows, line {p['line_from']})  ~  "
              f"{p['to']!r} ({p['rows_to']} rows, line {p['line_to']})")
    if len(r["pairs"]) > a.show:
        print(f"  ... {len(r['pairs']) - a.show} more (--show N, or --out FILE for all)")
    if r["pairs"]:
        print("candidates only: even the closest pairs hold different things with like names, so check each one")
    if a.out and len(cols) == 1:
        print(f"pairs written to {a.out}: write yes under ok where both are the same thing, then "
              f"normalize {a.file} --cols {cols[0]} --map {a.out} --out OUT")
    elif a.out:
        print(f"pairs written to {a.out}, to work through; normalize takes the pairs of one column only")
    return 1 if r["pairs"] else 0


def confirmed(mapping: list[dict]) -> list[dict]:
    """The pairs of a `near` file that have yes under ok, as a map. Pairs that share a spelling end on
    the same one: the only `to` that is not itself a `from`, else the one with the most rows."""
    links: dict = {}
    for m in mapping:
        if str(m.get("ok") or "").strip().lower() in ("yes", "y", "true", "1", "x"):
            for me, other in (("from", "to"), ("to", "from")):
                x = links.setdefault((m["column"], m[me]), {"next": set(), "rows": 0.0, "moves": False})
                x["next"].add((m["column"], m[other]))
                x["rows"] = max(x["rows"], num(m.get(f"rows_{me}")) or 0.0)
                x["moves"] |= me == "from"
    out, done = [], set()
    for start in links:
        group, todo = set(), [start]
        while todo:
            n = todo.pop()
            if n not in group and n not in done:
                group.add(n)
                todo += links[n]["next"]
        done |= group
        if group:
            ends = [n for n in group if not links[n]["moves"]] or group
            to = min(ends, key=lambda n: (-links[n]["rows"], n))
            out += [{"column": c, "from": v, "to": to[1]} for c, v in sorted(group - {to})]
    return out


def normalize(rows: list[dict], cols: list[str], mapping: list[dict] | None = None) -> dict:
    """Fold spellings that differ only by case or whitespace onto one spelling per column.
    A saved mapping wins; otherwise the most common spelling, ties broken by preferring a
    trimmed spelling, then by sort order, so the result never depends on row order."""
    saved: dict = {}
    for m in mapping or []:
        saved.setdefault(m["column"], {})[m["from"]] = m["to"]
    out = [dict(r) for r in rows]
    report = {}
    for c in cols:
        counts = Counter(r[c] for r in rows if not is_null(r.get(c)))
        fixed = saved.get(c, {})
        target_by_fold = {fold(t): t for t in fixed.values()}
        moved: dict = {}  # a new casing of a spelling the map moves goes where the map sends that spelling
        for v, t in fixed.items():
            moved.setdefault(fold(v), set()).add(t)
        by_fold: dict = {}
        for v, n in counts.items():
            by_fold.setdefault(fold(v), []).append((v, n))
        m, new = {}, []
        for f, vs in by_fold.items():
            if f in target_by_fold:
                to = target_by_fold[f]
            elif len(moved.get(f, ())) == 1:
                to = next(iter(moved[f]))
            else:
                to = min(vs, key=lambda x: (-x[1], " ".join(x[0].split()) != x[0], x[0]))[0]
            for v, _ in vs:
                m[v] = fixed.get(v, to)
                if v not in fixed and mapping is not None and v != m[v]:
                    new.append(v)
        changed = 0
        for r in out:
            v = r.get(c)
            if not is_null(v) and m[v] != v:
                r[c] = m[v]
                changed += 1
        targets = sorted(set(m.values()))
        report[c] = {"distinct_before": len(counts), "distinct_after": len(targets), "changed_rows": changed,
                     "folded": {v: t for v, t in sorted(m.items()) if v != t}, "new_spellings": sorted(new),
                     "map": [{"column": c, "from": v, "to": t, "code": targets.index(t)} for v, t in sorted(m.items())]}
    return {"rows": len(rows), "columns": report, "out": out}


def cmd_normalize(a) -> int:
    cols = [c.strip() for c in a.cols.split(",") if c.strip()]
    rows = load(a.file)
    if rows and any(c not in rows[0] for c in cols):
        raise ValueError(f"--cols {a.cols!r} not in {a.file} columns {list(rows[0])}")
    mapping = None
    if a.map:
        mapping = load(a.map)
        if mapping and any(k not in mapping[0] for k in ("column", "from", "to")):
            raise ValueError(f"{a.map}: needs columns column,from,to")
        if mapping and "ok" in mapping[0]:  # a pairs file from near
            pairs, mapping = sum(1 for m in mapping if m["from"]), confirmed(mapping)  # near without a find writes one empty row
            other = {m["column"] for m in mapping} - set(cols)
            if other:
                raise ValueError(f"{a.map}: yes rows for {sorted(other)}, which is not one of --cols {cols}")
            print(f"{a.map}: {pairs} pairs, {len(mapping)} spellings to change by its yes rows", file=sys.stderr)
    r = normalize(rows, cols, mapping)
    write_rows(a.out, r.pop("out"))
    if a.map_out:
        write_rows(a.map_out, [m for c in cols for m in r["columns"][c]["map"]])
    if a.json:
        print(json.dumps(r, indent=2))
        return 0
    total = 0
    for c, i in r["columns"].items():
        total += i["changed_rows"]
        print(f"{c}: {i['distinct_before']} distinct -> {i['distinct_after']}; changed {i['changed_rows']} rows")
        for v, t in list(i["folded"].items())[: a.show]:
            print(f"  {v!r} -> {t!r}")
        if i["new_spellings"]:
            print(f"  warn not in {a.map}: {i['new_spellings'][: a.show]} (folded and added to --map-out)")
    if a.map_out:
        print(f"map written to {a.map_out}; reapply with --map {a.map_out}")
    return 1 if total else 0


# harvestwright: book measure-cybersecurity-risk-2nd (How to Measure Anything in Cybersecurity Risk 2e, Hubbard and Seiersen) - 2026-12-12
Z90 = 1.6448536269514722  # standard normal quantile at 0.95: a 90% interval spans +-Z90 sd
DISTS = ("lognormal", "normal", "uniform", "beta", "binary")


def finite(x: float, what: str) -> float:
    if x is None or math.isnan(x) or math.isinf(x):
        raise ValueError(f"{what} must be a finite number")
    return x


def beta_from_range(lo: float, hi: float) -> tuple[float, float]:
    """Beta(a, b) whose mean is the midpoint and sd the 90%-interval width / 2*Z90 (moment fit)."""
    m, sd = (lo + hi) / 2, (hi - lo) / (2 * Z90)
    k = m * (1 - m) / (sd * sd) - 1
    if not 0 < m < 1 or k <= 0:
        raise ValueError(f"beta range {lo}..{hi} is too wide for a beta on 0..1")
    return m * k, (1 - m) * k


def sim_input(row: dict) -> dict:
    """One input row -> a sampler spec; raises ValueError naming the bad field."""
    name = (row.get("name") or "").strip()
    dist = (row.get("dist") or "").strip().lower()
    if not name.isidentifier():
        raise ValueError(f"name {name!r} is not a plain identifier")
    if dist not in DISTS:
        raise ValueError(f"{name}: dist {dist!r} not one of {', '.join(DISTS)}")
    if dist == "binary":
        p = finite(num(row.get("p")), f"{name}: p")
        if not 0 <= p <= 1:
            raise ValueError(f"{name}: p must be between 0 and 1")
        return {"name": name, "dist": dist, "p": p, "mean": p, "median": float(p >= 0.5)}
    lo, hi = finite(num(row.get("lo")), f"{name}: lo"), finite(num(row.get("hi")), f"{name}: hi")
    if not lo < hi:
        raise ValueError(f"{name}: lo must be below hi")
    s = {"name": name, "dist": dist, "lo": lo, "hi": hi}
    if dist == "lognormal":
        if lo <= 0:
            raise ValueError(f"{name}: lognormal needs lo > 0")
        mu, sg = (math.log(lo) + math.log(hi)) / 2, (math.log(hi) - math.log(lo)) / (2 * Z90)
        s.update(mu=mu, sd=sg, mean=math.exp(mu + sg * sg / 2), median=math.exp(mu), ratio=hi / lo)
    elif dist == "normal":
        mu = (lo + hi) / 2
        s.update(mu=mu, sd=(hi - lo) / (2 * Z90), mean=mu, median=mu)
    elif dist == "uniform":
        s.update(mean=(lo + hi) / 2, median=(lo + hi) / 2)
    else:
        if not 0 <= lo < hi <= 1:
            raise ValueError(f"{name}: beta needs 0 <= lo < hi <= 1")
        a, b = beta_from_range(lo, hi)
        s.update(a=a, b=b, mean=a / (a + b), median=(a - 1 / 3) / (a + b - 2 / 3) if a > 1 and b > 1 else a / (a + b))
    return s


def draw(s: dict, rng: random.Random) -> float:
    d = s["dist"]
    if d == "binary":
        return 1.0 if rng.random() < s["p"] else 0.0
    if d == "lognormal":
        return math.exp(rng.gauss(s["mu"], s["sd"]))
    if d == "normal":
        return rng.gauss(s["mu"], s["sd"])
    if d == "uniform":
        return rng.uniform(s["lo"], s["hi"])
    return rng.betavariate(s["a"], s["b"])


def safe_expr(expr: str, names: set):
    """Compile an arithmetic-only formula: numbers, input names, + - * / // % **, unary +/-, brackets."""
    import ast
    ok = (ast.Expression, ast.BinOp, ast.UnaryOp, ast.Add, ast.Sub, ast.Mult, ast.Div, ast.FloorDiv,
          ast.Mod, ast.Pow, ast.USub, ast.UAdd, ast.Load)
    try:
        tree = ast.parse(expr, mode="eval")
    except SyntaxError as e:
        raise ValueError(f"--expr does not parse: {e.msg}") from None
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)) and not isinstance(node.value, bool):
            node.value = float(node.value)  # float math overflows fast; int powers like 10**10**10 would hang
            continue
        if isinstance(node, ast.Name):
            if node.id not in names:
                raise ValueError(f"--expr uses {node.id!r}, which is not an input name (or its row was skipped)")
            continue
        if not isinstance(node, ok):
            raise ValueError(f"--expr may hold only arithmetic; {type(node).__name__} is not allowed")
    return compile(tree, "<expr>", "eval")


def pct(xs: list[float], q: float) -> float:
    """Linear-interpolated percentile of a sorted list, q in 0..1."""
    i = q * (len(xs) - 1)
    lo = int(i)
    return xs[lo] if lo + 1 >= len(xs) else xs[lo] + (xs[lo + 1] - xs[lo]) * (i - lo)


QS = (0.05, 0.10, 0.50, 0.90, 0.95)


def run_sim(specs: list[dict], code, n: int, seed: int) -> tuple[list[float], int]:
    rng = random.Random(seed)
    out, bad = [], 0
    for _ in range(n):
        env = {s["name"]: draw(s, rng) for s in specs}
        try:
            v = float(eval(code, {"__builtins__": {}}, env))  # noqa: S307 - AST checked by safe_expr
        except (ZeroDivisionError, OverflowError, ValueError, TypeError):
            bad += 1
            continue
        if math.isfinite(v):
            out.append(v)
        else:
            bad += 1
    out.sort()
    return out, bad


def simulate(rows: list[dict], expr: str, n: int = 10000, seed: int = 0, over: list[float] | None = None,
             tol: float = 0.02) -> dict:
    specs, skipped = [], []
    for i, row in enumerate(rows, 2):
        try:
            specs.append(sim_input(row))
        except ValueError as e:
            skipped.append(f"row {i}: {e}")
    if not specs:
        raise ValueError("no usable input rows (need name,dist,lo,hi or p)")
    names = [s["name"] for s in specs]
    if len(set(names)) != len(names):
        raise ValueError("input names repeat")
    code = safe_expr(expr, set(names))
    xs, bad = run_sim(specs, code, n, seed)
    if not xs:
        raise ValueError("every trial failed (division by zero or overflow?)")
    ys, _ = run_sim(specs, code, n, seed + 1)
    q = {f"P{int(round(p * 100))}": pct(xs, p) for p in QS}
    q2 = {f"P{int(round(p * 100))}": pct(ys, p) for p in QS} if ys else {}
    moved = {k: abs(q2[k] - q[k]) / max(abs(q[k]), 1e-12) for k in ("P5", "P95") if k in q2}
    mean = statistics.fmean(xs)
    at = {}
    for kind in ("mean", "median"):
        try:
            at[kind] = float(eval(code, {"__builtins__": {}}, {s["name"]: s[kind] for s in specs}))  # noqa: S307
        except (ZeroDivisionError, OverflowError, ValueError):
            at[kind] = None
    r = {"trials": len(xs), "failed_trials": bad, "skipped_rows": skipped, "percentiles": q, "mean": mean,
         "at_input_means": at["mean"], "at_input_medians": at["median"],
         "flaw_gap": (mean - at["mean"]) / abs(at["mean"]) if at["mean"] else None,
         "second_seed": q2, "tail_moved": moved, "tolerance": tol,
         "stable": bool(moved) and all(v <= tol for v in moved.values()),
         "exceed": [{"over": x, "p": sum(v > x for v in xs) / len(xs)} for x in (over or [])]}
    wide = [s["name"] for s in specs if s.get("ratio", 0) > 100]
    if wide:
        r["wide_lognormal"] = wide
        r["P99.9"] = pct(xs, 0.999)
    return r


def cmd_sim(a) -> int:
    if a.n < 100:
        raise ValueError("--n must be at least 100")
    if not 0 < a.tol < 1:
        raise ValueError("--tol must be between 0 and 1")
    for x in a.over or []:
        finite(x, "--over")
    r = simulate(load(a.file), a.expr, a.n, a.seed, a.over, a.tol)
    if a.json:
        print(json.dumps(r, indent=2))
    else:
        print(f"{r['trials']} trials (seed {a.seed}) of {a.expr}")
        print("  " + "  ".join(f"{k} {v:,.4g}" for k, v in r["percentiles"].items()) + f"  mean {r['mean']:,.4g}")
        if r["at_input_means"] is not None:
            gap = f" ({r['flaw_gap']:+.1%})" if r["flaw_gap"] is not None else ""
            print(f"  formula at input means {r['at_input_means']:,.4g}, at input medians "
                  f"{r['at_input_medians']:,.4g}; simulated mean {r['mean']:,.4g}{gap} (flaw of averages)")
        for e in r["exceed"]:
            print(f"  P(result > {e['over']:,.4g}) = {e['p']:.1%}")
        moved = ", ".join(f"{k} {v:.1%}" for k, v in r["tail_moved"].items())
        print(f"  seed {a.seed + 1}: tails moved {moved}; " +
              ("stable" if r["stable"] else f"over {a.tol:.0%}: raise --n"))
        if r.get("wide_lognormal"):
            print(f"warn lognormal hi/lo over 100 for {r['wide_lognormal']}; P99.9 = {r['P99.9']:,.4g}, check it is not absurd")
    for s in r["skipped_rows"]:
        print(f"warn skipped {s}", file=sys.stderr)
    if r["failed_trials"]:
        print(f"warn {r['failed_trials']} trials failed (division by zero, overflow) and were dropped", file=sys.stderr)
    return 1 if r["skipped_rows"] or r["failed_trials"] or not r["stable"] else 0


def binom_two_sided(k: int, n: int, p: float) -> float:
    """Exact two-sided binomial p: total probability of outcomes no likelier than k."""
    pmf = [math.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(n + 1)]
    return min(1.0, sum(x for x in pmf if x <= pmf[k] * (1 + 1e-9)))


def calibrate(rows: list[dict], nominal: float = 0.9) -> dict:
    ints, probs, skipped = [], [], 0
    for row in rows:
        lo, hi, act = num(row.get("lo")), num(row.get("hi")), num(row.get("actual"))
        p, out = num(row.get("p")), num(row.get("outcome"))
        used = False
        if None not in (lo, hi, act) and all(math.isfinite(x) for x in (lo, hi, act)) and lo <= hi:
            ints.append(lo <= act <= hi)
            used = True
        if p is not None and out in (0.0, 1.0) and 0 <= p <= 1:
            probs.append((p, int(out)))
            used = True
        skipped += not used
    r = {"skipped_rows": skipped, "nominal": nominal}
    if ints:
        k, n = sum(ints), len(ints)
        pv = binom_two_sided(k, n, nominal)
        lab = ("overconfident (ranges too narrow)" if k / n < nominal and pv < 0.05 else
               "underconfident (ranges too wide)" if k / n > nominal and pv < 0.05 else
               "consistent with calibrated" if n >= 10 else "thin (under 10 ranges)")
        r["intervals"] = {"n": n, "hits": k, "rate": k / n, "p": pv, "label": lab}
    if probs:
        n = len(probs)
        brier = sum((p - o) ** 2 for p, o in probs) / n
        conf = [max(p, 1 - p) for p, _ in probs]
        right = sum((p >= 0.5) == bool(o) for p, o in probs if p != 0.5)
        decided = sum(p != 0.5 for p, _ in probs)
        exp_right = sum(c for (p, _), c in zip(probs, conf) if p != 0.5)
        var = sum(c * (1 - c) for (p, _), c in zip(probs, conf) if p != 0.5)
        z = (right - exp_right) / math.sqrt(var) if var > 0 else 0.0
        pv = math.erfc(abs(z) / math.sqrt(2))
        acc = right / decided if decided else None
        mc = exp_right / decided if decided else None
        lab = ("thin (under 10 answers)" if decided < 10 else
               "overconfident" if z < 0 and pv < 0.05 else
               "underconfident" if z > 0 and pv < 0.05 else "consistent with calibrated")
        r["probabilities"] = {"n": n, "brier": brier, "brier_coinflip": 0.25, "mean_confidence": mc,
                              "accuracy": acc, "p": pv, "label": lab}
    if not ints and not probs:
        raise ValueError("no usable rows: need lo,hi,actual and/or p,outcome (0/1) columns")
    return r


def cmd_calibrate(a) -> int:
    if not 0 < a.nominal < 1:
        raise ValueError("--nominal must be between 0 and 1")
    r = calibrate(load(a.file), a.nominal)
    if a.json:
        print(json.dumps(r, indent=2))
    else:
        if "intervals" in r:
            i = r["intervals"]
            print(f"ranges: {i['hits']}/{i['n']} contain the actual ({i['rate']:.0%} vs nominal {a.nominal:.0%}), "
                  f"exact binomial p {i['p']:.3g}: {i['label']}")
        if "probabilities" in r:
            q = r["probabilities"]
            acc = f"{q['accuracy']:.0%}" if q["accuracy"] is not None else "n/a"
            mc = f"{q['mean_confidence']:.0%}" if q["mean_confidence"] is not None else "n/a"
            print(f"probabilities: {q['n']} answers, Brier {q['brier']:.3f} (0.25 = always 50%), "
                  f"mean confidence {mc} vs right {acc}, p {q['p']:.3g}: {q['label']}")
    if r["skipped_rows"]:
        print(f"warn skipped {r['skipped_rows']} rows with no usable range or probability", file=sys.stderr)
    labs = [r[k]["label"] for k in ("intervals", "probabilities") if k in r]
    return 1 if any(l.startswith(("over", "under")) for l in labs) else 0


def betacf(a: float, b: float, x: float) -> float:
    """Continued fraction for the regularized incomplete beta (modified Lentz)."""
    tiny, c, d = 1e-300, 1.0, 1 - (a + b) * x / (a + 1)
    d = 1 / (d if abs(d) > tiny else tiny)
    h = d
    for m in range(1, 300):
        for num_ in (m * (b - m) * x / ((a + 2 * m - 1) * (a + 2 * m)),
                     -(a + m) * (a + b + m) * x / ((a + 2 * m) * (a + 2 * m + 1))):
            d = 1 + num_ * d
            d = 1 / (d if abs(d) > tiny else tiny)
            c = 1 + num_ / c
            c = c if abs(c) > tiny else tiny
            h *= d * c
        if abs(d * c - 1) < 1e-12:
            break
    return h


def beta_cdf(x: float, a: float, b: float) -> float:
    if x <= 0:
        return 0.0
    if x >= 1:
        return 1.0
    lb = math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b) + a * math.log(x) + b * math.log(1 - x)
    if x < (a + 1) / (a + b + 2):
        return math.exp(lb) * betacf(a, b, x) / a
    return 1 - math.exp(lb) * betacf(b, a, 1 - x) / b


def beta_ppf(q: float, a: float, b: float) -> float:
    lo, hi = 0.0, 1.0
    for _ in range(100):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if beta_cdf(mid, a, b) < q else (lo, mid)
    return (lo + hi) / 2


def rate(hits: int, misses: int, prior_lo: float | None = None, prior_hi: float | None = None) -> dict:
    a0, b0 = beta_from_range(prior_lo, prior_hi) if prior_lo is not None else (1.0, 1.0)
    a, b = a0 + hits, b0 + misses
    r = {"hits": hits, "misses": misses, "prior": [a0, b0], "posterior": [a, b], "mean": a / (a + b),
         "P5": beta_ppf(0.05, a, b), "P50": beta_ppf(0.5, a, b), "P95": beta_ppf(0.95, a, b)}
    if hits == 0:
        r["succession"] = 1 / (hits + misses + 2)
    return r


def cmd_rate(a) -> int:
    if a.hits < 0 or a.misses < 0:
        raise ValueError("--hits and --misses must be 0 or more")
    if (a.prior_lo is None) != (a.prior_hi is None):
        raise ValueError("--prior-lo and --prior-hi go together")
    if a.prior_lo is not None:
        finite(a.prior_lo, "--prior-lo"); finite(a.prior_hi, "--prior-hi")
        if not 0 <= a.prior_lo < a.prior_hi <= 1:
            raise ValueError("--prior-lo and --prior-hi need 0 <= lo < hi <= 1")
    r = rate(a.hits, a.misses, a.prior_lo, a.prior_hi)
    if a.json:
        print(json.dumps(r, indent=2))
        return 0
    pa, pb = r["prior"]
    print(f"{a.hits} hits / {a.hits + a.misses} tries; prior Beta({pa:.3g}, {pb:.3g}) -> posterior "
          f"Beta({r['posterior'][0]:.3g}, {r['posterior'][1]:.3g})")
    print(f"  rate mean {r['mean']:.2%}, 90% interval {r['P5']:.2%} to {r['P95']:.2%} (median {r['P50']:.2%})")
    if "succession" in r:
        print(f"  no hits yet: rule of succession gives {r['succession']:.2%}, not zero")
    return 0


def _qlin(xs, p):
    s = sorted(xs)
    if not s:
        return None
    h = (len(s) - 1) * p
    lo = math.floor(h)
    return s[lo] + (s[min(lo + 1, len(s) - 1)] - s[lo]) * (h - lo)


def t_crit(conf, df):
    """Two-sided critical value of Student's t: 0.90 and 29 degrees of freedom give 1.699."""
    x = beta_ppf(conf, 0.5, df / 2)
    return math.sqrt(df * x / (1 - x)) if x < 1 else math.inf


def cod_ci(ratios, spread=None, conf=0.90):
    """Confidence interval for the coefficient of dispersion (Bonett and Seier 2006, by the steps of the IAAO standard).
    `spread` holds the ratios the width is taken from when `ratios` were trimmed first: a trimmed sample looks more even
    than the sales it came from. None under 6 ratios or when they are all equal."""
    n = len(ratios)
    if n < 6:
        return None
    unit = statistics.median(ratios)
    v = sorted(x / unit for x in ratios)  # the median ratio is 1 from here on
    w = [x / unit for x in spread] if spread else v
    mid, mean = statistics.median(w), sum(w) / len(w)
    tau, dev = (sum(abs(x - m) for x in u) / len(u) for u, m in ((v, 1), (w, mid)))
    if not tau:
        return None
    delta = (mean - mid) / dev
    lo = max(1, round((n + 1) / 2 - math.sqrt(n)))
    se_med = math.log(v[n - lo] / v[lo - 1]) / 4
    se_dev = math.sqrt(max(statistics.variance(w) / dev ** 2 + delta ** 2 - 1, 0) / n)
    if not se_med + se_dev:
        return None
    k = math.sqrt(max(se_med ** 2 + se_dev ** 2 - 2 * delta * se_med / math.sqrt(n), 0)) / (se_med + se_dev)
    z = k * (t_crit(conf, n - 1) if n < 30 else statistics.NormalDist().inv_cdf(0.5 + conf / 2))
    lo = max(1, round((n + 1) / 2 - z * math.sqrt(n) / 2))
    c = 100 * n / (n - 1) * tau
    return [c * math.exp(-z * se_dev) / v[n - lo], c * math.exp(z * se_dev) / v[lo - 1]]


def redraw_errors(rows, trim, log_trim, redraws, most=1000):
    """Standard errors of the PRB and the PRD by redrawing the sales with replacement and trimming each draw anew. The plain
    regression error is too small here: it takes one spread for cheap and dear homes, and the trim as given."""
    rows, rng = sorted(rows), random.Random(0)
    m = min(len(rows), most)  # of more sales, draws of `most` and the error shrunk to match
    draws = [ratio_study(rng.choices(rows, k=m), trim, log_trim, redraws=0) for _ in range(redraws)]
    vals = [[d[key] for d in draws if key in d] for key in ("prb", "prd")]
    return [statistics.stdev(v) * math.sqrt(m / len(rows)) if len(v) > 1 else None for v in vals]


def ratio_study(pairs, trim=1.5, log_trim=False, conf=0.90, redraws=100):
    """IAAO ratio study on (assessed, sale) pairs. Returns a dict of statistics, with their intervals at `conf`; without
    `redraws` only the median, mean, weighted mean, COD, PRD and PRB."""
    rows = whole = [(av, sp) for av, sp in pairs if av is not None and sp is not None and av > 0 and sp > 0]
    out = {"n_in": len(rows), "trimmed": 0}
    spread = None
    if trim and rows:
        f = (lambda r: math.log(r)) if log_trim else (lambda r: r)
        t = [f(av / sp) for av, sp in rows]
        q1, q3 = _qlin(t, 0.25), _qlin(t, 0.75)
        lo, hi = q1 - trim * (q3 - q1), q3 + trim * (q3 - q1)
        kept = [p for p, v in zip(rows, t) if lo <= v <= hi]
        out["trimmed"] = len(rows) - len(kept)
        rows = kept
        # the COD's width counts the trimmed sales too, but moved in to 6 IQR: one deed for a dollar would drown it
        far = max(trim, 6) * (q3 - q1)
        spread = [min(max(v, q1 - far), q3 + far) for v in t]
        spread = [math.exp(v) for v in spread] if log_trim else spread
    n = len(rows)
    out["n"] = n
    if n < 2:
        return out
    r = [av / sp for av, sp in rows]
    med = statistics.median(r)
    mean = sum(r) / n
    wmean = sum(av for av, _ in rows) / sum(sp for _, sp in rows)
    out.update(median=med, mean=mean, weighted_mean=wmean,
               cod=100 * sum(abs(x - med) for x in r) / n / med, prd=mean / wmean)
    # PRB: regress (r - med)/med on log2 of a value proxy that weights sale and AV/median equally.
    proxy = [0.5 * sp + 0.5 * av / med for av, sp in rows]
    x = [math.log2(v) for v in proxy]
    y = [(v - med) / med for v in r]
    mx, my = sum(x) / n, sum(y) / n
    sxx = sum((a - mx) ** 2 for a in x)
    if sxx > 0:
        b = sum((a - mx) * (c - my) for a, c in zip(x, y)) / sxx
        out["prb"] = b
    if not redraws:
        return out
    out["conf"] = conf
    out["median_ci95"] = median_ci(r)
    out["median_ci"] = median_ci(r, conf)
    out["cod_ci"] = cod_ci(r, spread, conf)
    if n >= 6:
        crit = t_crit(conf, n - 2)
        for key, err in zip(("prb", "prd"), redraw_errors(whole, trim, log_trim, redraws)):
            if key in out and err is not None:
                out[key + "_ci"] = [out[key] - crit * err, out[key] + crit * err]
    if sxx > 0:
        if n > 2:
            se = math.sqrt(sum((c - my - b * (a - mx)) ** 2 for a, c in zip(x, y)) / (n - 2) / sxx)
            out["prb_ci95"] = [b - 1.96 * se, b + 1.96 * se]
            if n >= 6:
                out["prb_ci_plain"] = [b - crit * se, b + crit * se]  # as in the standard's example
    # VEI: median ratio of top vs bottom quantile group of the proxy.
    if n >= 20:
        k = 2 if n <= 50 else 4 if n <= 500 else 10
        order = [v for _, v in sorted(zip(proxy, r))]
        # IAAO 2026 Appendix E.5 default (R7): group i ends at floor((n - 1) * i / k + 1).
        b = [0] + [math.floor((n - 1) * i / k + 1) for i in range(1, k)] + [n]
        g = [order[b[i]:b[i + 1]] for i in range(k)]
        out["vei_groups"] = k
        out["vei"] = 100 * (statistics.median(g[-1]) - statistics.median(g[0])) / med
        # Appendix E step 6: SE of each end group's median from its log ratios, back to raw scale, combined.
        se = []
        for grp in (g[0], g[-1]):
            if len(grp) < 2:
                break
            se_ln = math.sqrt(math.pi / 2) * statistics.stdev([math.log(v) for v in grp]) / math.sqrt(len(grp))
            se.append(statistics.median(grp) * se_ln)
        if len(se) == 2:
            h = statistics.NormalDist().inv_cdf(0.5 + conf / 2) * 100 * math.hypot(*se) / med
            out["vei_ci"] = [out["vei"] - h, out["vei"] + h]
            out["vei_conf"] = conf
    return out


def median_ci(vals, conf=0.95):
    """IAAO interval for a median from the ranks: the binomial one between two ranks up to 30 values (Appendix D.4), the
    same rank from both ends above that (D.2). None under 6, or when that few values cannot reach `conf`."""
    v = sorted(vals)
    n = len(v)
    if n < 6:
        return None
    if n > 30:
        j = math.ceil(statistics.NormalDist().inv_cdf(0.5 + conf / 2) * math.sqrt(n) / 2 + (0 if n % 2 else 0.5))
        lo = max(1, n // 2 + 1 - j)
        return [v[lo - 1], v[n - lo]]
    tail, below, j = (1 - conf) / 2, 0.0, 0
    while below + math.comb(n, j) / 2 ** n <= tail:
        below += math.comb(n, j) / 2 ** n
        j += 1
    if not j:
        return None
    w = (tail - below) * 2 ** n / math.comb(n, j)
    return [(1 - w) * v[j - 1] + w * v[j], (1 - w) * v[n - j] + w * v[n - j - 1]]


def price_tiers(pairs, k=10):
    """Sale-price quantile cut points and the median ratio inside each tier: the same-price baseline."""
    ps = sorted(sp for _, sp in pairs)
    cuts = [ps[int(len(ps) * i / k)] for i in range(1, k)]
    tiers = {}
    for av, sp in pairs:
        tiers.setdefault(bisect.bisect(cuts, sp), []).append(av / sp)
    return cuts, {t: statistics.median(v) for t, v in tiers.items()}


def tier_relative(pairs, cuts, base):
    """Each sale's ratio over the median ratio of its price tier county-wide; median and CI of that.
    Under 1 with a CI below 1: appraised low even against sales at the same price, not just regressivity."""
    rel = [av / sp / base[bisect.bisect(cuts, sp)] for av, sp in pairs]
    if not rel:
        return {}
    return {"tier_rel": statistics.median(rel) - 1, "tier_rel_ci95": [x - 1 for x in median_ci(rel)] if median_ci(rel) else None}


def ratio_verdict(s, cod_hi=15.0, cod_lo=5.0):
    """(ranges missed, ranges not settled). A sample's number is an indicator, not proof (IAAO 2026, 11.1.2 and 11.2): a
    range is missed only when the whole interval lies outside it."""
    n, missed, unsure = s.get("n", 0), [], []
    if n < 2:
        return [], ["too few sales for a ratio study"]
    conf = s.get("conf", s.get("vei_conf", 0.90))

    def judge(name, key, lo, hi, fmt, below, above):
        if key not in s or lo <= s[key] <= hi:
            return
        ci = s.get(key + "_ci")
        text = f"{name} {fmt.format(s[key])} outside {lo:g} to {hi:g}"
        span = f"{100 * conf:g}% interval {fmt.format(ci[0])} to {fmt.format(ci[1])}" if ci else "no interval"
        if ci and ci[0] <= hi and ci[1] >= lo:
            unsure.append(f"{text}, but its {span} reaches the range: not proven on {n} sales")
        elif not ci and (n < 6 or key != "cod"):  # a COD without one from 6 sales up: all ratios are the same
            unsure.append(f"{text}, but {n} sales are too few for a {100 * conf:g}% interval")
        else:
            missed.append(f"{text} ({below if s[key] < lo else above}; {span})")

    judge("level: median ratio", "median", 0.90, 1.10, "{:.3f}", "low", "high")
    judge("uniformity: COD", "cod", cod_lo, cod_hi, "{:.1f}", "suspect sales chasing or non-representative sales", "uneven")
    judge("vertical: PRB", "prb", -0.05, 0.05, "{:+.3f}", "regressive", "progressive")
    judge("vertical: VEI", "vei", -10, 10, "{:+.1f}%", "regressive", "progressive")
    judge("vertical: PRD", "prd", 0.98, 1.03, "{:.3f}", *(f"{way}, but IAAO is retiring PRD: prefer VEI and PRB"
                                                             for way in ("progressive", "regressive")))
    if n < 20:
        unsure.append(f"only {n} sales: VEI needs 20, treat every statistic as rough")
    return missed, unsure


def ratio_flags(s, cod_hi=15.0, cod_lo=5.0):
    return ratio_verdict(s, cod_hi, cod_lo)[0]


def cmd_ratio(a) -> int:
    if not 0 < a.conf < 1:
        raise ValueError("--conf must be between 0 and 1")
    rows = load(a.file)
    if not rows:
        raise ValueError(f"{a.file}: no rows")
    groups = {}
    for row in rows:
        groups.setdefault(row.get(a.by, "") if a.by else "all", []).append((num(row.get(a.value)), num(row.get(a.price))))
    res = {}
    bad = False
    tiers = None
    if a.by and a.tiers:
        allp = [(av, sp) for g in groups.values() for av, sp in g if av and sp and av > 0 and sp > 0]
        whole = ratio_study(allp, a.trim, a.log_trim, redraws=0)
        r = sorted(av / sp for av, sp in allp)
        lo, hi = (_qlin(r, 0.25), _qlin(r, 0.75)) if a.trim else (0, 0)
        fence = (lo - a.trim * (hi - lo), hi + a.trim * (hi - lo)) if a.trim else (-math.inf, math.inf)
        kept = [p for p in allp if fence[0] <= p[0] / p[1] <= fence[1]]
        if whole.get("n", 0) >= 2 * a.tiers:
            tiers = price_tiers(kept, a.tiers) + (fence,)
    for gname in sorted(groups):
        s = ratio_study(groups[gname], a.trim, a.log_trim, a.conf)
        if tiers:
            cuts, base, fence = tiers
            gp = [(av, sp) for av, sp in groups[gname] if av and sp and av > 0 and sp > 0 and fence[0] <= av / sp <= fence[1]]
            s.update(tier_relative(gp, cuts, base))
        if a.quantile:
            qp = [(math.log(sp), av / sp) for av, sp in groups[gname] if av and sp and av > 0 and sp > 0]
            if len(qp) >= 20:
                s["quantile_slopes"] = {t: qreg_line([x for x, _ in qp], [r for _, r in qp], t)[1] * math.log(2)
                                        for t in (0.1, 0.5, 0.9)}
        s["flags"], s["unsettled"] = ratio_verdict(s, a.cod_max, a.cod_min)
        bad = bad or bool(s["flags"])
        res[gname] = s
    few = sum(s["n"] < 2 for s in res.values())
    code = 2 if few == len(res) else 1 if bad else 0
    if a.json:
        print(json.dumps(res, indent=2))
        return code
    for gname, s in res.items():
        print(f"[{gname}] {s['n']} sales ({s['trimmed']} trimmed of {s['n_in']})")
        dropped = len(groups[gname]) - s["n_in"]
        if dropped:
            print(f"  {dropped} rows dropped: blank, zero, negative or non-numeric value or price")
        if s.get("n", 0) >= 2:
            line = (f"  median {s['median']:.3f}  mean {s['mean']:.3f}  weighted {s['weighted_mean']:.3f}  "
                    f"COD {s['cod']:.1f}  PRD {s['prd']:.3f}")
            if "prb" in s:
                line += f"  PRB {s['prb']:+.3f}"
            if "vei" in s:
                line += f"  VEI {s['vei']:+.1f}% ({s['vei_groups']} groups)"
                if "vei_ci" in s:
                    line += f" CI ({s['vei_ci'][0]:+.1f}, {s['vei_ci'][1]:+.1f})"
            print(line)
            if s.get("quantile_slopes"):
                qs = s["quantile_slopes"]
                print("  ratio change per doubling of price at ratio quantiles: "
                      + "  ".join(f"q{int(t * 100)} {v:+.3f}" for t, v in qs.items())
                      + ("  (slopes differ: the spread of ratios changes with price, which PRB and VEI at the middle miss)" if max(qs.values()) - min(qs.values()) > 0.05 else ""))
            spans = [f"{name} {s[key][0]:{fmt}} to {s[key][1]:{fmt}}" for name, key, fmt in (
                ("median", "median_ci", ".3f"), ("COD", "cod_ci", ".1f"), ("PRD", "prd_ci", ".3f"), ("PRB", "prb_ci", "+.3f")) if s.get(key)]
            if spans:
                print(f"  {100 * s['conf']:g}% intervals: {', '.join(spans)}")
            if s.get("tier_rel") is not None:
                c = s.get("tier_rel_ci95")
                sig = c and (c[1] < 0 or c[0] > 0)
                print(f"  vs same-price sales overall: {s['tier_rel']:+.1%}" + (f" (CI {c[0]:+.1%} to {c[1]:+.1%})" if c else "")
                      + ("" if sig else " - not distinguishable from price tier"))
        for f in s["flags"]:
            print(f"  ! {f}")
        for f in s["unsettled"]:
            print(f"  ? {f}")
        if not s["flags"] and s["n"] >= 2:
            print("  no IAAO range is provably missed; more sales would settle the lines above" if s["unsettled"]
                  else "  meets IAAO level, uniformity and vertical equity ranges")
    if len(res) > 1:
        miss = sum(bool(s["flags"]) for s in res.values())
        rest = sum(bool(s["unsettled"]) and not s["flags"] for s in res.values()) - few
        print(f"{len(res)} groups: {miss} miss a range, {rest} not settled, {len(res) - miss - rest - few} meet all"
              + (f", {few} have too few sales" if few else ""))
    if code == 2:
        print("nothing to judge: a ratio study needs 2 usable sales")
    return code


def conformal_q(scores, alpha):
    n = len(scores)
    k = math.ceil((n + 1) * (1 - alpha))
    if k > n:
        return math.inf
    return sorted(scores)[k - 1]


def rolling_q(cal, new, alpha, window=0, min_group=100, lag=60, gamma=0.0):
    """Half-width for each new row from the scores its own group had published by then (doi 10.2139/ssrn.7460013).

    cal and new hold (date or None, group, score or None). Undated rows use all of cal. Dated ones are
    recalibrated each month on rows (new ones included) at least `lag` days older than the month, the latest
    `window` per group plus any others dated the same day as the oldest of them. A group under min_group rows borrows the overall scores. gamma > 0 is adaptive conformal
    inference: a group whose published months missed too often gets a stricter level, and the reverse.
    Returns (one width per new row, the groups that borrowed)."""
    pool = {}
    for d, g, s in list(cal) + [r for r in new if r[0] is not None]:
        if s is not None:
            for key in {("g", g), ("all",)}:
                pool.setdefault(key, []).append((d or date.min, s))
    for v in pool.values():
        v.sort()
    months = {}
    for i, r in enumerate(new):
        months.setdefault(r[0].replace(day=1) if r[0] else None, []).append(i)
    out, borrowed, level, sent, prev = [None] * len(new), set(), {}, {}, date.min
    for m in sorted(months, key=lambda x: x or date.min):
        cut = date.fromordinal(max(1, m.toordinal() - lag)) if m else None
        def scores(key):
            v = pool.get(key, [])
            v = v[:bisect.bisect_left(v, (cut,))] if cut else v
            start = max(0, len(v) - window) if window else 0
            if start:  # rows sharing the oldest date all count: any cut among them would depend on score or file order
                start = bisect.bisect_left(v, (v[start][0],))
            return [s for _, s in v[start:]]
        if gamma and cut:
            for g, seen in sent.items():
                miss = [x for d, x in seen if prev <= d < cut]
                if len(miss) >= 20:
                    lv = level.get(g, alpha) + gamma * (alpha - sum(miss) / len(miss))
                    level[g] = min(max(lv, 0.001), 0.5)
            prev = cut
        width = {}
        for i in months[m]:
            d, g, s = new[i]
            if g not in width:
                x = scores(("g", g))
                if len(x) < min_group:
                    x = scores(("all",))
                    borrowed.add(g)
                q = conformal_q(x, alpha)
                if gamma and x and not math.isinf(q):
                    # a stricter level than the rows can carry stops at the largest score, never at infinity
                    q = sorted(x)[min(max(math.ceil((len(x) + 1) * (1 - level.get(g, alpha))), 1), len(x)) - 1]
                width[g] = q
            out[i] = width[g]
            if s is not None and d and not math.isinf(width[g]):
                sent.setdefault(g, []).append((d, s > width[g]))
    return out, borrowed


def _day(v):
    try:
        return date.fromisoformat(str(v or "").strip()[:10])
    except ValueError:
        return None


def near_errors(errs, pts, new_pts, k, prior=10):
    """Where each row's neighbours were off, and by how much they disagree (idea: Sen and Saha, arXiv:2610.10168, who krige the
    calibration errors in turn; a median needs no covariance and did as well on house prices).
    errs and pts are the calibration rows' errors and places in km. Returns (errors left, spread) of the calibration rows and [(shift, spread)] of the new ones:
    a calibration row's own error is never among its neighbours'; spread is their mean miss from their median, joined by
    `prior` misses of the average size."""
    n = len(errs)
    near = knn(list(pts) + list(new_pts), min(k, n - 1), keep=[True] * n + [False] * len(new_pts))
    mid = [statistics.median(errs[j] for j in nn) for nn in near]
    left = [e - m for e, m in zip(errs, mid)]
    usual = max(sum(map(abs, left)) / n, 1e-12)
    spread = [(sum(abs(errs[j] - m) for j in nn) + prior * usual) / (len(nn) + prior) for nn, m in zip(near, mid)]
    return left, spread[:n], list(zip(mid[n:], spread[n:]))


def one_deal(ys, misses):
    """(value, rows) when ten or more rows, 1% of all, carry the same value and are missed by five times the usual miss: one price written
    on every house of a package, a cap, a filler. A run of them bends the ranges of a whole area."""
    usual = statistics.median(misses)
    for v, n in Counter(ys).most_common():
        if n < max(10, len(ys) / 100):
            return None
        if statistics.median(m for y, m in zip(ys, misses) if y == v) > 5 * usual:
            return v, n


def cmd_conformal(a) -> int:
    if not 0 < a.alpha < 1:
        raise ValueError("--alpha must be between 0 and 1")
    if bool(a.lo) != bool(a.hi):
        raise ValueError("--lo and --hi go together (conformalized quantile regression)")
    if not (a.pred or a.lo):
        raise ValueError("give --pred, or --lo and --hi")
    local = a.per_group or a.date
    if a.near is not None and (a.near < 2 or not (a.lat and a.lon and a.pred) or a.lo):
        raise ValueError("--near needs --lat, --lon and --pred, and 2 or more neighbours")
    if local and (a.lat or a.lon):
        raise ValueError("--per-group and --date do not combine with --lat/--lon")
    if local and not a.new:
        raise ValueError("--per-group and --date need --new")
    if a.per_group and not a.by:
        raise ValueError("--per-group needs --by")
    if a.feedback and not a.date:
        raise ValueError("--feedback needs --date")
    if a.window < 1 or a.min_group < 1 or not 0 <= a.lag <= 36500 or not 0 <= a.feedback <= 1:
        raise ValueError("--window and --min-group must be 1 or more, --lag 0 to 36500 days, --feedback 0 to 1")
    tf = (lambda v: math.log(v)) if a.relative else (lambda v: v)
    def pred_of(r):
        if a.lo:
            lo, hi = num(r.get(a.lo)), num(r.get(a.hi))
            return None if lo is None or hi is None else (lo, hi)
        p = num(r.get(a.pred))
        return None if p is None else (p, p)
    if bool(a.lat) != bool(a.lon):
        raise ValueError("--lat and --lon go together")
    def xy(r):
        la, lo = num(r.get(a.lat)), num(r.get(a.lon))
        return None if la is None or lo is None else _km_xy(la, lo, 0.0 if lat0 is None else lat0)
    lat0 = None
    cal = load(a.calib)
    if a.lat:
        ls = [num(r.get(a.lat)) for r in cal if num(r.get(a.lat)) is not None]
        lat0 = sum(ls) / len(ls) if ls else 0.0
    def score(y, p):
        # CQR score (arXiv:1905.03222): signed distance outside [lo, hi]; plain |y - p| when lo == hi.
        return max(tf(p[0]) - tf(y), tf(y) - tf(p[1])) if a.lo else abs(tf(y) - tf(p[0]))
    def dated(r, s):
        d = _day(r.get(a.date)) if a.date else None
        return None if a.date and d is None else (d, r.get(a.by, "") if a.per_group else "all", s)
    sc, sxy, past, errs, ys = [], [], [], [], []
    for r in cal:
        y, p = num(r.get(a.target)), pred_of(r)
        if y is None or p is None or (a.lat and xy(r) is None):
            continue
        if a.lat:
            sxy.append(xy(r))
        if a.relative and (y <= 0 or p[0] <= 0):
            raise ValueError("--relative needs positive target and prediction")
        sc.append(score(y, p))
        errs.append(tf(y) - tf(p[0])); ys.append(y)
        past.append(dated(r, sc[-1]))
    if len(sc) < 2:
        raise ValueError("calibration file has fewer than 2 usable rows")
    q = conformal_q(sc, a.alpha)
    rows, moved = load(a.new) if a.new else [], {}
    if a.near:
        at = [i for i, r in enumerate(rows) if pred_of(r) is not None and xy(r) is not None]
        if a.relative and any(pred_of(rows[i])[0] <= 0 for i in at):
            raise ValueError("--relative needs positive target and prediction")
        left, spread, places = near_errors(errs, sxy, [xy(rows[i]) for i in at], a.near)
        q_near = conformal_q([abs(e) / s for e, s in zip(left, spread)], a.alpha)
        moved = {i: (m, q_near * s) for i, (m, s) in zip(at, places)}
    res = {"n_calib": len(sc), "alpha": a.alpha, "q": q, "relative": a.relative, "cqr": bool(a.lo),
           "coverage_bounds": [1 - a.alpha, min(1.0, 1 - a.alpha + 1 / (len(sc) + 1))]}
    deal = one_deal(ys, sc)
    if deal:
        res["warning_same_value"] = f"{deal[1]} calibration rows share the value {deal[0]:.12g} and are missed by far: if that is one deal or a filler, take them out"
    if a.near:
        res["near"], res["q_near_mean"] = min(a.near, len(sc) - 1), q_near * sum(spread) / len(spread)
        res["median_miss"], res["median_miss_near"] = statistics.median(map(abs, errs)), statistics.median(map(abs, left))
    if math.isinf(q):
        res["warning"] = f"need at least {math.ceil(1 / a.alpha) - 1} calibration rows for alpha {a.alpha}"
    def local_q(pt):
        # Spatially weighted split conformal (arXiv:2312.06531; weighted conformal, Tibshirani et al. 2019):
        # calibration scores weighted by a Gaussian kernel of distance, the new row itself at +inf.
        w = [math.exp(-(((pt[0] - x) ** 2 + (pt[1] - y) ** 2) / a.bandwidth ** 2)) for x, y in sxy]
        tot = sum(w) + 1.0
        acc = 0.0
        for s_, wi in sorted(zip(sc, w)):
            acc += wi
            if acc / tot >= 1 - a.alpha:
                return s_, sum(w) ** 2 / max(sum(v * v for v in w), 1e-300)
        return math.inf, sum(w) ** 2 / max(sum(v * v for v in w), 1e-300)
    def band(p, qq=None):
        qq = q if qq is None else qq
        return (p[0] * math.exp(-qq), p[1] * math.exp(qq)) if a.relative else (p[0] - qq, p[1] + qq)
    if a.new:
        hits, tot, groups = 0, 0, {}
        out = []
        thin_eff = 0
        widths, months = {}, {}
        if local:
            if a.date and not any(past):
                raise ValueError(f"no calibration row has a date (YYYY-MM-DD) in column {a.date}")
            ask, at = [], []
            for i, r in enumerate(rows):
                p, y = pred_of(r), num(r.get(a.target))
                if a.relative and p is not None and (p[0] <= 0 or (y is not None and y <= 0)):
                    raise ValueError("--relative needs positive target and prediction")
                row = None if p is None else dated(r, None if y is None else score(y, p))
                if row:
                    ask.append(row); at.append(i)
            qs, borrowed = rolling_q([x for x in past if x], ask, a.alpha, a.window if a.date else 0,
                                     min(a.min_group, a.window) if a.date else a.min_group, a.lag, a.feedback)
            if rows and not at:
                raise ValueError("no row of --new has both a prediction and a date")
            widths = {i: q_ for i, q_ in zip(at, qs) if not math.isinf(q_)}
            res["per_group"], res["borrowed_groups"] = a.per_group, sorted(map(str, borrowed)) if a.per_group else []
            res["rows_without_interval"] = len(rows) - len(widths)
            if len(widths) < len(at):
                res["warning"] = f"{len(at) - len(widths)} rows have too few earlier rows for alpha {a.alpha}: no interval"
        for i, r in enumerate(rows):
            p = pred_of(r) if not local or i in widths else None
            qq = widths.get(i)
            if a.near:
                shift, qq = moved.get(i, (None, None))
                p = None if shift is None else (p[0] * math.exp(shift),) * 2 if a.relative else (p[0] + shift,) * 2
                r = {**r, "moved": p and p[0]}
            elif a.lat and p is not None:
                pt = xy(r)
                if pt is None:
                    p = None
                else:
                    qq, neff = local_q(pt)
                    thin_eff += neff < 1 / a.alpha
            lo, hi = band(p, qq) if p is not None else (None, None)
            r = dict(r); r["lo"], r["hi"] = lo, hi
            out.append(r)
            y = num(r.get(a.target)) if a.target in r else None
            if y is not None and p is not None:
                h = lo <= y <= hi
                hits += h; tot += 1
                g = groups.setdefault(r.get(a.by, "") if a.by else "all", [0, 0])
                g[0] += h; g[1] += 1
                if a.date:
                    g = months.setdefault(str(r[a.date]).strip()[:7], [0, 0])
                    g[0] += h; g[1] += 1
        months = {k: h / t for k, (h, t) in months.items() if t >= 20}
        if months:
            k = min(months, key=months.get)
            res["worst_month"] = {"month": k, "coverage": months[k], "of": len(months)}
        if a.lat and not a.near:
            res["spatial_bandwidth_km"] = a.bandwidth
            res["rows_thin_neighbourhood"] = thin_eff
            if thin_eff:
                res["warning_thin"] = f"{thin_eff} rows have fewer than {1 / a.alpha:.0f} effective calibration rows nearby: widen --bandwidth"
        if tot:
            res["coverage"] = hits / tot
            res["n_test"] = tot
            res["by_group"] = {k: {"coverage": h / t, "n": t} for k, (h, t) in sorted(groups.items())}
        if a.out:
            with open(a.out, "w", newline="", encoding="utf-8") as fh:
                w = csv.DictWriter(fh, fieldnames=list(out[0].keys()) if out else ["lo", "hi"])
                w.writeheader(); w.writerows(out)
    if a.json:
        print(json.dumps(res, indent=2))
    else:
        unit = "log units (x/÷ %.3f)" % math.exp(q) if a.relative and not math.isinf(q) else "units"
        what = "quantile band widened by" if a.lo else "half-width"
        print(f"{res['n_calib']} calibration rows, alpha {a.alpha}: {what} {q:.4g} {unit}")
        print(f"  guaranteed marginal coverage {res['coverage_bounds'][0]:.1%} to {res['coverage_bounds'][1]:.1%} "
              f"if new rows are exchangeable with calibration rows (no drift, same time span)")
        if "warning" in res:
            print(f"  ! {res['warning']}")
        if deal:
            print(f"  ! {res['warning_same_value']}")
        if a.near:
            print(f"  each prediction moved by the median error of its {res['near']} nearest calibration rows, half-width from their spread: {res['q_near_mean']:.4g} on average"
                  + (f", {abs(res['q_near_mean'] / q - 1):.0%} {'narrower' if res['q_near_mean'] < q else 'wider'} than without" if 0 < q < math.inf else ""))
            print(f"  half of the calibration rows are missed by {res['median_miss']:.4g} or more, by {res['median_miss_near']:.4g} once moved; coverage is then close to {1 - a.alpha:.0%}, no longer guaranteed")
        elif a.lat:
            print(f"  spatial weighting: Gaussian kernel, bandwidth {a.bandwidth} km; band width now varies by area"
                  " (half-width above is the global one)")
            if "warning_thin" in res:
                print(f"  ! {res['warning_thin']}")
        if local and a.new:
            how = (["each group on its own rows"] if a.per_group else []) + ([
                f"each month on the latest {a.window} rows at least {a.lag} days old"] if a.date else [])
            print(f"  recalibrated: {', '.join(how)}; the half-width above is the plain one, not used")
            if res["borrowed_groups"]:
                print(f"  under {a.min_group} rows at some point, borrowed the overall width: "
                      + ", ".join(res["borrowed_groups"][:10]))
            if res["rows_without_interval"]:
                print(f"  ! {res['rows_without_interval']} rows got no interval (no prediction, no date or too few earlier rows)")
        if "worst_month" in res:
            w = res["worst_month"]
            print(f"  worst month {w['month']}: {w['coverage']:.1%} (of {w['of']} months with 20+ rows)")
        if "coverage" in res:
            print(f"  test coverage {res['coverage']:.1%} on {res['n_test']} rows")
            for k, g in res["by_group"].items():
                mark = "  ! under" if g["coverage"] < 1 - a.alpha - 0.05 and g["n"] >= 20 else ""
                print(f"    {k}: {g['coverage']:.1%} (n={g['n']}){mark}")
    under = any(g["coverage"] < 1 - a.alpha - 0.05 and g["n"] >= 20 for g in res.get("by_group", {}).values())
    return 1 if under or "warning" in res else 0


def lead_table(gaps, wrong, bins=40):
    """[(smallest lead, share of pairs in the wrong order)] by rising lead: pairs sorted by the gap between their predictions, cut into
    equal bins, neighbours pooled until the share only falls."""
    o = sorted(range(len(gaps)), key=gaps.__getitem__)
    bins = max(1, min(bins, len(o) // 25))
    steps = []
    for b in range(bins):
        part = o[len(o) * b // bins:len(o) * (b + 1) // bins]
        if part:
            steps.append([gaps[part[0]], sum(wrong[i] for i in part), len(part)])
        while len(steps) > 1 and steps[-2][1] * steps[-1][2] <= steps[-1][1] * steps[-2][2]:
            _, w, n = steps.pop()
            steps[-1][1] += w; steps[-1][2] += n
    return [(g, w / n) for g, w, n in steps]


def cmd_order(a) -> int:
    """Calibration pairs instead of overlapping ranges: idea from Conformal ordering (arXiv:2610.40340). The paper holds the wrong share
    over all pairs it certifies; the closest of those pairs are then near a coin flip, so here each lead gets its own share."""
    if not 0 < a.wrong < 0.5:
        raise ValueError("--wrong must be between 0 and 0.5")
    tf = (lambda v: math.log(v)) if a.relative else (lambda v: v)
    def read(rows, cols):
        out = []
        for i, r in enumerate(rows):
            v = [num(r.get(c)) for c in cols]
            if None in v:
                continue
            if a.relative and min(v) <= 0:
                raise ValueError("--relative needs positive target and prediction")
            out.append((i, *map(tf, v)))
        return out
    rows = load(a.new)
    new = sorted(read(rows, [a.pred]), key=lambda r: -r[1])
    cal = read(load(a.calib), [a.pred, a.target])
    if len(new) < 2 or len(cal) < 20:
        raise ValueError(f"needs 2 rows to order and 20 calibration rows with {a.pred} and {a.target}; found {len(new)} and {len(cal)}")
    top, end = new[0][1], new[-1][1]
    off = lambda p: max(end - p, p - top, 0.0)
    cal.sort(key=lambda r: off(r[1]))  # a list of like rows is judged by calibration rows like them
    inside = sum(off(r[1]) == 0 for r in cal)
    like = cal[:max(100, inside)]
    if len(like) > 700:
        like = random.Random(0).sample(like, 700)
    gaps, wrong = [], []
    for (_, p, y), (_, p2, y2) in itertools.combinations(like, 2):
        if p != p2:
            gaps.append(abs(p - p2)); wrong.append(0.5 if y == y2 else float((p - p2) * (y - y2) < 0))
    if not gaps:
        raise ValueError(f"every calibration row has the same {a.pred}")
    table = lead_table(gaps, wrong)
    starts = [g for g, _ in table]
    share = lambda gap: table[max(bisect.bisect_right(starts, gap) - 1, 0)][1] if gap else 0.5
    need = next((g for g, w in table if w <= a.wrong), None)
    preds = [-r[1] for r in new]  # rising, for bisect
    out, settled, m = [], 0, len(new)
    for n, (i, p, *_) in enumerate(new):
        above = bisect.bisect_right(preds, -p - need) if need is not None else 0
        below = m - bisect.bisect_left(preds, -p + need) if need is not None else 0
        settled += below
        out.append(_beside(rows[i], rank=n + 1, rank_best=1 + above, rank_worst=m - below,
                           ahead_of_next=round(1 - share(p - new[n + 1][1]), 3) if n + 1 < m else ""))
    pairs = m * (m - 1) // 2
    res = {"rows": m, "left_out": len(rows) - m, "calibration_rows": len(like), "calibration_rows_in_range": inside, "wrong": a.wrong, "lead_needed": need, "relative": a.relative,
           "pairs": pairs, "pairs_settled": settled, "leads": [{"lead": g, "wrong": w} for g, w in table]}
    if a.out:
        with open(a.out, "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=list(dict.fromkeys(k for r in out for k in r)))
            w.writeheader(); w.writerows(out)
    if a.json:
        print(json.dumps({**res, "order": out}, indent=2))
        return 0 if settled else 1
    size = (lambda v: f"{math.exp(v) - 1:.1%}") if a.relative else (lambda v: f"{v:.4g}")
    print(f"{m} rows by {a.pred}, judged by the pairs among {len(like)} calibration rows with predictions like theirs" + (f"; {len(rows) - m} rows without a prediction left out" if len(rows) > m else ""))
    if inside < 100:
        print(f"  ! only {inside} calibration rows have a prediction between the list's lowest and highest; the {len(like)} nearest are used, so take the shares as rough")
    for goal in sorted({0.4, 0.3, 0.2, 0.1, 0.05} | {a.wrong}, reverse=True):
        g = next((g for g, w in table if w <= goal), None)
        print(f"  wrong order in at most {goal:.0%} of such pairs: " + ("no lead is enough" if g is None else f"a lead of {size(g)}" if g > min(gaps) else "any lead"))
    print(f"  {settled} of {pairs} pairs settled at {a.wrong:.0%}" + ("" if settled else ": this list has no order the predictions can vouch for"))
    print("  rank  could be   ahead of the next   " + a.pred + ("  " + a.key if a.key else ""))
    for r, (i, *_) in zip(out[:a.top], new):
        print(f"  {r['rank']:4d}  {r['rank_best']:3d} to {r['rank_worst']:<3d}  " + (f"{r['ahead_of_next']:8.0%}           " if r["ahead_of_next"] != "" else " " * 19) + f"{num(rows[i][a.pred]):.10g}" + (f"  {rows[i].get(a.key, '')}" if a.key else ""))
    if m > a.top:
        print(f"  ... {m - a.top} more (--top, or --out FILE)")
    return 0 if settled else 1


def _year_month(d):
    """(year, month) of 2010-06-15, 2010/6, 20100615, 201006 or 2010 (month 1); the month is None when it does not read."""
    m = re.match(r"(\d{4})(?:[-/. ](\d\d?)(?!\d)|(\d\d)(?:(?:\d\d)?(?!\d)|\d{4})|()$|\D|\d{3}(?!\d))", d)
    if not m:
        raise ValueError(f"date {d!r} does not read YYYY-MM-DD, YYYYMMDD or YYYY-MM")
    month = 1 if m[4] == "" else int(m[2] or m[3] or 0)
    return int(m[1]), month if 1 <= month <= 12 else None


def _period(d, by):
    y, m = _year_month(d)
    if by != "year" and m is None:
        raise ValueError(f"date {d!r} has no month from 1 to 12; --by-period year needs only the year")
    return f"{y:04d}" if by == "year" else f"{y:04d}-Q{(m - 1) // 3 + 1}" if by == "quarter" else f"{y:04d}-{m:02d}"


def _solve(A, b):
    """Gaussian elimination with partial pivoting; None if singular."""
    n = len(b)
    M = [row[:] + [b[i]] for i, row in enumerate(A)]
    for c in range(n):
        p = max(range(c, n), key=lambda r: abs(M[r][c]))
        if abs(M[p][c]) < 1e-12:
            return None
        M[c], M[p] = M[p], M[c]
        for r in range(c + 1, n):
            f = M[r][c] / M[c][c]
            for k in range(c, n + 1):
                M[r][k] -= f * M[c][k]
    x = [0.0] * n
    for r in range(n - 1, -1, -1):
        x[r] = (M[r][n] - sum(M[r][k] * x[k] for k in range(r + 1, n))) / M[r][r]
    return x


def _inverse(A):
    """Matrix inverse by Gauss-Jordan with partial pivoting; None if singular."""
    n = len(A)
    M = [row[:] + [1.0 if i == j else 0.0 for j in range(n)] for i, row in enumerate(A)]
    for c in range(n):
        p = max(range(c, n), key=lambda r: abs(M[r][c]))
        if abs(M[p][c]) < 1e-12:
            return None
        M[c], M[p] = M[p], M[c]
        d = M[c][c]
        top = M[c] = [v / d for v in M[c]]
        for r in range(n):
            f = M[r][c]
            if r != c and f:
                M[r] = [v - f * t for v, t in zip(M[r], top)]
    return [row[n:] for row in M]


def _sale_pairs(sales, by):
    """(homes, pairs, the home of each pair): each home's consecutive sales in different periods make one pair,
    (first period, second period, log change, years between)."""
    homes, pairs, ids = {}, [], []
    for hid, d, pr in sales:
        if hid not in (None, "") and d and pr and 0 < pr < math.inf:
            homes.setdefault(hid, []).append((d, pr))
    for hid, v in homes.items():
        v.sort()
        for (d1, p1), (d2, p2) in zip(v, v[1:]):
            t1, t2 = _period(d1, by), _period(d2, by)
            if t1 != t2:
                ym = [y * 12 + (m or 1) for y, m in map(_year_month, (d1, d2))]
                gap = (ym[1] - ym[0]) / 12
                pairs.append((t1, t2, math.log(p2 / p1), max(gap, 0.0)))
                ids.append(hid)
    return homes, pairs, ids


def repeat_index(sales, by="quarter", weighted=False):
    """Repeat-sales index (Bailey-Muth-Nourse; Case-Shiller interval weights with weighted=True).
    sales: (id, ISO date, price). Each home's consecutive sales in different periods make one pair.
    change_se is the standard error of each log change; noise_share is the part of the changes' variance that is that error."""
    homes, pairs, _ = _sale_pairs(sales, by)
    periods = sorted({t for p in pairs for t in p[:2]})
    out = {"pairs": len(pairs), "homes": len(homes), "periods": periods}
    if len(periods) < 2:
        return out
    col = {t: i - 1 for i, t in enumerate(periods)}  # base period = column -1 (fixed at 0)

    def fit(w):
        k = len(periods) - 1
        A = [[0.0] * k for _ in range(k)]
        b = [0.0] * k
        for (t1, t2, y, _), wi in zip(pairs, w):
            x = {}
            if col[t2] >= 0: x[col[t2]] = 1.0
            if col[t1] >= 0: x[col[t1]] = -1.0
            for i, xi in x.items():
                b[i] += wi * xi * y
                for j, xj in x.items():
                    A[i][j] += wi * xi * xj
        return A, _solve(A, b)

    w = [1.0] * len(pairs)
    A, beta = fit(w)
    if beta is None:
        out["error"] = "periods are not linked by pairs (some period has no repeat sale tying it to the rest)"
        return out
    if weighted:
        # Case-Shiller stage 2: squared residuals should grow with the time between sales; weight by 1 / fitted variance.
        # Where quick resales are the noisy ones the line slopes down and crosses zero at long gaps, so the variance never
        # goes under a tenth of the average: without that floor three pairs of 2,295 took all the weight on real sales (L-016).
        full = [0.0] + beta
        res2 = [(y - full[col[t2] + 1] + full[col[t1] + 1]) ** 2 for t1, t2, y, _ in pairs]
        gaps = [g for *_, g in pairs]
        mg = sum(gaps) / len(gaps)
        sgg = sum((g - mg) ** 2 for g in gaps)
        a1 = sum((g - mg) * r for g, r in zip(gaps, res2)) / sgg if sgg else 0.0
        a0 = sum(res2) / len(res2) - a1 * mg
        floor = max(1e-12, 0.1 * sum(res2) / len(res2))
        w2 = [1 / max(a0 + a1 * g, floor) for g in gaps]
        A2, beta2 = fit(w2)
        if beta2:
            w, A, beta = w2, A2, beta2
        out["variance_slope_per_year"] = a1
    count = {t: 0 for t in periods}
    for t1, t2, *_ in pairs:
        count[t1] += 1; count[t2] += 1
    level = [0.0] + beta
    out["index"] = {t: 100 * math.exp(level[i]) for i, t in enumerate(periods)}
    out["pairs_touching"] = count
    spare = len(pairs) - len(beta)
    inv = _inverse(A) if spare > 0 else None
    if inv:
        s2 = sum(wi * (y - level[col[t2] + 1] + level[col[t1] + 1]) ** 2 for (t1, t2, y, _), wi in zip(pairs, w)) / spare
        cov = lambda i, j: s2 * inv[i - 1][j - 1] if i and j else 0.0  # period 0 is the base, fixed at 100
        step = [b - a for a, b in zip(level, level[1:])]
        se = [math.sqrt(max(cov(i, i) + cov(i - 1, i - 1) - 2 * cov(i, i - 1), 0.0)) for i in range(1, len(level))]
        out["change"] = {t: math.exp(v) - 1 for t, v in zip(periods[1:], step)}
        out["change_se"] = dict(zip(periods[1:], se))
        swing = statistics.variance(step) if len(step) > 2 else 0.0
        out["noise_share"] = min(1.0, sum(v * v for v in se) / len(se) / swing) if swing else None
    return out


def area_index(sales, area_of, where, by="quarter", min_half=40, weights=None):
    """Repeat-sales index per area, and a total that weighs the areas by `weights` instead of by how often they trade
    (Contat and Larson 2024, repeat-sales aggregation index). For each step between two periods, an area touched by fewer
    than min_half pairs in either one joins its nearest area until the group has enough; an area without coordinates, or
    whose group still has no link between the two periods, takes the whole market. The errors cover the luck of which homes
    sold, not what joining unlike areas does. area_of: home -> area; where: area ->
    (lat, lon); weights: area -> size."""
    _, pairs, ids = _sale_pairs(sales, by)
    periods = sorted({t for p in pairs for t in p[:2]})
    names = sorted(set(area_of.values()))
    out = {"pairs": len(pairs), "periods": periods, "areas": {}}
    if len(periods) < 2:
        return out
    cells = {a: {} for a in names}  # per area: (first period, second period) -> pairs, sum and sum of squares of log changes
    half = {a: dict.fromkeys(periods, 0) for a in names}
    for (t1, t2, y, _), hid in zip(pairs, ids):
        a = area_of.get(hid)
        if a is None:
            continue
        c = cells[a].setdefault((t1, t2), [0, 0.0, 0.0])
        c[0] += 1; c[1] += y; c[2] += y * y
        half[a][t1] += 1; half[a][t2] += 1
    lat0 = statistics.fmean([p[0] for p in where.values()]) if where else 0.0
    xy = {a: _km_xy(*where[a], lat0) for a in names if a in where}
    fits = {}

    def fit(group):
        """Levels and their covariance for one group of areas; each linked set of periods has its own base."""
        if group in fits:
            return fits[group]
        cell = {}
        for a in group:
            for k, (n, s, q) in cells[a].items():
                c = cell.setdefault(k, [0, 0.0, 0.0])
                c[0] += n; c[1] += s; c[2] += q
        root = {t: t for k in cell for t in k}

        def top(t):
            while root[t] != t:
                t = root[t]
            return t
        for t1, t2 in cell:
            root[max(top(t1), top(t2))] = min(top(t1), top(t2))
        free = sorted(t for t in root if top(t) != t)
        at = {t: i for i, t in enumerate(free)}
        A, b = [[0.0] * len(free) for _ in free], [0.0] * len(free)
        for (t1, t2), (n, s, _) in cell.items():
            i, j = at.get(t1), at.get(t2)
            if i is not None:
                A[i][i] += n; b[i] -= s
            if j is not None:
                A[j][j] += n; b[j] += s
            if i is not None and j is not None:
                A[i][j] -= n; A[j][i] -= n
        inv = _inverse(A) or []
        beta = [sum(x * v for x, v in zip(row, b)) for row in inv]
        spare = sum(c[0] for c in cell.values()) - len(free)
        left = sum(c[2] for c in cell.values()) - sum(x * v for x, v in zip(beta, b))
        fits[group] = ({t: top(t) for t in root}, at, beta, inv, max(left, 0.0) / spare if spare > 0 else None)
        return fits[group]

    def step(group, t0, t1):
        """(log change, its variance per unit of residual variance, the residual variance) between two periods, or None
        when no chain of pairs links them."""
        base, at, beta, inv, s2 = fit(group)
        if t0 not in base or base.get(t1) != base[t0]:
            return None
        i, j = at.get(t0), at.get(t1)
        cov = lambda p, q: inv[p][q] if p is not None and q is not None else 0.0
        change = (beta[j] if j is not None else 0.0) - (beta[i] if i is not None else 0.0)
        return change, max(cov(i, i) + cov(j, j) - 2 * cov(i, j), 0.0), s2

    market = frozenset(names)
    level = {a: [0.0] for a in names}
    share = {a: weights.get(a, 0.0) for a in names} if weights else {}
    whole = sum(share.values())
    total, total_se, groups, thin, joined = [0.0], {}, {}, [], dict.fromkeys(names, 0)
    for t0, t1 in zip(periods, periods[1:]):
        size = lambda g: min(sum(half[a][t0] for a in g), sum(half[a][t1] for a in g))
        ok = lambda g: size(g) >= min_half and step(g, t0, t1) is not None
        live = {frozenset([a]): xy[a] for a in xy}
        small = {g for g in live if not ok(g)}
        while small and len(live) > 1:
            g = min(small, key=lambda s: (size(s), sorted(s)))
            x, y = live.pop(g)
            near = min(live, key=lambda o: ((live[o][0] - x) ** 2 + (live[o][1] - y) ** 2, sorted(o)))
            nx, ny = live.pop(near)
            small -= {g, near}
            new = g | near
            live[new] = ((x * len(g) + nx * len(near)) / len(new), (y * len(g) + ny * len(near)) / len(new))
            if not ok(new):
                small.add(new)
        mine = {a: g for g in live if g not in small for a in g}
        mine.update({a: g for a in names if a not in mine for g in [frozenset([a])] if ok(g)})
        use = {}
        for a in names:
            g = mine.get(a, market)
            use.setdefault(g, []).append(a)
            joined[a] += g != frozenset([a])
        if market in use and size(market) < min_half:
            thin.append(t1)
        moves = {g: step(g, t0, t1) for g in use}
        if None in moves.values():
            out["error"] = f"no chain of repeat sales links {t0} and {t1}"
            return out
        for g, members in use.items():
            for a in members:
                level[a].append(level[a][-1] + moves[g][0])
        groups[t1] = len(use)
        if whole:
            part = {g: sum(share[a] for a in m) / whole for g, m in use.items()}
            total.append(total[-1] + sum(part[g] * moves[g][0] for g in use))
            total_se[t1] = None
            if all(moves[g][2] is not None for g in use):
                var = sum(part[g] ** 2 * moves[g][1] * moves[g][2] for g in use)
                if market in use:  # it holds the other groups' pairs too: least squares on a part and on the whole covary by
                    # the whole's variance, here with the part's own residual variance
                    var += 2 * part[market] * moves[market][1] * sum(part[g] * moves[g][2] for g in use if g != market)
                total_se[t1] = math.sqrt(var)
    show = lambda v: {t: 100 * math.exp(x) for t, x in zip(periods, v)}
    out["areas"] = {a: {"index": show(level[a]), "pairs": sum(c[0] for c in cells[a].values()), "steps_shared": joined[a],
                        **({"weight": share[a] / whole} if whole else {})} for a in names}
    out.update(groups=groups, thin=thin)
    if whole:
        out.update(total=show(total), total_se=total_se)
    return out


def _repeat_by_area(a, rows, sales) -> int:
    """`repeat --by`: an index per area, and with --weights a total that weighs areas by size."""
    for c in [a.by] + [c for c in (a.lat, a.lon) if c]:
        if rows and not any(c in row for row in rows):  # a JSON row may leave an empty column out
            raise ValueError(f"no column {c!r} in {a.file}")
    if a.weighted or bool(a.lat) != bool(a.lon) or a.min_half < 1:
        raise ValueError("--by takes no --weighted, needs --lat and --lon together, and --min-half of 1 or more")
    area_of, spots, blank = {}, {}, 0
    for row, (hid, d, pr) in sorted(zip(rows, sales), key=lambda x: x[1][1]):  # the latest sale names a home's area
        area = str(row.get(a.by) or "").strip()
        if not (area and d and pr and 0 < pr < math.inf and hid not in (None, "")):
            blank += not area
            continue
        area_of[hid] = area
        lat, lon = (num(row.get(a.lat)), num(row.get(a.lon))) if a.lat else (None, None)
        if lat is not None and lon is not None and abs(lat) <= 90 and abs(lon) <= 180 and (lat or lon):
            spots.setdefault(area, []).append((lat, lon))
    where = {k: tuple(statistics.median(x) for x in zip(*v)) for k, v in spots.items()}
    weights = None
    if a.weights:
        weights = {}
        for row in load(a.weights):
            k, w = str(row.get(a.by) or "").strip(), num(row.get(a.weight_col))
            if not k or w is None or not math.isfinite(w) or w < 0 or k in weights:
                raise ValueError(f"{a.weights}: each row needs one {a.by!r} not listed before and a {a.weight_col!r} of 0 or more; got {k!r}, {row.get(a.weight_col)!r}")
            weights[k] = w
        if not any(weights.get(k) for k in area_of.values()):
            raise ValueError(f"{a.weights}: no area with a size above 0 is in {a.file}")
    r = area_index(sales, area_of, where, a.by_period, a.min_half, weights)
    if len(r["periods"]) < 2:
        r["error"] = "no home sold in two different periods"
    r["rows_without_area"] = blank
    if weights:
        r["pooled"] = repeat_index(sales, a.by_period).get("index")
        r["weight_not_covered"] = sum(w for k, w in weights.items() if k not in r["areas"]) / sum(weights.values())
        r["areas_without_weight"] = [k for k in r["areas"] if k not in weights]
    bad = bool(r.get("thin") or r.get("weight_not_covered", 0) > 0.05)
    if a.out and "error" not in r:
        write_rows(a.out, [{a.by: k, "period": t, "index": round(x, 3)} for k, v in r["areas"].items() for t, x in v["index"].items()])
    if a.json:
        print(json.dumps(r, indent=2))
        return 2 if "error" in r else int(bad)
    if "error" in r:
        print(f"{r['pairs']} repeat-sale pairs\n  ! {r['error']}")
        return 2
    print(f"{r['pairs']} repeat-sale pairs, {len(r['areas'])} areas, {len(r['periods'])} periods (a step needs {a.min_half} pairs"
          f" at both ends; thinner areas join {'the nearest' if where else 'the whole market: give --lat and --lon to join the nearest'})")
    if weights:
        print("  period, index by size, change (se: its standard error), index by sales (all pairs pooled), groups used")
        last = None
        for t, v in r["total"].items():
            se = r["total_se"].get(t)
            step = f"{v / last - 1:+8.1%} (se {'n/a' if se is None else f'{se:.1%}'})  " if last else " " * 20
            print(f"  {t}  {v:8.1f}{step}{r['pooled'][t]:8.1f}  {r['groups'].get(t, '')}{'  ! thin' if t in r['thin'] else ''}")
            last = v
    steps = len(r["periods"]) - 1
    order = sorted(r["areas"].items(), key=lambda kv: -kv[1]["index"][r["periods"][-1]])
    print(f"  area, index in {r['periods'][-1]} ({r['periods'][0]} = 100), own pairs, steps of {steps} shared with other areas")
    for i, (k, v) in enumerate(order):
        if i < 10 or i >= len(order) - 10:
            print(f"  {k}  {v['index'][r['periods'][-1]]:.1f}  {v['pairs']}  {v['steps_shared']}")
        elif i == 10:
            print(f"  ... {len(order) - 20} more (--out or --json)")
    if blank:
        print(f"  ! {blank} rows name no area")
    if r.get("weight_not_covered"):
        print(f"  ! {r['weight_not_covered']:.1%} of the total size lies in areas with no sale here")
    if r.get("areas_without_weight"):
        print(f"  ! {len(r['areas_without_weight'])} areas have no size and count for nothing in the total")
    if r["thin"]:
        print(f"  ! under {a.min_half} pairs in the whole market: {', '.join(r['thin'])}")
    return int(bad)


def _beside(row, **new):
    """The row with our columns added. A column of the file by the same name (a `rank` of its own) stays as NAME_in instead of being lost."""
    return {**{(c + "_in" if c in new else c): v for c, v in row.items()}, **new}


def top_chance(x, se, k):
    """For estimates x with standard errors se, the chance of each to be among the k highest true values: every estimate is pulled to the
    mean by its own error (normal shrinkage; the real spread is what x varies by beyond the errors). None when there is no such spread.
    A mean that follows the size of the error instead of one for all was no better on 17 held-out lists (R-20261225-3)."""
    n, mid = len(x), sum(x) / len(x)
    unit = math.sqrt(sum((v - mid) ** 2 for v in x) / n)
    if unit == 0:
        return None
    x, se = [(v - mid) / unit for v in x], [v / unit for v in se]
    real = max(1 - sum(e * e for e in se) / n, 0.0)
    for _ in range(500):
        w = [1 / (e * e + real) for e in se]
        mean = sum(p * v for p, v in zip(w, x)) / sum(w)
        new = max(sum(p * p * ((v - mean) ** 2 * n / (n - 1) - e * e) for p, v, e in zip(w, x, se)) / sum(p * p for p in w), 0.0)
        done, real = abs(new - real) < 1e-10, new
        if done:
            break
    if real < 1e-6:
        return None
    post = [(mean + (v - mean) * real / (real + e * e), e * math.sqrt(real / (real + e * e))) for v, e in zip(x, se)]
    above = lambda cut: [0.5 * math.erfc((cut - m) / (sd * math.sqrt(2))) for m, sd in post]
    lo, hi = min(m - 9 * sd for m, sd in post), max(m + 9 * sd for m, sd in post)
    for _ in range(60):
        cut = (lo + hi) / 2
        lo, hi = (cut, hi) if sum(above(cut)) > k else (lo, cut)
    return above((lo + hi) / 2)


def cmd_top(a) -> int:
    """How sure a place on a top list is when every value is an estimate with a published error."""
    from statistics import NormalDist
    given = [a.se is not None, a.margin is not None, a.low is not None or a.high is not None]
    if sum(given) != 1 or (a.low is None) != (a.high is None):
        raise ValueError("give the error one way: --se COL, or --margin COL, or --low COL with --high COL")
    if not 50 <= a.level < 100:
        raise ValueError("--level must be from 50 to below 100, as in 95")
    if not (0 < a.size < 1 or a.size >= 1 and a.size == int(a.size)):
        raise ValueError("--size must be a share (0.1) or a whole number of rows (25)")
    z = NormalDist().inv_cdf(0.5 + a.level / 200)
    rows, use = load(a.file), []
    for c in filter(None, (a.value, a.se, a.margin, a.low, a.high, a.key)):
        if rows and not any(c in r for r in rows):
            raise ValueError(f"no column {c!r}")
    for i, r in enumerate(rows):
        v = num(r.get(a.value))
        if a.low is None:
            e = num(r.get(a.se or a.margin))
            e = e if e is None or a.se else e / z
        else:
            lo, hi = num(r.get(a.low)), num(r.get(a.high))
            e = None if None in (lo, hi) else (hi - lo) / 2 / z
        if v is not None and e is not None and math.isfinite(v) and 0 < e < math.inf:
            use.append((i, v, e))
    n = len(use)
    if n < 10:
        raise ValueError(f"needs 10 rows with a value and an error above 0; found {n} of {len(rows)}")
    k = int(a.size) if a.size >= 1 else max(1, round(a.size * n))
    if k >= n:
        raise ValueError(f"--size {k} is the whole list of {n}")
    sign = -1 if a.lowest else 1
    chance = top_chance([sign * v for _, v, _ in use], [e for *_, e in use], k)
    told = chance is not None
    chance = chance or [k / n] * n
    order = sorted(range(n), key=lambda j: -sign * use[j][1])
    lean = pearson(ranks([sign * v for _, v, _ in use]), ranks([e for *_, e in use])) or 0.0
    out = [_beside(rows[use[j][0]], rank=r + 1, on_list=int(r < k), chance=round(chance[j], 3)) for r, j in enumerate(order)]
    on, off = out[:k], out[k:]
    res = {"rows": n, "left_out": len(rows) - n, "list": k, "expected_right": round(sum(chance[j] for j in order[:k]), 1), "told_apart": told, "error_follows_value": round(lean, 2),
           "sure_80": sum(r["chance"] >= 0.8 for r in on), "under_50": sum(r["chance"] < 0.5 for r in on), "off_list_50": sum(r["chance"] >= 0.5 for r in off)}
    if a.out:
        with open(a.out, "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=list(dict.fromkeys(c for r in out for c in r)))
            w.writeheader(); w.writerows(out)
    if a.json:
        print(json.dumps({**res, "top": out[:k]}, indent=2))
        return 0 if told else 1
    print(f"the {k} {'lowest' if a.lowest else 'highest'} of {n} by {a.value}" + (f"; {len(rows) - n} rows without a value or an error left out" if len(rows) > n else ""))
    if not told:
        print(f"  the values differ no more than their errors would make them: this list says nothing, any row has {k / n:.0%}")
        return 1
    print(f"  about {res['expected_right']:.0f} of the {k} belong there; {res['sure_80']} at 80% or more, {res['under_50']} under 50%"
          + (f"; {res['off_list_50']} below the cut have 50% or more" if res["off_list_50"] else ""))
    if lean > 0.4:
        print(f"  ! the {'lowest' if a.lowest else 'highest'} values also carry the largest errors (rank correlation {lean:.2f}): rows known less well may really differ, and then their chances here are too low")
    print("  rank  chance  " + a.value + ("  " + a.key if a.key else ""))
    for r, j in zip(out[:a.top], order):
        print(f"  {r['rank']:4d}  {r['chance']:6.0%}  {use[j][1]:.10g}" + (f"  {rows[use[j][0]].get(a.key, '')}" if a.key else "") + ("" if r["on_list"] else "  (not on the list)"))
    if n > a.top:
        print(f"  ... {n - a.top} more (--top, or --out FILE)")
    return 0


def cmd_repeat(a) -> int:
    rows = load(a.file)
    sales = [(row.get(a.id), str(row.get(a.date) or "").strip(), num(row.get(a.price))) for row in rows]
    if a.by:
        return _repeat_by_area(a, rows, sales)
    if a.lat or a.lon or a.weights or a.out:
        raise ValueError("--lat, --lon, --weights and --out go with --by AREA")
    r = repeat_index(sales, a.by_period, a.weighted)
    thin = [t for t, c in r.get("pairs_touching", {}).items() if c < a.min_pairs]
    r["thin"] = thin
    if a.json:
        print(json.dumps(r, indent=2))
    else:
        print(f"{r['pairs']} repeat-sale pairs from {r['homes']} homes, {len(r['periods'])} periods"
              f" ({'Case-Shiller weighted' if a.weighted else 'BMN, equal weights'})")
        if "error" in r:
            print(f"  ! {r['error']}")
        change = r.get("change", {})
        if change:
            print("  period, index, change since the period before (se: its standard error)")
        for t, v in r.get("index", {}).items():
            c = r["pairs_touching"][t]
            step = f"{change[t]:+8.1%} (se {r['change_se'][t]:.1%})" if t in change else ""
            print(f"  {t}  {v:8.1f}{step}  ({c} pairs){'  ! thin' if c < a.min_pairs else ''}")
        if r.get("noise_share") is not None:
            much = r["noise_share"] > 0.5
            print(f"  {'! ' if much else ''}about {r['noise_share']:.0%} of the swing between periods is estimation error"
                  + (f": read the trend, not single changes, or use {'longer periods, ' if a.by_period != 'year' else ''}more"
                     " sales or a wider area" if much else ""))
        print("  repeat sales hold the home fixed, so a mix shift toward pricier homes does not move the index;"
              " homes renovated between sales still do")
    return 2 if "error" in r else 1 if thin else 0


def _ols(X, y, w=None):
    """Weighted least squares by normal equations: (beta, residuals, standard errors, r2) or None if singular."""
    k, n = len(X[0]), len(y)
    w = w or [1.0] * n
    A = [[0.0] * k for _ in range(k)]
    b = [0.0] * k
    for r, yi, wi in zip(X, y, w):
        full = [(i, v) for i, v in enumerate(r) if v]  # most dummy columns are 0 in a row, and a 0 adds nothing
        for at, (i, v) in enumerate(full):
            b[i] += wi * v * yi
            for j, u in full[at:]:
                A[i][j] += wi * v * u
    for i in range(k):
        for j in range(i):
            A[i][j] = A[j][i]
    beta = _solve(A, b)
    if beta is None:
        return None
    res = [yi - sum(bi * xi for bi, xi in zip(beta, r)) for r, yi in zip(X, y)]
    s2 = sum(e * e for e in res) / max(n - k, 1)
    se = []
    for i in range(k):
        col = _solve(A, [1.0 if j == i else 0.0 for j in range(k)])
        se.append(math.sqrt(max(col[i] * s2, 0.0)) if col else math.nan)
    my = sum(y) / n
    sst = sum((v - my) ** 2 for v in y)
    return beta, res, se, (1 - sum(e * e for e in res) / sst) if sst else math.nan


def _km_xy(lat, lon, lat0):
    return lon * 111.32 * math.cos(math.radians(lat0)), lat * 110.57


def knn(pts, k, own=None, keep=None):
    """k nearest neighbours of each point, nearest first, searched in rings of grid cells that hold about k points each.
    Rows with the same `own` value (one home sold twice) are never neighbours; `keep` marks the rows that may be one."""
    pool = [j for j in range(len(pts)) if keep is None or keep[j]]
    if not pool:
        return [[] for _ in pts]
    end = len(pool) // 20  # cells are sized on the middle 90%, so one wrong coordinate cannot put a whole town in one cell
    w, h = (v[-1 - end] - v[end] for v in (sorted(pts[j][axis] for j in pool) for axis in (0, 1)))
    cell = max(math.sqrt(w * h * k / len(pool)), max(w, h) * k / len(pool), 1e-9)
    grid = {}
    for j in pool:
        grid.setdefault((int(pts[j][0] // cell), int(pts[j][1] // cell)), []).append(j)
    out = []
    for i, (x, y) in enumerate(pts):
        def add(js):
            near.extend(((x - pts[j][0]) ** 2 + (y - pts[j][1]) ** 2, j) for j in js if j != i and (own is None or own[j] != own[i]))
        gx, gy = int(x // cell), int(y // cell)
        edge = min(x - gx * cell, (gx + 1) * cell - x, y - gy * cell, (gy + 1) * cell - y)
        near, ring = [], 0
        while len(near) < k or near[k - 1][0] >= max((ring - 1) * cell + edge, 0.0) ** 2:  # a cell further out may hold a nearer one
            if (2 * ring + 1) ** 2 > 4 * len(grid) + 25:  # far from everything: looking at every point is cheaper
                near = []
                add(pool)
                near.sort()
                break
            for a in range(-ring, ring + 1):
                for b in range(-ring, ring + 1) if abs(a) == ring else (-ring, ring):
                    add(grid.get((gx + a, gy + b), ()))
            near.sort()
            ring += 1
        out.append([j for _, j in near[:k]])
    return out


def morans_i(vals, nbrs, perms=499, seed=0):
    """Moran's I with row-standardised k-nearest weights and a one-sided permutation p (Anselin and Bera 1998)."""
    n = len(vals)
    m = sum(vals) / n
    z = [v - m for v in vals]
    den = sum(v * v for v in z)
    if not den:
        return {"I": 0.0, "p": 1.0, "expected": -1 / (n - 1)}
    def stat(zz):
        return sum(zz[i] * sum(zz[j] for j in nb) / len(nb) for i, nb in enumerate(nbrs) if nb) / den
    obs = stat(z)
    rng = random.Random(seed)
    zz = z[:]
    hits = 0
    for _ in range(perms):
        rng.shuffle(zz)
        hits += stat(zz) >= obs
    return {"I": obs, "p": (hits + 1) / (perms + 1), "expected": -1 / (n - 1)}


def _area_fit(X, y, nx, nb, train=None):
    """Errors with the area taken out: the model also sees the average of the neighbours' number columns (X[1..nx]), and
    each row gives up its neighbours' median error. Rows outside `train` are only priced, never learned from.
    Returns (columns averaged, fit, errors, area errors) or None if singular. From Rey, Arribas-Bel and Wolf, Geographic
    Data Science with Python, ch. 11 (neighbours' attributes in the regression, errors against the neighbours' errors)."""
    if not all(nb):
        return None
    train = range(len(y)) if train is None else train
    near = [[sum(X[j][c] for j in nn) / len(nn) for nn in nb] for c in range(1, nx + 1)]
    # a column that is about the place already (a distance, a zone's income) says nothing new as an area average
    cols = [c for c in range(nx) if abs(pearson([r[c + 1] for r in X], near[c]) or 0.0) < 0.95 and min(near[c]) < max(near[c])]
    XX = [r + [near[c][i] for c in cols] for i, r in enumerate(X)]
    used = [c for c in range(len(XX[0])) if any(XX[i][c] for i in train)]  # a rare level can be missing from a fold
    fit = _ols([[XX[i][c] for c in used] for i in train], [y[i] for i in train])
    if fit is None:
        return None
    raw = [yi - sum(b * r[c] for b, c in zip(fit[0], used)) for r, yi in zip(XX, y)]
    shift = [statistics.median(raw[j] for j in nn) for nn in nb]
    return cols, fit, [e - s for e, s in zip(raw, shift)], shift


def _unseen(X, y, nx, pts, own, area, seed, folds=5):
    """How far off prices are for rows the model has not seen, without and with the area step. All sales of a home fall
    in one fold, and neighbours come from the other folds only."""
    fold = [int(split_bucket(str(i if own is None else own[i]), f"area{seed}") * folds) for i in range(len(y))]
    miss = {"plain": [], "area": []}
    for f in range(folds):
        keep = [v != f for v in fold]
        train, test = [i for i, v in enumerate(keep) if v], [i for i, v in enumerate(keep) if not v]
        used = [c for c in range(len(X[0])) if any(X[i][c] for i in train)]
        plain = _ols([[X[i][c] for c in used] for i in train], [y[i] for i in train])
        near = _area_fit(X, y, nx, knn(pts, area, own, keep), train)
        if not test or plain is None or near is None:
            continue
        mid = statistics.median(plain[1])  # errors average 0 but their median does not: without this the area step gets credit for it
        miss["plain"] += [abs(y[i] - sum(b * X[i][c] for b, c in zip(plain[0], used)) - mid) for i in test]
        miss["area"] += [abs(near[2][i]) for i in test]
    return {name: {"median_error_pct": math.exp(statistics.median(m)) - 1, "rmse_log": math.sqrt(sum(v * v for v in m) / len(m)),
                   "within_20pct": sum(v < math.log(1.2) for v in m) / len(m)} for name, m in miss.items() if m}


def hedonic(rows, target, xs, cats=(), lat=None, lon=None, k=8, perms=499, seed=0, area=0, key=None):
    """Log-price hedonic regression (Rosen 1974): implicit price of each attribute and each row's pricing error;
    with coordinates, Moran's I of the residuals says whether location is still in the errors. area=K takes it out."""
    levels = {}
    for c in cats:
        cnt = {}
        for r in rows:
            v = str(r.get(c, "")).strip()
            if v:
                cnt[v] = cnt.get(v, 0) + 1
        order = sorted(cnt, key=lambda v: (-cnt[v], v))
        levels[c] = order  # first = base level (most common)
    names = ["intercept"] + list(xs) + [f"{c}={v}" for c in cats for v in levels[c][1:]]
    X, y, used, skipped = [], [], [], 0
    for r in rows:
        t = num(r.get(target))
        vals = [num(r.get(c)) for c in xs]
        cv = [str(r.get(c, "")).strip() for c in cats]
        pt = (num(r.get(lat)), num(r.get(lon))) if lat else None
        if t is None or t <= 0 or any(v is None for v in vals) or any(not v for v in cv) or (
                pt and (None in pt or abs(pt[0]) > 90 or abs(pt[1]) > 360)):
            skipped += 1
            continue
        X.append([1.0] + vals + [1.0 if v == lv else 0.0 for c, v in zip(cats, cv) for lv in levels[c][1:]])
        y.append(math.log(t))
        used.append((r, pt))
    out = {"n": len(y), "skipped": skipped, "terms": names}
    if len(y) <= len(names) + 1:
        out["error"] = f"need more than {len(names) + 1} usable rows, have {len(y)}"
        return out
    fit = _ols(X, y)
    if fit is None:
        out["error"] = "columns are collinear (a dummy level always set, or one column a copy of another)"
        return out
    beta, res, se, r2 = fit
    if lat:
        lat0 = sum(p[0] for _, p in used) / len(used)
        pts = [_km_xy(p[0], p[1], lat0) for _, p in used]
    if area:
        if len(y) < 6 * area:
            out["error"] = f"--area {area} needs at least {6 * area} usable rows, have {len(y)}"
            return out
        own = [str(r.get(key) or "").strip() or i for i, (r, _) in enumerate(used)] if key else None
        nb = knn(pts, area, own)
        near = _area_fit(X, y, len(xs), nb)
        if near is None:
            out["error"] = ("columns are collinear once the area averages are added" if all(nb) else
                            f"--key {key} is the same for every row: it must name one home")
            return out
        cols, (beta, _, se, _), res, out["area_error"] = near
        out["terms"] = names = names + [f"area {xs[c]}" for c in cols]
        my = sum(y) / len(y)
        sst = sum((v - my) ** 2 for v in y)
        r2 = 1 - sum(e * e for e in res) / sst if sst else math.nan
        out["area"] = {"k": area, "unseen": _unseen(X, y, len(xs), pts, own, area, seed)}
    out["r2"] = r2
    out["rmse_log"] = math.sqrt(sum(e * e for e in res) / len(res))
    # with latitude and longitude as columns the intercept is a price at the equator, too large for a float
    out["coef"] = {nm: {"b": b, "se": s, "pct_per_unit": math.expm1(b) if b < 700 else None} for nm, b, s in zip(names, beta, se)}
    out["rows"] = [(r, e) for (r, _), e in zip(used, res)]
    if lat:
        near = knn(pts, min(k, len(pts) - 1))
        out["moran"] = morans_i(res, near, perms, seed)
        by_rank = morans_i(ranks(res), near, perms, seed)  # a few wild prices drown the raw index; ranks still see location
        out["moran"].update(I_ranks=by_rank["I"], p_ranks=by_rank["p"], k=min(k, len(pts) - 1))
    return out


def cmd_hedonic(a) -> int:
    rows = load(a.file)
    xs = [c.strip() for c in (a.x or "").split(",") if c.strip()]
    cats = [c.strip() for c in (a.cat or "").split(",") if c.strip()]
    if not xs and not cats:
        raise ValueError("give --x and/or --cat")
    if bool(a.lat) != bool(a.lon):
        raise ValueError("--lat and --lon go together")
    if a.area and not a.lat:
        raise ValueError("--area needs --lat and --lon")
    if a.area and a.area < 2:
        raise ValueError("--area must be 2 or more neighbours")
    gone = [c for c in (a.target, *xs, *cats, a.lat, a.lon, a.key) if c and rows and not any(c in r for r in rows)]
    if gone:
        raise ValueError(f"no column {', '.join(gone)}")
    if a.k < 1:
        raise ValueError("--k must be 1 or more neighbours")
    if a.lat and a.perms < 20:
        raise ValueError("--perms must be 20 or more: with fewer the p-value cannot fall below 0.05, so the test always passes")
    h = hedonic(rows, a.target, xs, cats, a.lat, a.lon, a.k, a.perms, a.seed, a.area, a.key)
    pairs, shift = h.pop("rows", []), h.pop("area_error", None)
    if a.out and pairs:
        with open(a.out, "w", newline="", encoding="utf-8") as fh:
            cols = list(pairs[0][0].keys()) + ["fitted", "pricing_error", "pricing_error_pct"] + (["area_error"] if shift else [])
            wr = csv.DictWriter(fh, fieldnames=cols)
            wr.writeheader()
            for i, (r, e) in enumerate(pairs):
                t = num(r.get(a.target))
                wr.writerow({**r, "fitted": round(t / math.exp(e), 2), "pricing_error": round(e, 5),
                             "pricing_error_pct": round(math.exp(e) - 1, 5), **({"area_error": round(shift[i], 5)} if shift else {})})
    low = sorted(pairs, key=lambda p: p[1])[:a.show]
    h["cheapest_for_attributes"] = [{"key": r.get(a.key) if a.key else None, "pricing_error_pct": math.exp(e) - 1}
                                    for r, e in low]
    left = "moran" in h and h["moran"]["p_ranks"] < 0.05
    seen = h.get("area", {}).get("unseen", {})
    if len(seen) == 2:
        h["area"]["helps"] = seen["area"]["median_error_pct"] < seen["plain"]["median_error_pct"]
    flag = left or not h.get("area", {}).get("helps", True)
    if a.json:
        print(json.dumps(h, indent=2))
        return 2 if "error" in h else 1 if flag else 0
    print(f"log({a.target}) on {len(h['terms']) - 1} terms: {h['n']} rows ({h['skipped']} skipped: blank or impossible values)")
    if "error" in h:
        print(f"  ! {h['error']}")
        return 2
    print(f"  R2 {h['r2']:.3f}  residual SD {h['rmse_log']:.3f} log units (about +-{math.exp(h['rmse_log']) - 1:.0%})")
    for nm, c in h["coef"].items():
        if nm == "intercept":
            continue
        t = c["b"] / c["se"] if c["se"] else math.nan
        print(f"  {nm:24s} {math.inf if c['pct_per_unit'] is None else c['pct_per_unit']:+8.2%} per unit  (b {c['b']:+.4f}, se {c['se']:.4f}, t {t:+.1f})")
    print("  implicit prices hold the other columns fixed; correlated columns share credit, so read them together")
    if a.area:
        print(f"  'area' terms are averages of the {a.area} nearest rows; each error is also taken against their median error")
    if low:
        print(f"  lowest prices for their attributes{' and area' if a.area else ''} (pricing error), first {len(low)}:")
        for d in h["cheapest_for_attributes"]:
            print(f"    {d['key'] if d['key'] is not None else '-'}  {d['pricing_error_pct']:+.1%}")
    if "moran" in h:
        m = h["moran"]
        print(f"  Moran's I of residuals {m['I']:+.3f} (expected {m['expected']:+.3f}, {m['k']} nearest, permutation p {m['p']:.3f});"
              f" of their ranks {m['I_ranks']:+.3f} (p {m['p_ranks']:.3f})")
        if left:
            print("  ! some location is left in the errors: a neighbourhood or zone column in --cat may take out more" if a.area else
                  "  ! location is still in the errors, so a low pricing error may only mean a cheaper area, and the standard errors above"
                  " are too small: run again with --area, and with a neighbourhood or zone column in --cat if there is one")
        elif a.area:
            print("  after the area step this test passes almost by itself; what counts is the next line")
    if len(seen) == 2:
        p, q = seen["plain"], seen["area"]
        print(f"  rows the model has not seen are off by {p['median_error_pct']:.1%} without the area step and {q['median_error_pct']:.1%}"
              f" with it (median); {p['within_20pct']:.0%} and {q['within_20pct']:.0%} land within 20%")
        if not h["area"]["helps"]:
            print("  ! the area step does not help here: leave --area out, the plain list is as good")
    elif a.area:
        print("  ! no check on rows the model has not seen: columns are collinear in every part of the data")
    return 1 if flag else 0


def lag1(r):
    """Lag-1 autocorrelation of returns, and the random error in each level that a negative one gives away (0 if none).
    An error of size e in one level adds e to one return and takes it off the next, so the lag-1 autocovariance is -e^2
    (Geltner, Miller, Clayton and Eichholtz, Commercial Real Estate Analysis and Investments 2e, ch. 25). Momentum hides part
    of it, so the error is a least value. Fresh code."""
    m = sum(r) / len(r)
    var = sum((v - m) ** 2 for v in r) / len(r)
    cov = sum((r[t] - m) * (r[t - 1] - m) for t in range(1, len(r))) / len(r)
    return (cov / var if var else 0.0), math.sqrt(max(-cov, 0.0)), math.sqrt(max(var + 2 * min(cov, 0.0), 0.0))


def unsmooth(r, a=None):
    """Geltner (1993) reverse filter for appraisal-smoothed returns: r_t = (r*_t - a r*_{t-1}) / (1 - a)."""
    if len(r) < 3:
        raise ValueError("need at least 3 returns")
    rho = lag1(r)[0]
    a = rho if a is None else a
    if not 0 <= a < 1:
        raise ValueError(f"smoothing weight {a:.3f} is outside [0, 1): the series is not smoothed this way")
    return a, rho, [(r[t] - a * r[t - 1]) / (1 - a) for t in range(1, len(r))]


def debias_weights(prices, rho):
    # Fair Property Tax surrogate (arXiv:2611.27009, CCAO): weighted squared error on log price with
    # w_i = 1 + rho * (log P_i - mean log P)^2 bounds the error/price covariance that makes AVMs regressive.
    y = [math.log(v) for v in prices]
    m = sum(y) / len(y)
    return [1 + rho * (v - m) ** 2 for v in y]


def cmd_debias_weights(a) -> int:
    rows = load(a.file)
    ps = [num(r.get(a.price)) for r in rows]
    if any(v is None or v <= 0 for v in ps):
        raise ValueError(f"{a.price}: every row needs a positive sale price (training sales only)")
    if a.rho < 0:
        raise ValueError("--rho must be 0 or more")
    w = debias_weights(ps, a.rho)
    if a.out:
        with open(a.out, "w", newline="", encoding="utf-8") as fh:
            wr = csv.DictWriter(fh, fieldnames=list(rows[0].keys()) + [a.col])
            wr.writeheader()
            for r, v in zip(rows, w):
                wr.writerow({**r, a.col: round(v, 6)})
    res = {"n": len(w), "rho": a.rho, "min_w": min(w), "max_w": max(w), "mean_w": sum(w) / len(w)}
    if a.json:
        print(json.dumps(res, indent=2))
        return 0
    print(f"{len(w)} sales, rho {a.rho}: weights {min(w):.3f}-{max(w):.3f} (mean {res['mean_w']:.3f})")
    print("  fit log price with these as sample weights, pick rho by chronological CV on PRB vs log RMSE,"
          " then check with dw.py ratio (PRB toward 0); compute on training sales only")
    return 0


def spar_index(sales, by="year", shrink=10.0):
    """Price index from sales and one assessment roll (sale price appraisal ratio). sales: (area or None, ISO date, price,
    assessed value). Every sale counts once: the level of a period is the median log ratio of price to assessed value, so the
    assessment takes the place of an earlier sale of the same home. An area's gap to the market is measured against its own
    usual gap (homes there may be assessed high or low throughout) and is pulled to zero by n / (n + shrink)."""
    cells, homes = {}, {}
    for area, d, price, value in sales:
        t, x = _period(d, by), math.log(price / value)
        cells.setdefault(t, []).append(x)
        if area is not None:
            homes.setdefault(area, {}).setdefault(t, []).append(x)
    periods = sorted(cells)
    level, error = {}, {}
    for t in periods:
        v = cells[t]
        m = level[t] = statistics.median(v)
        # error of a median from the median absolute deviation, so that wild ratios do not blow it up
        error[t] = 1.2533 * 1.4826 * statistics.median(abs(x - m) for x in v) / math.sqrt(len(v)) if len(v) > 2 else None
    first = periods[0]
    # assessed values set from the sale prices themselves show as one and the same ratio in period after period
    bins = {}
    for v in cells.values():
        for x in v:
            bins[round(x, 2)] = bins.get(round(x, 2), 0) + 1
    usual_ratio = max(bins, key=bins.get)
    same = [t for t, v in cells.items() if len(v) >= 20 and sum(abs(x - usual_ratio) < 0.011 for x in v) > 0.3 * len(v)]
    # a plain copy shows in few sales too: then the middle ratio of all sales is the copied one, and nearly all have it
    middle = statistics.median(x for v in cells.values() for x in v)
    copies = {t: sum(abs(x - middle) < 0.005 for x in v) for t, v in cells.items()}
    if sum(copies.values()) > max(4, 0.9 * sum(map(len, cells.values()))):
        same = set(same) | {t for t, v in cells.items() if copies[t] > 0.5 * len(v)}
    both = lambda t: None if error[t] is None or error[first] is None else math.hypot(error[t], error[first])
    out = {"sales": len(sales), "periods": periods, "index": {t: 100 * math.exp(level[t] - level[first]) for t in periods},
           "count": {t: len(cells[t]) for t in periods}, "se": {t: both(t) for t in periods[1:]},
           "values_follow_prices": sorted(same) if len(same) > 1 else [], "areas": {}}
    for area, own in sorted(homes.items()):
        n = {t: len(v) for t, v in own.items()}
        gap = {t: statistics.median(v) - level[t] for t, v in own.items()}
        usual = sum(gap[t] * n[t] for t in n) / sum(n.values())
        pull = {t: (gap[t] - usual) * n[t] / (n[t] + shrink) for t in n}
        out["areas"][area] = {"index": {t: 100 * math.exp(level[t] - level[first] + pull.get(t, 0.0) - pull.get(first, 0.0)) for t in periods},
                              "sales": sum(n.values()), "count": {t: n.get(t, 0) for t in periods}}
    return out


def cmd_spar(a) -> int:
    rows = load(a.file)
    for c in [c for c in (a.price, a.value, a.date, a.id, a.by) if c]:
        if rows and not any(c in r for r in rows):
            raise ValueError(f"no column {c!r} in {a.file}")
    if not 0 <= a.shrink < math.inf:
        raise ValueError("--shrink must be 0 or more")
    if a.out and a.by in ("period", "index", "sales"):
        raise ValueError(f"--out writes a column {a.by!r} of its own: rename the --by column")
    sales, values, seen, left = [], {}, set(), {"no sale price above 0": 0, "no assessed value above 0": 0, "no date": 0, "the same sale again": 0}
    blank = 0
    for r in rows:
        price, value, d = num(r.get(a.price)), num(r.get(a.value)), str(r.get(a.date) or "").strip()
        home = str(r.get(a.id) or "").strip() if a.id else ""
        if price is None or not 0 < price < math.inf:
            left["no sale price above 0"] += 1
        elif value is None or not 0 < value < math.inf:
            left["no assessed value above 0"] += 1
        elif not d:
            left["no date"] += 1
        elif home and (home, d, price, value) in seen:
            left["the same sale again"] += 1
        else:
            d = re.sub(r"^(\d{4})(0[1-9]|1[0-2])(0[1-9]|[12]\d|3[01])$", r"\1-\2-\3", d)  # 20190131
            if not re.match(r"\d{4}-(0[1-9]|1[0-2])(?!\d)" if a.by_period != "year" else r"\d{4}$|\d{4}-(0[1-9]|1[0-2])(?!\d)", d):
                raise ValueError(f"date {d!r} does not read YYYY-MM-DD or YYYY-MM")
            seen.add((home, d, price, value))
            if home:
                values.setdefault(home, []).append(value)
            area = str(r.get(a.by) or "").strip() if a.by else ""
            blank += bool(a.by and not area)
            sales.append((area or None, d, price, value))
    again = [v for v in values.values() if len(v) > 1]
    moved = sum(max(v) > 1.01 * min(v) for v in again)
    if again and moved > 0.05 * len(again):
        raise ValueError(f"{moved} of the {len(again)} homes sold more than once have more than one assessed value. The index needs"
                         " one roll: give every sale the value of the same roll year (join it by home), or run each roll on its own")
    if len({_period(d, a.by_period) for _, d, _, _ in sales}) < 2:
        raise ValueError(f"{len(sales)} usable sales of {len(rows)} rows, not in two periods or more")
    r = spar_index(sales, a.by_period, a.shrink)
    r["left_out"] = {k: v for k, v in left.items() if v}
    r["rows_without_area"] = blank
    r["thin"] = thin = [t for t in r["periods"] if r["count"][t] < a.min_sales]
    follows = r["values_follow_prices"]
    if a.out:
        write_rows(a.out, [{a.by: k, "period": t, "index": round(x, 3), "sales": v["count"][t]} for k, v in r["areas"].items() for t, x in v["index"].items()]
                   if a.by else [{"period": t, "index": round(x, 3), "sales": r["count"][t]} for t, x in r["index"].items()])
    if a.json:
        print(json.dumps(r, indent=2))
        return int(bool(thin or follows))
    last = r["periods"][-1]
    print(f"{len(sales)} sales against one assessment roll, {len(r['periods'])} periods; {r['periods'][0]} = 100")
    print("  period, index (se: standard error of the change since the first period), sales")
    for t, v in r["index"].items():
        se = r["se"].get(t)
        print(f"  {t}  {v:8.1f}  {f'(se {se:.1%})' if se is not None else '':12} {r['count'][t]}{'  ! thin' if t in thin else ''}")
    if a.by:
        order = sorted(r["areas"].items(), key=lambda kv: -kv[1]["index"][last])
        print(f"  area, index in {last}, sales, sales in {r['periods'][0]} and {last} (few there: the area follows the market)")
        for i, (k, v) in enumerate(order):
            if i < 10 or i >= len(order) - 10:
                print(f"  {k}  {v['index'][last]:.1f}  {v['sales']}  {v['count'][r['periods'][0]]}, {v['count'][last]}")
            elif i == 10:
                print(f"  ... {len(order) - 20} more (--out or --json)")
    for k, v in r["left_out"].items():
        print(f"  {v} rows left out: {k}")
    if blank:
        print(f"  ! {blank} sales name no area; they count for the market only")
    if follows:
        print(f"  ! many sales in {', '.join(follows)} have one and the same ratio of price to value: the assessed values seem to be"
              " set from the sale prices, and then the index stays flat whatever the market does. Take a roll made before the sales")
    print("  every value must come from the same roll; homes rebuilt or enlarged after it read as price growth")
    return int(bool(thin or follows))


def cmd_unsmooth(a) -> int:
    rows = load(a.file)
    r = [num(x.get(a.col)) for x in rows]
    if any(v is None for v in r):
        raise ValueError(f"{a.col}: blank or non-numeric values; fill or drop them first")
    if len(r) >= 3 and min(r) == max(r):
        raise ValueError(f"{a.col}: the returns never change, so there is nothing to unsmooth")
    if a.a is None and len(r) >= 3 and lag1(r)[0] < 0:
        rho, err, calm = lag1(r)
        noise = rho < -max(0.2, 1.65 / math.sqrt(len(r)))  # further below zero than unrelated returns go by chance
        res = {"n": len(r), "lag1_autocorr": rho, "a": None, "finding": "noise" if noise else "no smoothing",
               "level_error": err, "sd": statistics.pstdev(r), "sd_without_error": calm}
        if a.json:
            print(json.dumps(res, indent=2))
        elif noise:
            print(f"{len(r)} returns, lag-1 autocorrelation {rho:+.3f}: neighbours undo each other. That is random error in the"
                  " levels (few sales, thin data), not smoothing, so there is nothing to unsmooth")
            print(f"  each level is off by about {err:.4f} or more; SD {res['sd']:.4f} as given, about {calm:.4f} without that"
                  " error. Use longer periods or more data per period; a filter would only magnify it")
        else:
            print(f"{len(r)} returns, lag-1 autocorrelation {rho:+.3f}: no smoothing found (unrelated returns land here by"
                  " chance), so nothing to undo")
        return 2
    w, rho, u = unsmooth(r, a.a)
    sd = lambda xs: statistics.stdev(xs)
    res = {"n": len(r), "lag1_autocorr": rho, "a": w, "sd_smoothed": sd(r), "sd_unsmoothed": sd(u)}
    if a.out:
        with open(a.out, "w", newline="", encoding="utf-8") as fh:
            wr = csv.DictWriter(fh, fieldnames=list(rows[0].keys()) + ["unsmoothed"])
            wr.writeheader()
            wr.writerow({**rows[0], "unsmoothed": ""})
            for row, v in zip(rows[1:], u):
                wr.writerow({**row, "unsmoothed": round(v, 6)})
    if a.json:
        print(json.dumps(res, indent=2))
        return 0
    print(f"{len(r)} returns, lag-1 autocorrelation {rho:+.3f}; smoothing weight a = {w:.3f}"
          f" ({'given' if a.a is not None else 'estimated'})")
    print(f"  SD {res['sd_smoothed']:.4f} smoothed -> {res['sd_unsmoothed']:.4f} unsmoothed ({res['sd_unsmoothed'] / res['sd_smoothed']:.2f}x)")
    print("  appraisal-based series (NCREIF-style, assessed values over time) understate volatility and lag turns;"
          " compare unsmoothed volatility with stocks or REITs, not the raw series. a from one autocorrelation is noisy"
          " on short series, and random error in the series pulls it down and is magnified by the filter")
    return 0


def kaplan_meier(times, events, conf=0.95):
    """Kaplan-Meier (1958) survival curve with Greenwood log-log bands, and the median with its CI
    (Brookmeyer-Crowley: where the bands cross 0.5). events: 1 = happened (sold), 0 = censored (still listed)."""
    if len(times) != len(events) or not times:
        raise ValueError("need matching, non-empty time and event lists")
    if any(t < 0 for t in times):
        raise ValueError("times must be zero or more")
    z = statistics.NormalDist().inv_cdf(0.5 + conf / 2)
    pairs = sorted(zip(times, events))
    at_risk, s, gw, curve, i = len(pairs), 1.0, 0.0, [], 0
    while i < len(pairs):
        t, d, c = pairs[i][0], 0, 0
        while i < len(pairs) and pairs[i][0] == t:
            d += 1 if pairs[i][1] else 0
            c += 0 if pairs[i][1] else 1
            i += 1
        if d:
            s *= 1 - d / at_risk
            gw += d / (at_risk * (at_risk - d)) if at_risk > d else 0.0
            if 0 < s < 1 and gw > 0:
                h = z * math.sqrt(gw) / abs(math.log(s))
                lo, hi = s ** math.exp(h), s ** math.exp(-h)
            else:
                lo = hi = s
            curve.append({"t": t, "at_risk": at_risk, "events": d, "censored": c, "s": s, "lo": lo, "hi": hi})
        at_risk -= d + c

    def first(key):
        return next((r["t"] for r in curve if r[key] <= 0.5), None)
    return {"n": len(pairs), "events": sum(1 for _, e in pairs if e), "curve": curve,
            "median": first("s"), "median_lo": first("lo"), "median_hi": first("hi"), "conf": conf}


def logrank(t1, e1, t2, e2):
    """Two-group log-rank test (Mantel 1966): chi-square on 1 df and its p value."""
    data = sorted([(t, e, 0) for t, e in zip(t1, e1)] + [(t, e, 1) for t, e in zip(t2, e2)])
    n = [len(t1), len(t2)]
    o_minus_e = var = 0.0
    i = 0
    while i < len(data):
        t, d, d1, gone = data[i][0], 0, 0, [0, 0]
        while i < len(data) and data[i][0] == t:
            _, e, g = data[i]
            d += e
            d1 += e if g == 0 else 0
            gone[g] += 1
            i += 1
        tot = n[0] + n[1]
        if d and tot > 1:
            o_minus_e += d1 - d * n[0] / tot
            var += d * (n[0] / tot) * (n[1] / tot) * (tot - d) / (tot - 1)
        n[0] -= gone[0]
        n[1] -= gone[1]
    chi = o_minus_e ** 2 / var if var else 0.0
    return chi, math.erfc(math.sqrt(chi / 2))


def cmd_hazard(a) -> int:
    # spread-hazard: reduced-form credit hazard from a spread
    # (scholar.google.com/scholar?q=reduced+form+credit+spread+hazard+rate+recovery)
    # lambda = s / (1 - R); P(event by T) = 1 - exp(-lambda T)
    s = a.spread / 10000.0 if a.bps else a.spread
    if not 0 <= a.recovery < 1:
        raise ValueError("--recovery must be in [0, 1)")
    if s < 0:
        raise ValueError("--spread must be >= 0")
    lam = s / (1.0 - a.recovery)
    years = [float(y) for y in str(a.years).split(",") if y.strip()]
    out = {"spread": s, "recovery": a.recovery, "lambda": round(lam, 6),
           "p_event": {f"{y:g}": round(1 - math.exp(-lam * y), 6) for y in years},
           "note": "risk-neutral: a spread also prices liquidity and risk premia, so this overstates the real-world rate"}
    if a.json:
        print(json.dumps(out, indent=2))
    else:
        print(f"lambda {out['lambda']:.6f} per year (spread {s:.6f}, recovery {a.recovery:g})")
        for y, p in out["p_event"].items():
            print(f"  P(event by {y} y) = {p:.4f}")
        print("  " + out["note"])
    return 0


def cmd_survival(a) -> int:
    rows = load(a.file)
    groups = {}
    for r in rows:
        t = num(r.get(a.time))
        if t is None:
            raise ValueError(f"{a.time}: blank or non-numeric value; fill or drop those rows first")
        ev = str(r.get(a.event)).strip().lower() in ("1", "true", "yes", "y", "sold", "event")
        ts, es = groups.setdefault(r.get(a.group, "") if a.group else "all", ([], []))
        ts.append(t)
        es.append(1 if ev else 0)
    res = {}
    for g, (ts, es) in groups.items():
        km = kaplan_meier(ts, es, a.conf)
        done = sorted(t for t, e in zip(ts, es) if e)
        km["naive_median_events_only"] = statistics.median(done) if done else None
        if not a.curve:
            km.pop("curve")
        res[g] = km
    if a.group and len(groups) == 2:
        (_, (t1, e1)), (_, (t2, e2)) = groups.items()
        chi, p = logrank(t1, e1, t2, e2)
        res["_logrank"] = {"chi2": chi, "p": p}
    if a.json:
        print(json.dumps(res, indent=2))
        return 0
    f = lambda v: "not reached" if v is None else f"{v:g}"
    for g, km in res.items():
        if g == "_logrank":
            continue
        cen = km["n"] - km["events"]
        print(f"{g}: {km['n']} rows, {km['events']} events, {cen} censored ({100 * cen / km['n']:.0f}%)")
        print(f"  Kaplan-Meier median {f(km['median'])} ({int(km['conf'] * 100)}% CI {f(km['median_lo'])} to {f(km['median_hi'])})"
              f"; median of events only {f(km['naive_median_events_only'])} (biased low: it drops the slow ones still waiting)")
        for r in km.get("curve", []):
            print(f"    t {r['t']:g}: at risk {r['at_risk']}, events {r['events']}, S {r['s']:.3f} [{r['lo']:.3f}, {r['hi']:.3f}]")
    if "_logrank" in res:
        lr = res["_logrank"]
        print(f"log-rank chi2 {lr['chi2']:.2f} (1 df), p {lr['p']:.4f}: {'curves differ' if lr['p'] < 0.05 else 'no clear difference'}")
    return 0


def season_pair(y, at, h, per, base=None):
    """The h counts from `at`, and the same season before `base` (default `at`), whole years back until that
    older window ends by then. None when there is no such season or a period is unknown (None in y)."""
    base = at if base is None else base
    back = per * max(1, math.ceil((at + h - base) / per))
    new, old = y[at:at + h], y[max(at - back, 0):max(at - back + h, 0)]
    return None if at < back or at + h > len(y) or None in new or None in old else (sum(new), sum(old))


def shift(y, post, h, per, pre=None, news=None):
    """Change in counts at an event. y: counts per period, None where unknown; post: first period after it; pre: end of the periods
    before it (the event's own, mixed period is skipped); news: first period touched by an announcement.
    The effect is the season ratio against the median of the same ratio at every date whose window ended before
    the event or the news. share: how many of those dates moved at least as far, the event counted among them."""
    clean = min(post if pre is None else pre, post if news is None else news)
    lead = post - clean  # earlier dates get the same distance between yardstick and window
    def log_ratio(p):  # a fall to nothing is a change like any other; under 30 before it, no ratio means much
        return math.log(max(p[0], 0.5) / p[1]) if p and p[1] >= 30 else None
    now = season_pair(y, post, h, per, clean)
    d = log_ratio(now)
    past = [r for k in range(lead, clean - h + 1) for r in [log_ratio(season_pair(y, k, h, per, k - lead))] if r is not None]
    out = {"window": h, "earlier_dates": len(past), "history": len(past) / h}
    if d is None:
        raise ValueError(f"only {now[1]:g} rows in the same season before the event, 30 needed" if now else
                         "no complete season before the event to compare with")
    out["after"], out["season_before"], out["ratio"] = now[0], now[1], now[0] / now[1]
    if past:
        mid, s = statistics.median(past), sorted(past)
        cut = int(0.05 * len(s))
        out.update(usual=math.exp(mid), usual_range=[math.exp(s[cut]), math.exp(s[-1 - cut])], effect=math.exp(d - mid),
                   share=(1 + sum(abs(r - mid) >= abs(d - mid) for r in past)) / (1 + len(past)))
    if len(past) < 20 or out["history"] < 8:
        out["verdict"] = "too little history"
    else:
        out["verdict"] = "change" if out["share"] <= 0.05 else "no change shown"
    return out


def odd_periods(stamps, history, compared, begin, totals):
    """Periods whose rows look unlike the others, the compared ones first: more or fewer rows (totals only, as in a
    file of rows that is the count itself), a longer stretch of days without one, or a date with more rows than nearly
    every other date (a revised total beside the old one). stamps: period -> its dates."""
    def look(i):
        days = sorted(d.toordinal() for d in stamps[i])
        edges = [begin(i).toordinal() - 1, *days, begin(i + 1).toordinal()]
        return len(days) if totals else 0, max(b - a for a, b in zip(edges, edges[1:]))
    looks = {i: look(i) for i in [*history, *compared] if i in stamps}
    def usual(ii, aside):  # fewest rows, most rows, longest stretch, with the rarest few set aside
        n, gap = (sorted(x) for x in zip(*(looks[i] for i in ii)))
        k = int(aside * len(n))
        return n[k], n[-1 - k], gap[-1 - k]
    odd, past = [], [i for i in history if i in looks]
    if past:  # judged among themselves, so with room: twice the stretch, half the rows or half as many again
        lo, hi, gap = usual(past, 0.05)
        odd = [i for i in past if not (lo / 2 <= looks[i][0] <= 1.5 * hi and looks[i][1] <= 2 * gap)]
    before = [i for i in past if i < compared[0] and i not in odd]
    if before:  # a rare hole long ago is not the usual; a yearly holiday week is
        lo, hi, gap = usual(before, 0.015)
        odd = [i for i in compared if i not in looks or not (lo <= looks[i][0] <= hi and looks[i][1] <= gap)] + odd
    each = {i: Counter(ds) for i, ds in stamps.items()} if totals else {}
    n = sorted(v for c in each.values() for v in c.values())
    if n and n[-1 - int(0.015 * len(n))] == n[len(n) // 2]:  # else the number of rows a date has varies by itself
        odd += [i for i in [*compared, *past] if i in each and max(each[i].values()) > n[len(n) // 2]]
    return sorted(set(odd), key=lambda i: (i not in compared, i))


def cmd_shift(a) -> int:
    def day(v, what):
        try:
            return date.fromisoformat(v)
        except ValueError:
            raise ValueError(f"{what} must be a date, YYYY-MM-DD, not {v!r}") from None
    ev = day(a.event, "--event")
    news = day(a.announced, "--announced") if a.announced else None
    start, until = (day(v, w) if v else None for v, w in ((a.start, "--from"), (a.until, "--until")))
    if news and news > ev:
        raise ValueError("--announced must not be after --event")
    if a.window < 0:
        raise ValueError("--window must be 1 or more")
    month = a.every == "month"
    per = 12 if month else 52  # weeks are counted from the event, and 52 of them keep the weekday
    at = (lambda d: d.year * 12 + d.month - 1) if month else (lambda d: (d - ev).days // 7)
    begin = ((lambda i: date(i // 12, i % 12 + 1, 1)) if month else (lambda i: date.fromordinal(ev.toordinal() + 7 * i)))
    tot, stamps, bad, seen, skipped, newest, oldest = {}, {}, set(), set(), 0, None, None
    for r in load(a.file):
        v = str(r.get(a.date) or "").strip()[:10]
        n = num(r.get(a.count)) if a.count else 1
        try:
            d = date.fromisoformat(v + "-01" if month and len(v) == 7 else v)
        except ValueError:
            d = None
        if d is None or n is None or not 0 <= n < 1e15:
            skipped += 1
            bad |= {at(d)} if d else set()
        elif not (start and d < start or until and d > until):
            tot[at(d)] = tot.get(at(d), 0) + n
            stamps.setdefault(at(d), []).append(d)
            if a.count:
                k = tuple(map(str, r.values()))
                bad |= {at(d)} if k in seen else set()  # the same total twice
                seen.add(k)
            newest, oldest = max(newest or d, d), min(oldest or d, d)
    if not tot:
        raise ValueError(f"no usable rows: check --date {a.date}" + (f" and --count {a.count}" if a.count else ""))
    # The first and newest periods may be cut off, so they go, unless --from or --until says that they are whole.
    first, last = min(tot) + 1, max(tot) - 1
    if start and begin(at(start)) == start and at(start) == min(tot):
        first -= 1
    if until and until < date.max:
        last = at(date.fromordinal(until.toordinal() + 1)) - 1
    if last - first > 200 * per:
        raise ValueError(f"the dates run from {oldest} to {until or newest}: a wrong year? give --from or --until")
    y = [tot.get(i, 0) if a.as_is or i in tot and i not in bad else None for i in range(first, last + 1)]
    mixed = month and ev.day > 1
    pre, post = at(ev) - first, at(ev) - first + mixed
    h = min(len(y) - post, a.window or per)
    if pre < 1 or h < 1:
        raise ValueError(f"no full {a.every} on both sides of {ev}: the complete periods end before or start after it"
                         " (the newest one is left out unless --until says it is whole)")
    lead = post - min(pre, at(news) - first if news else pre)
    back = per * max(1, math.ceil((h + lead) / per))
    compared = [*range(max(post - back, 0), max(post - back + h, 0)), *range(post, post + h)]
    name = lambda ii: ", ".join(str(begin(first + i)) for i in ii[:5]) + (", ..." if len(ii) > 5 else "")
    holes = [i for i in compared if y[i] is None]
    if holes:
        raise ValueError(f"{len(holes)} of the {a.every}s to compare have no row, an unreadable total or the same row twice"
                         f" ({a.every} of {name(holes)}): repair the file, choose another --window, or say --as-is if the file is right")
    odd = [i - first for i in odd_periods(stamps, [first + i for i in range(post - lead) if i not in compared],
                                            [first + i for i in compared], begin, bool(a.count))]
    r = shift(y, post, h, per, pre, post - lead if news else None)
    r.update(event=str(ev), every=a.every, skipped=skipped, first_row=str(oldest), newest_row=str(newest),
             judged_from=str(begin(first)), judged_to=str(date.fromordinal(begin(last + 1).toordinal() - 1)),
             left_out=y.count(None), check_file=[str(begin(first + i)) for i in odd])
    if a.json:
        print(json.dumps(r, indent=2))
        return 0 if r["verdict"] == "no change shown" else 1
    print(f"{h} {a.every}{'s' if h > 1 else ''} after {ev}: {r['after']:,.0f} rows, {r['season_before']:,.0f} in the same season before"
          f" ({r['ratio'] - 1:+.1%})" + (f"; the {a.every} of the event is left out" if mixed else ""))
    if r["earlier_dates"]:
        print(f"  the same comparison at {r['earlier_dates']} earlier dates: usually {r['usual'] - 1:+.1%}, nine in ten from"
              f" {r['usual_range'][0] - 1:+.1%} to {r['usual_range'][1] - 1:+.1%}")
        print(f"  against the usual: {r['effect'] - 1:+.1%}; {r['share']:.0%} of dates moved this far or further")
    print(f"  judged on whole {a.every}s, {r['judged_from']} to {r['judged_to']}"
          + (f"; only {h} of the {a.window} asked for are there" if h < a.window else ""))
    for n, what in ((skipped, "rows skipped: no date or no usable count"),
                    (r["left_out"], f"other {a.every}s without a row, with an unreadable total or the same row twice are left out (--as-is keeps them)")):
        if n:
            print(f"  ! {n} {what}")
    if odd:
        print(f"  ! check the file, the verdict may come from it: {a.every} of {name(odd)} has more or fewer rows (in all or"
              " on one date), or a longer stretch of days without one, than is usual")
    print({"change": "change: more than the usual swings, whatever the cause; anything else that happened then would look the same",
           "no change shown": "no change shown: ordinary dates move this much too; not proof of no effect",
           "too little history": f"too little history: {r['history']:.1f} windows of earlier dates, 8 needed"
                                 " (more years, or a shorter --window)"}[r["verdict"]])
    return 0 if r["verdict"] == "no change shown" else 1


def step_of(texts: list, group: list | None = None) -> tuple[list[int], str, int]:
    """Dates of a table with one row per period (and group) -> (a running number for each, the name of the period, periods in a season)."""
    part = [re.fullmatch(r"([12]\d{3})(?:[- ]?[Qq]([1-4])|-(\d\d))?", str(t).strip()) for t in texts]
    if all(part):
        kind = {(bool(m[2]), bool(m[3])) for m in part}
        if len(kind) > 1:
            raise ValueError("the dates mix years, quarters and months")
        if bad := [p[0] for p in part if p[3] and not 1 <= int(p[3]) <= 12]:
            raise ValueError(f"'{bad[0]}' is no month")
        q, m = kind.pop()
        return [int(p[1]) * (4 if q else 12 if m else 1) + int(p[2] or p[3] or 1) - 1 for p in part], *(("quarter", 4) if q else ("month", 12) if m else ("year", 1))
    days = []
    for t in texts:
        s = str(t).strip()
        try:
            week = re.fullmatch(r"([12]\d{3})-?W(\d\d)", s)
            days.append(date.fromisocalendar(int(week[1]), int(week[2]), 1) if week else date.fromisoformat(s[:10]) if re.match(r"[12]\d{3}-\d\d-\d\d", s) else datetime.strptime(s, "%Y%m%d").date())
        except ValueError:
            raise ValueError(f"'{s}' is no period: write 2026-03-31, 2026-W14, 2026-03, 2026-Q1 or 2026") from None
    own = {}
    for g, d in zip(group or [0] * len(days), days):
        own.setdefault(g, set()).add(d.toordinal())
    gaps = [b - a for s in own.values() for o in [sorted(s)] for a, b in zip(o, o[1:])]
    gap, first = statistics.median(gaps) if gaps else 0, min(min(s) for s in own.values())
    if 350 < gap < 380:
        return [d.year for d in days], "year", 1
    if 80 < gap < 100:
        return [d.year * 4 + (d.month - 1) // 3 for d in days], "quarter", 4
    if 26 < gap < 33:
        return [d.year * 12 + d.month - 1 for d in days], "month", 12
    if gap == 7:
        return [(d.toordinal() - first + 3) // 7 for d in days], "week", 52
    if gap == 1:
        if all(d.weekday() < 5 for d in days):
            return [d.toordinal() // 7 * 5 + (d.toordinal() - 1) % 7 - (d.toordinal() % 7 == 0) * 5 for d in days], "working day", 5
        return [d.toordinal() for d in days], "day", 7
    raise ValueError(f"the rows are {gap:g} days apart: neither days, weeks, months, quarters nor years")


def guesses(x: list, t: int, per: int) -> dict:
    """Three simple forecasts of x[t] from what came before it; None in x is a period without a value."""
    before = [v for v in x[max(0, t - 6):t] if v is not None]
    out = {"the last value": before[-1] if before else None, "the median of the last 6": statistics.median(before) if len(before) > 2 else None}
    w = max(3, per // 4) if per > 12 else 3  # how the last few periods stand against the same ones a season ago
    if per > 1:
        pair = [(x[i], x[i - per]) for i in range(max(per, t - w), t) if x[i] is not None and x[i - per] is not None]
        was = sum(b for _, b in pair)
        out["the season before"] = x[t - per] * sum(a for a, _ in pair) / was if len(pair) > w // 2 and was > 0 and x[t - per] is not None else None
    return out


def usual(x: list, per: int, keep: int = 60) -> dict | None:
    """Is the last value of x out of the ordinary? Its distance from a forecast against the distances of the same forecast at up to
    keep periods before it. None when fewer than 20 of those can be had. Of the forecasts the one that was closest so far is used."""
    # harvestwright: book wiley-visualizing-health-and-healthcare-data tier - 2026-12-30 (ch. 6 asks the question with a control chart; the method is ours, R-20261230-3)
    if x[-1] is None or len(x) < 24:
        return None
    root = min(v for v in x if v is not None) >= 0  # counts swing with the root of their size
    f = math.sqrt if root else float
    at = range(max(3, len(x) - 1 - keep), len(x))
    made = {t: guesses(x, t, per) for t in at if x[t] is not None}
    best = None
    for name in ("the season before", "the last value", "the median of the last 6"):
        miss = [(f(x[t]) - f(g[name])) for t, g in made.items() if g.get(name) is not None and (g[name] >= 0 or not root)]
        if made[len(x) - 1].get(name) is None or len(miss) < 21:
            continue
        size = statistics.fmean(abs(m) for m in miss[:-1])
        if best is None or size < best[0]:
            best = size, name, miss
    if best is None:
        return None
    _, name, miss = best
    past, now = sorted(abs(m) for m in miss[:-1]), abs(miss[-1])
    cut = past[min(len(past) - 1, int(len(past) * 0.98))]
    want = made[len(x) - 1][name]
    lo, hi = f(want) - cut, f(want) + cut
    return {"value": x[-1], "expected": want, "low": max(lo, 0) ** 2 if root else lo, "high": hi ** 2 if root else hi, "forecast": name,
            "past": len(past), "as_far": sum(p >= now * (1 - 1e-9) for p in past), "times_the_limit": now / cut if cut else math.inf if now else 0.0,
            "unusual": now > cut * (1 + 1e-9) + 1e-12, "by_chance": (len(past) - int(len(past) * 0.98)) / (len(past) + 1)}


def cmd_usual(a) -> int:
    rows = load(a.file)
    need = [a.time, a.value] + [c for c in (a.per, *(a.by.split(",") if a.by else [])) if c]
    if not rows:
        raise ValueError(f"{a.file} has no rows")
    for c in need:
        if c not in rows[0]:
            raise ValueError(f"column '{c}' not in {list(rows[0])}")
    if a.last < 1:
        raise ValueError("--last counts periods, from 1 up")
    if a.show < 0:
        raise ValueError("--show counts lines, from 0 up")
    rows = [r for r in rows if not is_null(r.get(a.time))]
    if not rows:
        raise ValueError(f"no dates in '{a.time}'")
    keys = [tuple(str(r.get(c, "")) for c in need[2 + bool(a.per):]) for r in rows]
    at, step, per = step_of([r[a.time] for r in rows], keys)
    if a.season is not None:
        if a.season < 1:
            raise ValueError("--season counts periods, from 1 (no season) up")
        per = a.season
    groups, label, twice, text = {}, {}, [], []
    for r, i, key in zip(rows, at, keys):
        v, base = num(r.get(a.value)), num(r.get(a.per)) if a.per else 1.0
        text += [str(r[a.value])] if v is None and not is_null(r.get(a.value)) else []
        g = groups.setdefault(key, {})
        twice += [(key, i)] if i in g else []
        g[i] = (v / base if v is not None and math.isfinite(v) and base and base > 0 else None, base)
        label[i] = str(r[a.time]).strip()
    if twice:
        raise ValueError(f"{len(twice)} rows share a {step} with another row{' of the same group' if a.by else ''} (first: {', '.join((*twice[0][0], label[twice[0][1]]))}): add them up first, or name the column that tells them apart with --by")
    newest, out, short, early = max(at), [], [], 0
    for key, g in groups.items():
        lo, hi = min(g), max(g)
        x = [g.get(i, (None, None))[0] for i in range(lo, hi + 1)]
        judged = 0
        early += hi < newest
        for end in range(hi - a.last + 1, hi + 1):
            r = usual(x[:end - lo + 1], per) if end >= lo else None
            if r:
                judged += 1
                bases = [b for _, b in g.values() if b]
                thin = bool(a.per and g[end][1] < statistics.median(bases) / 2)
                out.append({"group": ", ".join(key), "period": label[end], **r, "small_base": thin})
        if not judged:
            short.append(", ".join(key))
    words = f"{len(text)} values are no number (first: '{text[0]}')" if text else ""
    if not out:
        raise ValueError(f"no series can be judged: each needs a value for its newest {step} and at least 20 {step}s that a forecast can be tried on before it" + (f"; {words}" if words else ""))
    odd = sorted((r for r in out if r["unusual"]), key=lambda r: -r["times_the_limit"])
    holes = sum(max(g) - min(g) + 1 - len(g) for g in groups.values())
    chance = sum(r["by_chance"] for r in out)
    if a.json:
        print(json.dumps({"every": step, "season": per, "judged": len(out), "unusual": len(odd), "expected_by_chance": round(chance, 1),
                          "not_judged": short, "end_early": early, "missing_periods": holes, "not_numbers": len(text), "results": [{**r, "times_the_limit": min(r["times_the_limit"], 1e9)} for r in out]}, indent=2))
        return 1 if odd else 0
    n = lambda v: f"{v:,.0f}" if abs(v) >= 1000 else f"{v:.4g}"
    say = lambda r: (f"{r['group'] + ': ' if r['group'] else ''}{r['period']} {n(r['value'])}, expected {n(r['expected'])} from {r['forecast']}, usual {n(r['low'])} to {n(r['high'])}; "
                     f"{r['as_far'] or 'none'} of the {r['past']} {step}s before it missed by as much" + ("; its base is under half the usual one, so it swings more" if r["small_base"] else ""))
    for r in out if len(out) == 1 else odd[:a.show]:
        print(("UNUSUAL  " if r["unusual"] else "usual    ") + say(r))
    if len(odd) > a.show and len(out) > 1:
        print(f"  ... and {len(odd) - a.show} more (--show N)")
    if len(out) > 1:
        print(f"{len(odd)} of {len(out)} judged values are out of the ordinary; about {chance:.1f} would be by chance alone")
    if short:
        print(f"  ! {len(short)} series not judged (no value for their newest {step}, or under 20 {step}s to compare with): {'; '.join(short[:3])}{' ...' if len(short) > 3 else ''}")
    if early:
        print(f"  ! {early} series end before {label[newest]} and were judged at their own end")
    if words:
        print(f"  ! {words} and were passed over")
    if holes:
        print(f"  ! {holes} {step}s have no row and were passed over; if no row means 0, write the zeros")
    return 1 if odd else 0


TOTAL_NAME = re.compile(r"\W*(all|both|overall|combined|world|global)\b|e[ua]\d\d(_\d{4})?$|(sub-?|grand ?)?totals?\b|.*\btotals?\W*$|_T$", re.I)
NO_AMOUNT = re.compile(r"(^|[ _.-])(id|code|year|yr|zip|zipcode|postcode|lat|latitude|lon|lng|long|longitude|x|y|phone|month|day|week|rank|order|objectid|fid|row)([ _.-]|$)"
                       r"|(Id|ID|Code|Year)$|(?i:fips$|[_ ](num|no)$|(?<!total)[_ ](number|nbr)$|(^|[_ ])(bin|bbl|block|lot|tract|district|ccn|npi|sort|decimals|unit_mult|gps_?[xy])$|c[oó_]digo)", re.I)


def written_in(xs: list) -> float:
    """The step a column's numbers are written in: 0.01, 1, 5, 1000."""
    xs = [abs(x) for x in xs if x][:20000]
    for e in range(9, -10, -1):
        for k in (5, 1):
            u = k * 10.0 ** e
            if xs and u <= max(xs) / 20 and all(abs(x / u - round(x / u)) < 1e-6 * max(1, x / u * 1e-6) for x in xs):
                return u
    return 1e-9


def digits(x: float) -> float:
    """What agreement on x can prove, in digits: 3 for 1234, almost nothing for 500,000 (two round prices add up to a third)."""
    t = f"{abs(x):.9e}".split("e")[0].replace(".", "").rstrip("0")
    return math.log10(int(t) / (5 if t[-1:] == "5" else 1)) if t else 0.0


def table_key(rows: list, cols: list) -> tuple[list, dict]:
    """The fewest of cols that tell the rows apart (columns of many or long texts go first) -> (those, column -> its texts)."""
    text = {c: ["" if is_null(r.get(c)) else str(r[c]).strip() for r in rows] for c in cols}
    size = {c: (len(set(v)), sum(map(len, v[:200]))) for c, v in text.items()}
    keep = [c for c in cols if size[c][0] > 1]
    apart = lambda cs: len(set(zip(*(text[c] for c in cs))))
    full = apart(keep) if keep else 0
    for c in sorted(keep, key=size.get, reverse=True):
        rest = [d for d in keep if d != c]
        if rest and apart(rest) >= full:
            keep = rest
    return keep, text


def total_rows(rows: list, values: list | None = None, by: list | None = None) -> dict:
    """Levels of a column that hold the sum of other levels of it (Sex: Total; County: California), found from the numbers.
    -> {values, key, found: [{column, level, of, held, compared, values, kind}]}; kind: whole, part (a subtotal), named (its name says
    so and the others add up to it within 3%), unproved (only its name says so)."""
    # harvestwright: book avoiding-data-pitfalls-ben-jones tier - 2026-12-30 (ch. 4 has the pitfall, seen on charts; the method is ours, R-20261230-4)
    cols = list(dict.fromkeys(c for r in rows[:1000] for c in r if c is not None))
    amounts, mixed = [], []
    for c in cols:
        xs = [r.get(c) for r in rows if not is_null(r.get(c))]
        real = [n for n in map(num, xs) if n is not None and math.isfinite(n)]
        if c in (by or []) or NO_AMOUNT.search(c) or 2 * len(real) <= len(xs) or all(n == int(n) and 1800 <= n <= 2100 for n in real) or (min(real) > 0 and max(real) < 2 * min(real)):
            continue  # a year, a time stamp, a constant: the largest is less than any two together
        if not any(num(x) is None and TOTAL_NAME.match(str(x)) for x in xs):  # ages 0, 1, 2 ... Total are levels
            (amounts if len(real) >= 0.9 * len(xs) else mixed).append(c)
    key, text = table_key(rows, by or [c for c in cols if c not in amounts + mixed + (values or [])])

    def attribute(c) -> bool:
        """One value for each level of a key column, row after row: the number of a procedure or a school, not an amount."""
        for k in key:
            first, again = {}, 0
            for l, x in zip(text[k], (num(r.get(c)) for r in rows)):
                if x and first.setdefault(l, x) != x:
                    break
                again += bool(x)
            else:
                if again - len(first) >= 20:
                    return True
        return False

    values = values or list(itertools.islice((c for c in amounts if not attribute(c)), 6))
    data = [[v if (v := num(r.get(c))) is not None and math.isfinite(v) else None for c in values] for r in rows]
    unit = [written_in([d[m] for d in data if d[m] is not None]) for m in range(len(values))]
    slack = lambda n, m: unit[m] * math.sqrt(n) * 0.75  # what rounding n numbers can leave between a total and its parts

    def scan(own, others, amounts) -> tuple:
        slices, lines, heavy = {}, {}, set()
        for o, level, d in zip(others, own, amounts):
            t = lines.setdefault(o, {})
            t[level] = t.get(level, 0) + 1
            for m, v in enumerate(d):
                if v is not None:
                    g = slices.setdefault((o, m), {})
                    g[level] = g.get(level, 0.0) + v
        for (o, _), g in slices.items():  # a level with more rows here than any other is one that was written twice, not a total
            if len(lines[o]) > 1 and (two := sorted(lines[o].values())[-2:])[0] < two[1]:
                heavy.add((id(g), max(lines[o], key=lines[o].get)))
        order, slices, found = {l: i for i, l in enumerate(dict.fromkeys(own))}, [(m, g) for (_, m), g in slices.items() if len(g) > 2], {}
        if not slices:
            return found, order, slices
        full = max(len(g) for _, g in slices)

        def fits(v, parts, m, only=False):  # None: these numbers say nothing
            p = [x for x in parts if x]
            if only and p:  # a code with one code under it: the same thing twice
                return abs(p[0] - v) <= 1e-9 * abs(v) if abs(v) >= 20 * unit[m] else None
            if len(set(p)) < 2 or abs(v) < 20 * slack(len(p), m) or max(map(abs, p)) >= abs(v):
                return None
            return abs(sum(p) - v) <= max(slack(len(p), m), 1e-9 * abs(v))

        def judge(tests, tries=0):
            """tests: (fits, value, parts, m, no part missing). It holds where nine in ten do, half of those with a part missing too, and
            when so many equal digits do not come by chance for as many levels as were tried; a miss takes one digit back."""
            good, odds, held, seen = [], {}, 0, 0
            for m in range(len(values)):
                t = [x for x in tests if x[3] == m and x[0] is not None]
                yes = [x for x in t if x[0]]
                if yes and len(yes) >= 9 * sum(not x[0] and x[4] for x in t) and 2 * len(yes) >= len(t):
                    good, held, seen = good + [values[m]], held + len(yes), seen + len(t)
                    odds.update({round(abs(v) / unit[m]): min(5, math.log10(abs(v) / slack(n, m) / 2), 1 + digits(v)) for _, v, n, _, _ in yes})
            return (held, seen, good) if sum(odds.values()) - (seen - held) >= 3.5 + tries + math.log10(len(order)) else None

        def tested(level, parts):
            for m, g in slices:
                if g.get(level) and (id(g), level) not in heavy:
                    p = [g[k] for k in parts if k in g]
                    yield fits(g[level], p, m, len(parts) == 1), g[level], max(1, len(p)), m, len(p) == len(parts)

        for _ in range(8):  # what is found leaves the sums, and the next look may find the total above it
            new = {}
            tally = {k: {} for k in (1, 2, 3)}
            for m, g in slices:
                h = {l: v for l, v in g.items() if l not in found and v}
                if len(h) < 3:
                    continue
                second, first = sorted(map(abs, h.values()))[-2:]
                l = next(l for l, v in h.items() if abs(v) == first)
                if second < first and first >= 20 * slack(len(h) - 1, m):
                    rest = sum(h.values()) - h[l]
                    for k in (1, 2, 3) if second < 0.999 * first else (1,):
                        if len(h) - 1 < 2 * k:
                            continue
                        if len(set(h.values())) < 3 or (id(g), l) in heavy:  # equal parts: 2 rows beside 1 and 1
                            continue
                        tally[k].setdefault(l, []).append((abs(rest - k * h[l]) <= max(k * slack(len(h) - 1, m), 1e-9 * first), first, len(h) - 1, m, len(g) == full))
            for k, t in tally.items():
                new = new or {l: ("whole", "all the others" if k == 1 else f"the others, which hold it {k} times over", j) for l, tests in t.items() if (j := judge(tests))}
            if not new:  # codes: DE1 is the sum of DE11, DE12 ...
                codes = {l for l in order if l and l not in found and not re.search(r"\s", l)}
                kids = {}
                for l in (l for l in order if l in codes):
                    if up := next((l[:e] for e in range(len(l) - 1, 0, -1) if l[:e] in codes), None):
                        kids.setdefault(up, []).append(l)
                new = {l: ("part", f"the {len(p)} codes that begin with it" if len(p) > 1 else f"{p[0]}, the one code that begins with it", j) for l, p in kids.items() if (j := judge(list(tested(l, p))))}
            if not new and len(order) <= 3000:  # the rows right after or before it
                line = [l for l in order if l not in found]
                pos, top = {l: i for i, l in enumerate(line)}, {}
                for m, g in slices:
                    for l, v in g.items():
                        if l in pos and v > top.get((l, m), (0,))[0]:
                            top[l, m] = v, g
                for (l, m), (v, g) in top.items():
                    for side in (1, -1):
                        i, acc, n = pos[l] + side, 0.0, 0
                        while l not in new and 0 <= i < len(line) and acc <= v * 1.01:
                            x = g.get(line[i], 0.0)
                            acc, n = acc + x, n + bool(x)
                            if n > 1 and abs(acc - v) <= max(slack(n, m), 1e-9 * v):
                                parts = line[pos[l] + 1:i + 1] if side > 0 else line[i:pos[l]]
                                if j := judge(list(tested(l, parts)), 2):
                                    new[l] = "part", f"the {len(parts)} {'after' if side > 0 else 'before'} it ({parts[0]} to {parts[-1]})", j
                                break
                            i += side
            found.update(new)
            if not new or len(found) > 0.7 * len(order):
                break
        if not any(kind == "whole" or not of.endswith("that begins with it") for kind, of, _ in found.values()):
            found = {}  # only pairs of a code and a longer code: two records of one thing, not a tree of codes
        return found, order, slices

    out, seen_rows = [], set()
    for c in key:
        found, order, slices = scan(text[c], zip(*(text[k] for k in key if k != c)) if len(key) > 1 else itertools.repeat(()), data)
        seen_rows |= {i for i, l in enumerate(text[c]) if l in found}
        out += [{"column": c, "level": l, "kind": kind, "of": of, "held": j[0], "compared": j[1], "values": j[2]} for l, (kind, of, j) in found.items()]
        for l in order:
            if l and l not in found and TOTAL_NAME.match(l):
                near, places = [], [sum(n == m for n, _ in slices) for m in range(len(values))]
                for m in range(len(values)):
                    s = [(g[l], sum(v for k, v in g.items() if k != l and k not in found), max(v for k, v in g.items() if k != l)) for n, g in slices if n == m and g.get(l)]
                    if len(s) >= max(1, 0.1 * places[m]) and sum(v >= big for v, _, big in s) >= 0.9 * len(s) and 2 * sum(v > big for v, _, big in s) >= len(s) and sum(r for _, r, _ in s) >= 0.5 * sum(v for v, _, _ in s) > 0:
                        near.append((sum(r for _, r, _ in s) / sum(v for v, _, _ in s), len(s), values[m]))
                if near:
                    # a total stands in most places, a clinic called All Saints in one town
                    ok = [x for x in near if 1 <= round(x[0]) <= 3 and abs(x[0] / round(x[0]) - 1) <= 0.03 and 2 * x[1] >= places[values.index(x[2])]]
                    ratio, n, _ = (ok or near)[0]
                    out.append({"column": c, "level": l, "kind": "named" if ok else "unproved", "of": f"named like one, and the others add up to {ratio:.1%} of it", "held": 0, "compared": n,
                                "values": [x[2] for x in ok or near]})
    left = [i for i in range(len(rows)) if i not in seen_rows]
    if len(key) > 1 and 2 < len(left) <= 3000:  # a total row of its own, as at the foot of a pivot table: each row is a level
        found, *_ = scan([f"{' '.join(dict.fromkeys(text[k][i] for k in key if text[k][i]))} (row {i + 1})" for i in left], itertools.repeat(()), [data[i] for i in left])
        out += [{"column": "(row)", "level": l, "kind": kind, "of": of, "held": j[0], "compared": j[1], "values": j[2]} for l, (kind, of, j) in found.items()]
    return {"values": values, "key": key, "found": out}


def without_totals(rows: list, found: list, value: str) -> tuple[float, float]:
    """(sum of value over all rows, sum when no found total is added to its own parts)"""
    whole, drop, all_, once = {}, {}, 0.0, 0.0
    for f in found:
        if value in f["values"] and f["kind"] != "unproved":
            (whole if f["kind"] in ("whole", "named") else drop).setdefault(f["column"], []).append(f["level"])
    own = {int(re.search(r"\(row (\d+)\)$", l)[1]) for ls in (whole.pop("(row)", []), drop.pop("(row)", [])) for l in ls}
    for i, r in enumerate(rows, 1):
        v = num(r.get(value))
        if v is not None and math.isfinite(v):
            all_ += v
            if i in own:
                continue
            at = lambda c: "" if is_null(r.get(c)) else str(r[c]).strip()
            if all(at(c) == ls[0] for c, ls in whole.items()) and not any(at(c) in ls for c, ls in drop.items() if c not in whole):
                once += v
    return all_, once


def cmd_totals(a) -> int:
    rows = load(a.file)
    if not rows:
        raise ValueError(f"{a.file} has no rows")
    values, by = (v.split(",") if v else None for v in (a.value, a.by))
    for c in (values or []) + (by or []):
        if c not in rows[0]:
            raise ValueError(f"column '{c}' not in {list(rows[0])}")
    for c in values or []:
        if not any(num(r.get(c)) is not None for r in rows):
            raise ValueError(f"column '{c}' holds no numbers")
    if a.show < 0:
        raise ValueError("--show counts lines, from 0 up")
    if both := set(values or []) & set(by or []):
        raise ValueError(f"'{min(both)}' cannot be both a value and a column of levels")
    r = total_rows(rows, values, by)
    if not r["values"]:
        raise ValueError("no column of amounts found: name it with --value")
    if not r["key"]:
        raise ValueError("no column tells the rows apart: name the columns of levels with --by")
    sure = [f for f in r["found"] if f["kind"] != "unproved"]
    r["sums"] = {}
    for v in dict.fromkeys(v for f in sure for v in f["values"]):
        s, once = without_totals(rows, sure, v)
        if once:
            r["sums"][v] = {"all_rows": s, "without_them": once, "times": s / once}
    if a.json:
        print(json.dumps(r, indent=2))
        return 1 if sure else 0
    print(f"levels of {', '.join(r['key'])}; amounts in {', '.join(r['values'])}")
    for f in r["found"][:a.show]:
        held = f"; {f['held']:,} of {f['compared']:,} comparisons, {', '.join(f['values'][:3])}{' ...' if len(f['values']) > 3 else ''}" if f["held"] else ""
        print(f"{'?     ' if f['kind'] == 'unproved' else 'TOTAL '} {f['column']} = {f['level'] or '(blank)'}: {'the sum of ' if f['held'] else ''}{f['of']}{held}")
    if len(r["found"]) > a.show:
        print(f"  ... and {len(r['found']) - a.show} more (--show N)")
    for v, s in r["sums"].items():
        print(f"SUM({v}) over all rows is {s['all_rows']:,.10g}, {s['times']:.3g} times the {s['without_them']:,.10g} without them{' (the rows marked ? are still in it)' if len(sure) < len(r['found']) else ''}")
    if not sure:
        print("no level holds the sum of others" if not r["found"] else "no level is proved to hold the sum of others")
    return 1 if sure else 0


def qreg_line(x, y, tau, it=100):
    """Quantile regression of y on one x by iteratively reweighted least squares; returns (intercept, slope)."""
    X = [[1.0, v] for v in x]
    b = _ols(X, y)[0]
    for _ in range(it):
        w = []
        for (c, v), yi in zip(X, y):
            e = yi - b[0] - b[1] * v
            w.append((tau if e > 0 else 1 - tau) / max(abs(e), 1e-6))
        nb = _ols(X, y, w)
        if nb is None:
            break
        if abs(nb[0][0] - b[0]) + abs(nb[0][1] - b[1]) < 1e-9:
            b = nb[0]
            break
        b = nb[0]
    return b[0], b[1]


def _index_runs(root: Path, pattern: str) -> list[tuple[str, list[Path]]]:
    runs = []
    for p in sorted(root.iterdir()):
        if p.is_dir():
            files = sorted(f for f in p.rglob(pattern) if f.is_file())
            if files:
                runs.append((p.name, files))
        elif p.is_file() and p.match(pattern):
            runs.append((p.stem, [p]))
    return runs


def index_build(root: str, db: str, key: list[str], pattern: str = "*.csv") -> dict:
    """Rebuild a sqlite index of many run folders: drop and reload, never migrate.

    Each subfolder of ROOT holding files that match PATTERN is one run (its name is
    the run id, sorted by name, so date-prefixed names sort in time); a matching file
    directly in ROOT is a run of its own. One row per key per run."""
    rp = Path(root)
    if not rp.is_dir():
        raise ValueError(f"{root} is not a folder")
    runs = _index_runs(rp, pattern)
    if not runs:
        raise ValueError(f"no files matching {pattern} under {root}")
    tmp = db + ".tmp"
    for f in (tmp, tmp + "-wal", tmp + "-shm"):
        Path(f).unlink(missing_ok=True)
    con = sqlite3.connect(tmp)
    res = {"db": db, "runs": 0, "rows": 0, "skipped_no_key": 0}
    try:
        con.executescript(
            "CREATE TABLE runs (run TEXT PRIMARY KEY, path TEXT, files INTEGER, rows INTEGER);"
            "CREATE TABLE rows (run TEXT NOT NULL, key TEXT NOT NULL, data TEXT, PRIMARY KEY (run, key));"
            "CREATE INDEX rows_key ON rows (key);")
        with con:
            for name, files in runs:
                n = 0
                for f in files:
                    for r in load(str(f)):
                        if any(r.get(k) in (None, "") for k in key):
                            res["skipped_no_key"] += 1
                            continue
                        k = "|".join(str(r[k]).strip() for k in key)
                        con.execute("INSERT OR REPLACE INTO rows VALUES (?, ?, ?)",
                                    (name, k, json.dumps(r, sort_keys=True, default=str)))
                        n += 1
                con.execute("INSERT INTO runs VALUES (?, ?, ?, ?)", (name, str(files[0].parent), len(files), n))
                res["runs"] += 1
                res["rows"] += n
        con.execute("PRAGMA journal_mode=WAL")
    finally:
        con.close()
    for f in (db, db + "-wal", db + "-shm"):
        Path(f).unlink(missing_ok=True)
    os.replace(tmp, db)
    return res


def _index_con(db: str) -> sqlite3.Connection:
    if not Path(db).is_file():
        raise ValueError(f"{db} not found; run `dw.py index build` first")
    return sqlite3.connect(db)


def first_runs(db: str):
    """Every key of an `index build` file as it was in the first run that holds it, with the name of that run."""
    con = _index_con(db)
    try:
        for data, run in con.execute("SELECT data, MIN(run) FROM rows GROUP BY key"):
            yield {**json.loads(data), "run": run}
    except sqlite3.DatabaseError:
        raise ValueError(f"{db} is no file of `index build`, so --arrived COL is needed") from None
    finally:
        con.close()


def index_runs(db: str) -> list[dict]:
    """The runs with their rows, each held against the last whole one: after a short run the next good one is no news.
    A run that agrees with the short one before it is taken for whole: then the source itself got smaller."""
    con = _index_con(db)
    try:
        out, whole, before = [], None, None
        for run, files, n in con.execute("SELECT run, files, rows FROM runs ORDER BY run").fetchall():
            rows = {k: json.loads(d) for k, d in con.execute("SELECT key, data FROM rows WHERE run = ? ORDER BY rowid", (run,))}
            why = cut_short(whole[1], rows) if whole else ""
            if why and before and rows and not cut_short(before, rows) and not cut_short(rows, before):
                why = ""
            out.append({"run": run, "files": files, "rows": n, "short": f"against {whole[0]}: {why}" if why else ""})
            if not why:
                whole = run, rows
            before = rows if why else None
    finally:
        con.close()
    return out


def index_new(db: str, since: str) -> dict:
    """Keys in runs after SINCE (by run name) never seen in SINCE or any earlier run."""
    con = _index_con(db)
    try:
        if not con.execute("SELECT 1 FROM runs WHERE run = ?", (since,)).fetchone():
            raise ValueError(f"no run named {since!r}")
        rows = con.execute(
            "SELECT key, MIN(run) FROM rows WHERE run > ? AND key NOT IN "
            "(SELECT key FROM rows WHERE run <= ?) GROUP BY key ORDER BY MIN(run), key", (since, since)).fetchall()
    finally:
        con.close()
    return {"since": since, "new": [{"key": k, "first_run": r} for k, r in rows]}


def index_history(db: str, key: str) -> list[dict]:
    con = _index_con(db)
    try:
        out, prev = [], None
        for run, data in con.execute(
                "SELECT runs.run, rows.data FROM runs LEFT JOIN rows ON rows.run = runs.run AND rows.key = ? "
                "ORDER BY runs.run", (key,)):
            d = json.loads(data) if data else None
            ch = sorted(c for c in set(d or {}) | set(prev or {}) if (d or {}).get(c) != (prev or {}).get(c)) \
                if d is not None and prev is not None else []
            out.append({"run": run, "present": d is not None, "changed": ch, "row": d})
            if d is not None:
                prev = d
    finally:
        con.close()
    return out


def cmd_index(a) -> int:
    if a.action == "build":
        if not a.root or not a.key:
            raise ValueError("build needs --root and --key")
        r = index_build(a.root, a.db, [k.strip() for k in a.key.split(",") if k.strip()], a.glob)
        print(json.dumps(r, indent=2) if a.json else
              f"{r['db']}: {r['runs']} runs, {r['rows']} rows" + (f"  ({r['skipped_no_key']} rows without a key skipped)" if r["skipped_no_key"] else ""))
        return 0
    if a.action == "runs":
        rs = index_runs(a.db)
        print(json.dumps(rs, indent=2) if a.json else
              "\n".join(f"{r['run']}  files {r['files']}  rows {r['rows']}" + (f"  cut short? {r['short']}" if r["short"] else "") for r in rs))
        return 0
    if a.action == "new":
        if not a.since:
            raise ValueError("new needs --since RUN")
        r = index_new(a.db, a.since)
        if a.json:
            print(json.dumps(r, indent=2))
        else:
            print(f"{len(r['new'])} keys first seen after {a.since}")
            for x in r["new"][: a.show]:
                print(f"  + {x['key']}  ({x['first_run']})")
        return 1 if r["new"] else 0
    if a.action in ("history", "seen"):
        if not a.keys:
            raise ValueError(f"{a.action} needs one or more keys")
        out = {k: index_history(a.db, k) for k in a.keys}
        if a.action == "seen":
            out = {k: [h["run"] for h in v if h["present"]] for k, v in out.items()}
            if a.json:
                print(json.dumps(out, indent=2))
            else:
                for k, v in out.items():
                    print(f"{k}: " + (f"{len(v)} runs, first {v[0]}, last {v[-1]}" if v else "never seen"))
            return 0 if all(out.values()) else 1
        if a.json:
            print(json.dumps(out, indent=2, default=str))
        else:
            for k, hist in out.items():
                print(k)
                for h in hist:
                    mark = ("changed " + ", ".join(h["changed"])) if h["changed"] else ("present" if h["present"] else "absent")
                    print(f"  {h['run']}: {mark}")
        return 0
    raise ValueError(f"unknown action {a.action}")


# ---------- find: rows by meaning ----------

STOPWORDS = frozenset(
    "a about above after again all also am an and any are as at be because been before being below between both but by can "
    "could did do does doing down during each few for from further had has have having he her here him his how i if in into "
    "is it its just me more most my no nor not now of off on once only or other our out over own same she should so some "
    "such than that the their them then there these they this those through to too under until up very was we were what "
    "when where which while who whom why will with would you your".split())
# C#, F#, C++ (C++17 too): sqlite's word index drops the sign, so C# and C++ both became "c". They get a word of their own.
# harvestwright: sickn33-agentic-awesome-skills https://github.com/sickn33/agentic-awesome-skills tier - 2026-12-23
SIGN_NAME = re.compile(r"(?<![^\W_])([a-z])(\+\+|#)(?![^\W\d_]|[+#])", re.I)


def sign_words(text: str) -> list[str]:
    return [f"sign{m[1].lower()}{'plus' if m[2] == '++' else 'sharp'}" for m in SIGN_NAME.finditer(text)]


def find_index(con: sqlite3.Connection, path: str, cols: list[str], idcol: str | None) -> int:
    """Word index of the text columns in sqlite's own full-text search, rebuilt when the file, the columns or the id
    change. Vectors live in a second table under a hash of their text, so a new pull embeds only new texts."""
    st = Path(path).stat()
    src = json.dumps([Path(path).name, st.st_size, st.st_mtime_ns, cols, idcol, ENCODING, "signs"])
    con.execute("CREATE TABLE IF NOT EXISTS find_meta (src TEXT, n INTEGER)")
    con.execute("CREATE TABLE IF NOT EXISTS find_vec (h TEXT PRIMARY KEY, v BLOB)")
    con.execute("CREATE TEMP TABLE IF NOT EXISTS find_skip (id TEXT PRIMARY KEY)")
    con.execute("DROP TABLE IF EXISTS temp.find_mine")
    con.execute("CREATE TEMP TABLE find_mine AS SELECT ? AS src", (src,))
    old = con.execute("SELECT src, n FROM find_meta").fetchone()
    if old and old[0] == src:
        return old[1]
    seen, n = set(), 0

    def rows():
        nonlocal n
        for n, r in enumerate(iter_rows(path), 1):
            seen.update(c for c in (*cols, idcol) if c in r)
            rid = r.get(idcol) if idcol else None
            texts = ["" if is_null(r.get(c)) else str(r[c]) for c in cols]
            yield (str(n if is_null(rid) else rid), *texts, " ".join(sign_words("\n".join(texts))))

    con.isolation_level = None  # one explicit transaction: a failed build leaves the old index in place
    con.execute("BEGIN IMMEDIATE")
    try:
        con.execute("DROP TABLE IF EXISTS find_rows")
        con.execute(f"CREATE VIRTUAL TABLE find_rows USING fts5(id UNINDEXED, {', '.join(f'c{i}' for i in range(len(cols)))}, signs, "
                    "tokenize='porter unicode61 remove_diacritics 2')")
        con.executemany(f"INSERT INTO find_rows VALUES ({', '.join('?' * (len(cols) + 2))})", rows())
        gone = [c for c in (*cols, idcol) if c and c not in seen]
        if not n or gone:
            raise ValueError(f"{path}: " + (f"no column {', '.join(gone)}" if n else "no rows"))
        con.execute("DELETE FROM find_meta")
        con.execute("INSERT INTO find_meta VALUES (?, ?)", (src, n))
        con.execute("COMMIT")
    except BaseException:
        con.execute("ROLLBACK")
        raise
    finally:
        con.isolation_level = ""
    return n


@contextmanager
def index_view(con: sqlite3.Connection):
    """One unchanging view of the index for the reads inside, and no lock on the file after them. Refuses when another
    process has rebuilt the index since find_index: a row number would then name another row."""
    con.execute("BEGIN")
    try:
        if not con.execute("SELECT 1 FROM find_meta JOIN temp.find_mine USING (src)").fetchone():
            raise ValueError("another call rebuilt this index meanwhile (the file changed, or --db serves two files); run again")
        yield
    finally:
        con.commit()


def word_rank(con: sqlite3.Connection, query: str, ncols: int, pool: int) -> list[tuple[int, float]]:
    """The POOL rows that share the most telling words with the query (BM25, word forms folded, the first column
    counted twice): (rowid, score), the best at 1."""
    words = re.findall(r"[^\W_]+", SIGN_NAME.sub(" ", query).lower())
    terms = dict.fromkeys([*sign_words(query), *(w for w in words if w not in STOPWORDS)])
    if not terms:
        return []
    weights = ", ".join(["0.0", "2.0" if ncols > 1 else "1.0"] + ["1.0"] * (ncols - 1))
    hits = con.execute("SELECT rowid, rank FROM find_rows WHERE find_rows MATCH ? AND rank MATCH ? "
                       "AND id NOT IN (SELECT id FROM temp.find_skip) ORDER BY rank LIMIT ?",
                       (" OR ".join(f'"{w}"' for w in terms), f"bm25({weights})", pool)).fetchall()
    best = -hits[0][1] if hits else 0
    return [(i, -s / best if best > 0 else 1.0) for i, s in hits]


def embed(texts: list[str], model: str, url: str) -> list[list[float]]:
    """One vector per text from an Ollama server."""
    import urllib.request  # slow to import, and only this needs it
    req = urllib.request.Request(url.rstrip("/") + "/api/embed", headers={"Content-Type": "application/json"},
                                 data=json.dumps({"model": model, "input": texts, "truncate": True}).encode())
    with urllib.request.urlopen(req, timeout=300) as r:
        return json.load(r)["embeddings"]


def vectors(con: sqlite3.Connection, texts: list[str], model: str, url: str, batch: int = 32) -> dict[str, array]:
    """Unit vectors by text, from the cache where it has them."""
    keys = {t: hashlib.sha1(f"{model} {t}".encode("utf-8", "replace")).hexdigest() for t in texts}
    out = {}
    for t, h in keys.items():
        hit = con.execute("SELECT v FROM find_vec WHERE h = ?", (h,)).fetchone()
        if hit:
            out[t] = array("f", hit[0])
    todo = sorted((t for t in keys if t not in out), key=len)
    parts = [todo[k:k + batch] for k in range(0, len(todo), batch)]
    pool = ThreadPoolExecutor(4)  # four requests at once ran 3 to 5 times as many texts a second as one
    try:
        for part, got in zip(parts, pool.map(lambda p: embed(p, model, url), parts)):
            for t, v in zip(part, got):
                size = math.sqrt(sum(x * x for x in v)) or 1.0
                out[t] = array("f", (x / size for x in v))
                con.execute("INSERT OR REPLACE INTO find_vec VALUES (?, ?)", (keys[t], out[t].tobytes()))
            con.commit()
    except (OSError, KeyError, ValueError) as e:
        raise ValueError(f"no embeddings from {url} ({e}); start the server and pull {model}, or run "
                         "without --embed for the word ranking") from None
    finally:
        pool.shutdown(cancel_futures=True)
    return out


def find(con: sqlite3.Connection, queries: list[str], ncols: int, pool: int = 200, model: str | None = None,
         url: str = "http://127.0.0.1:11434", share: float = 0.8, chars: int = 1000) -> list[dict]:
    """Per query {rowid: score}. Words choose the pool; with a model, meaning orders it: SHARE of the score is the
    cosine between query and row, the rest the word score."""
    gemma, text = "embeddinggemma" in (model or ""), {}  # trained with two prompts; other models get the plain text
    with index_view(con):
        out = [{i: s for i, s in word_rank(con, q, ncols, pool)} for q in queries]
        for i in {i for hits in out for i in hits} if model else ():
            first, *rest = con.execute(f"SELECT {', '.join(f'c{c}' for c in range(ncols))} FROM find_rows WHERE rowid = ?", (i,)).fetchone()
            title, body = (first, " ".join(rest)) if rest else ("", first)
            text[i] = f"title: {title or 'none'} | text: {body[:chars]}" if gemma else f"{title} {body[:chars]}".strip()
    if model:
        asked = [f"task: search result | query: {q}" if gemma else q for q in queries]
        vec = vectors(con, [*asked, *text.values()], model, url)
        out = [{i: share * sum(map(operator.mul, vec[a], vec[text[i]])) + (1 - share) * s for i, s in hits.items()}
               for a, hits in zip(asked, out)]
    return out


def cmd_find(a) -> int:
    cols = [c.strip() for c in a.text.split(",") if c.strip()]
    queries = list(a.query)
    if a.queries:
        queries += [l.strip() for l in Path(a.queries).read_text(encoding="utf-8-sig").splitlines() if l.strip() and l[0] != "#"]
    if not cols or not queries or a.top < 1 or a.pool < 1:
        raise ValueError("give --text columns, at least one query, and --top and --pool of 1 or more")
    seen = Path(a.seen) if a.seen else None
    if seen:
        seen.open("a").close()  # a path that cannot be written fails here, not after a long search
    had = seen.read_text(encoding="utf-8-sig") if seen else ""
    con = sqlite3.connect(a.db or ":memory:", timeout=60)
    try:
        n = find_index(con, a.file, cols, a.id)
        con.executemany("INSERT OR IGNORE INTO temp.find_skip VALUES (?)", ((i,) for i in had.split("\n")))
        con.commit()  # or the open transaction keeps a read lock on --db, and a second process fails
        scored = find(con, queries, len(cols), min(a.pool, n), a.embed, a.embed_url)
        best = {}  # a row that answers several queries is listed once, where it fits best
        for q, hits in enumerate(scored):
            for i, s in hits.items():
                if i not in best or s > best[i][0]:
                    best[i] = (s, q)
        out = []
        with index_view(con):
            for q, query in enumerate(queries):
                top = sorted(((s, i) for i, (s, k) in best.items() if k == q), key=lambda x: (-x[0], x[1]))[:a.top]
                rows = [(s, con.execute("SELECT * FROM find_rows WHERE rowid = ?", (i,)).fetchone()) for s, i in top]
                out.append({"query": query, "candidates": len(scored[q]),
                            "hits": [{"id": r[0], "score": round(s, 3), "text": dict(zip(cols, r[1:]))} for s, r in rows]})
    finally:
        con.close()
    if seen:
        with open(seen, "a", encoding="utf-8") as f:
            f.write("\n" * (had[-1:] not in ("", "\n")) + "".join(f"{h['id']}\n" for q in out for h in q["hits"]))
    if a.json:
        print(json.dumps({"rows": n, "queries": out}, indent=2, ensure_ascii=False))
    else:
        for q in out:
            print(f"## {q['query']}  ({len(q['hits'])} of {q['candidates']} candidates, {n} rows)")
            for h in q["hits"]:
                first, *rest = (" ".join(v.split()) for v in h["text"].values())
                print(f"{h['score']:.2f} {h['id']}  {first[:160]}")
                if a.show > 0 and any(rest):
                    print(f"      {' '.join(rest)[:a.show]}")
    return 0 if any(q["hits"] for q in out) else 1


def note_sections(folder: Path) -> list[tuple[str, str, str]]:
    """Every "## " section of the reference pages: page, heading, text. A "## " inside a code block is not a heading."""
    out = []
    for page in sorted(folder.glob("*.md")):
        head, text, fenced = None, [], False
        for line in page.read_text(encoding="utf-8").splitlines():
            if line.lstrip().startswith("```"):
                fenced = not fenced
            if line.startswith("## ") and not fenced:
                if head:
                    out.append((page.name, head, "\n".join(text).strip()))
                head, text = line[3:].strip(), []
            elif head:
                text.append(line)
        if head:
            out.append((page.name, head, "\n".join(text).strip()))
    return out


def cmd_about(a) -> int:
    folder = Path(__file__).resolve().parents[1] / "references"
    notes = note_sections(folder) if folder.is_dir() else []
    if not notes:
        raise ValueError("the notes come with the plugin, not with the Python package: "
                         "https://github.com/m4bwav/datawright/tree/main/skills/datawright/references")
    name = " ".join(a.name).strip().lower()
    if not name:
        for page in dict.fromkeys(p for p, _, _ in notes):
            print(f"references/{page}: " + ", ".join(h for p, h, _ in notes if p == page))
        return 0
    words = [w.lower() for w in a.name]
    hits = [n for n in notes if n[1].lower() == name]
    if not hits and all(any(n[1].lower() == w for n in notes) for w in words):
        hits = [n for w in dict.fromkeys(words) for n in notes if n[1].lower() == w]  # several commands at once
    hits = hits or [n for n in notes if name in n[1].lower()]
    if not hits:
        near = difflib.get_close_matches(name, [h.lower() for _, h, _ in notes], n=3)
        raise ValueError(f"no notes on {name!r}" + (f"; did you mean {' or '.join(near)}?" if near else "; `about` alone lists them"))
    for page, head, text in hits:
        print(f"# {head} (references/{page})\n\n{text}\n")
    return 0


class _Parser(argparse.ArgumentParser):
    """Python before 3.14 reads an option value such as -1,10,0,0 as another option and stops."""

    def __init__(self, *args, **kw):
        super().__init__(*args, **kw)
        self._negative_number_matcher = re.compile(r"-\.?\d")


def main(argv=None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = _Parser(prog="dw.py", description=__doc__.split("\n")[0])
    ap.add_argument("--encoding", default="utf-8-sig", help="text encoding of input files")
    sub = ap.add_subparsers(dest="cmd", required=True, metavar="COMMAND")
    d = sub.add_parser("diff", help="change data capture between two snapshots")
    d.add_argument("old", help="the earlier snapshot, CSV or JSON"); d.add_argument("new", help="the later snapshot")
    d.add_argument("--key", required=True, help="key column(s), comma separated")
    d.add_argument("--fields", help="fields that matter (default: all non-key columns)")
    d.add_argument("--move", type=float, help="numeric change threshold as a fraction, e.g. 0.10")
    d.add_argument("--min-rows", type=int, default=30, help="fewer rows than this are called thin (default 30)")
    d.add_argument("--show", type=int, default=10, help="changed rows to print")
    d.add_argument("--json", action="store_true", help="print the result as JSON")
    sm = sub.add_parser("same", help="whether a query written anew still gives the old rows")
    sm.add_argument("old", help="what the old query gave, CSV or JSON"); sm.add_argument("new", help="what the new one gave on the same input")
    sm.add_argument("--key", required=True, help="column(s) that name one row of the result, comma separated")
    sm.add_argument("--fields", help="compare these columns only (default: all)")
    sm.add_argument("--tol", type=float, default=1e-9, help="how far two numbers may lie apart, as a share of their size (default 1e-9; 1e-6 for 32-bit floats)")
    sm.add_argument("--show", type=int, default=5, help="rows to print that differ (default 5)")
    sm.add_argument("--json", action="store_true", help="print the result as JSON")
    ta = sub.add_parser("tally", help="the same counts and sums on both sides of a step, group by group")
    ta.add_argument("a", help="the source, or the older pull; CSV or JSON"); ta.add_argument("b", help="what was built from it, or the newer pull")
    ta.add_argument("--by", required=True, help="column(s) both files can be grouped by, comma separated; day=date when the names differ (A=B)")
    ta.add_argument("--per", choices=list(UNIT), help="group dates in --by by this period")
    ta.add_argument("--sum", help="number column(s) to add up; amount=total when the names differ")
    ta.add_argument("--count", help="a column that already holds row counts, as in a summary (n, or n=orders)")
    ta.add_argument("--limit", type=float, default=0.0, help="let a group move by less than this share (default 0)")
    ta.add_argument("--show", type=int, default=10, help="groups to print (default 10)")
    ta.add_argument("--json", action="store_true", help="print the result as JSON")
    p = sub.add_parser("profile", help="per-column profile with thin-data flags")
    p.add_argument("file", help="CSV file, or JSON holding a list of objects")
    p.add_argument("--min-rows", type=int, default=30, help="a column with fewer filled values is marked thin (default 30)")
    p.add_argument("--json", action="store_true", help="print the result as JSON")
    p.add_argument("--schema-out", help="write a draft schema JSON to this path")
    dk = sub.add_parser("duck", help="the read_csv call with which DuckDB reads a CSV file whole, proved against Python's csv module")
    dk.add_argument("file", help="CSV file, plain or .gz")
    dk.add_argument("--header", choices=["auto", "yes", "no"], default="auto", help="whether the first row holds names (default auto)")
    dk.add_argument("--json", action="store_true", help="print the result as JSON")
    k = sub.add_parser("check", help="validate a file against a saved schema")
    k.add_argument("file", help="CSV file, or JSON holding a list of objects")
    k.add_argument("--schema", required=True, help="rules to test, written by profile --schema-out and edited by hand")
    k.add_argument("--min-rows", type=int, default=30, help="a column with fewer filled values is reported thin (default 30)")
    k.add_argument("--key", help="key column(s) for sample labels (default: row number)")
    k.add_argument("--show", type=int, default=5, help="sample keys to print per failed rule (default 5)")
    k.add_argument("--json", action="store_true", help="print the result as JSON")
    sd = sub.add_parser("schema-diff", help="label schema changes major/minor/patch and suggest a bump")
    sd.add_argument("old", help="the earlier schema file")
    sd.add_argument("new", help="the later schema file")
    sd.add_argument("--for", dest="side", choices=("files", "readers", "both"), help="call major what breaks this side: files that kept to OLD, programs that read by OLD, or both")
    sd.add_argument("--json", action="store_true", help="print the result as JSON")
    u = sub.add_parser("upsert", help="insert or update rows into sqlite by key")
    u.add_argument("file", help="CSV file, or JSON holding a list of objects"); u.add_argument("db", help="sqlite file, made when it is missing")
    u.add_argument("--table", required=True, help="table to write to, made when it is missing")
    u.add_argument("--key", required=True, help="key column(s), comma separated")
    u.add_argument("--delete", action="store_true", help="FILE is the whole table: remove the rows it lacks, unless it looks cut short")
    u.add_argument("--keep-filled", action="store_true", help="a blank in FILE leaves the value in the table (default: the blank replaces it, and is counted)")
    u.add_argument("--max-drop", type=float, default=0.2, help="--delete: refuse a file that lacks more than this share of the keys (default 0.2; 1 = no check)")
    u.add_argument("--json", action="store_true", help="print the result as JSON")
    g = sub.add_parser("groups", help="scan groups for medians that differ, with FDR correction")
    g.add_argument("file", help="CSV file, or JSON holding a list of objects")
    g.add_argument("--group", required=True, help="column that names the group")
    g.add_argument("--value", required=True, help="number whose median is compared")
    g.add_argument("--min-rows", type=int, default=30, help="a smaller group is reported thin and not tested (default 30)")
    g.add_argument("--fdr", type=float, default=0.10, help="share of flagged groups that may be chance (false discovery rate, default 0.10)")
    g.add_argument("--boot", type=int, default=1000, help="bootstrap draws for the error of each median (default 1000)")
    g.add_argument("--seed", type=int, default=0, help="seed of the draws (default 0)")
    g.add_argument("--json", action="store_true", help="print the result as JSON")
    lv = sub.add_parser("level", help="which level of a hierarchy (city, area, block) to take a group median at, or a blend")
    lv.add_argument("file", help="CSV file, or JSON holding a list of objects")
    lv.add_argument("--value", required=True, help="number to compare, e.g. price per square foot")
    lv.add_argument("--levels", required=True, help="group columns, broad to fine, comma separated, e.g. city,area,block")
    lv.add_argument("--key", help="unit column(s): rows of one unit (a home sold twice) are held out together")
    lv.add_argument("--relative", action="store_true", help="misses in percent: exp of the mean absolute log error, minus 1 (prices, rents)")
    lv.add_argument("--min-rows", type=int, default=30, help="the usual rule to compare with: finest group this large")
    lv.add_argument("--seed", type=int, default=0, help="seed that decides which rows are held out (default 0)")
    lv.add_argument("--out", help="all rows plus what the advice in use expects for each, from other rows only")
    lv.add_argument("--json", action="store_true", help="print the result as JSON")
    c = sub.add_parser("compare", help="two groups: sample ratio check, permutation p, bootstrap CI")
    c.add_argument("file", help="CSV file, or JSON holding a list of objects")
    c.add_argument("--group", required=True, help="column that holds the two group names")
    c.add_argument("--value", required=True, help="number to compare")
    c.add_argument("--ratio", help="planned split, e.g. 50:50, in alphabetical order of group names (default equal)")
    c.add_argument("--key", help="unit key column(s); flags keys found in both groups")
    c.add_argument("--stat", choices=["mean", "median"], default="mean", help="what to compare (default mean)")
    c.add_argument("--perm", type=int, default=2000, help="shuffles for the p-value (default 2000, 0 = none)")
    c.add_argument("--boot", type=int, default=2000, help="bootstrap draws for the interval (default 2000)")
    c.add_argument("--min-rows", type=int, default=30, help="a smaller group is called thin (default 30)")
    c.add_argument("--seed", type=int, default=0, help="seed of the shuffles and draws (default 0)")
    c.add_argument("--json", action="store_true", help="print the result as JSON")
    ru = sub.add_parser("rules", help="find rules between columns that nearly every row keeps, and the rows that break them")
    ru.add_argument("file", help="CSV file, or JSON holding a list of objects")
    ru.add_argument("--schema", help="add the rules to this schema file for check, or start one")
    ru.add_argument("--cols", help="only rules that name one of these columns, comma separated")
    ru.add_argument("--key", help="key column(s) to name a row by (default: row number)")
    ru.add_argument("--most", type=float, default=0.02, help="the largest share of rows that may break a rule (default 0.02)")
    ru.add_argument("--all", action="store_true", help="print the rules that hold in every row too")
    ru.add_argument("--show", type=int, default=12, help="broken rules to print (default 12)")
    ru.add_argument("--json", action="store_true", help="print the result as JSON")
    ve = sub.add_parser("versions", help="history table from dated pulls: which version of a row held on a date, and join events to it")
    ve.add_argument("action", choices=["add", "check", "at", "join"], help="put pulls into the history, test it, print the table on a date, or give each fact the version of its date")
    ve.add_argument("db", help="sqlite file with the history; check, at and join also read a CSV or JSON history made elsewhere")
    ve.add_argument("args", nargs="*", help="add: the pulls; at: the date; join: the file with the facts")
    ve.add_argument("--key", required=True, help="key column(s) of the history, comma separated")
    ve.add_argument("--table", help="table in the sqlite file (needed by add; else only when it holds several histories)")
    ve.add_argument("--on", help="add: day (or day and time) of the one pull; default: the date in the file name")
    ve.add_argument("--track", help="add: only a change in these columns opens a new version; the others are overwritten in every version of the key")
    ve.add_argument("--ignore", help="add: columns to leave out, such as a fetch time")
    ve.add_argument("--columns-changed", action="store_true", help="add: accept a pull whose columns differ from the history")
    ve.add_argument("--partial", action="store_true", help="add: a pull holds only new and changed rows, so a missing key is not gone")
    ve.add_argument("--max-drop", type=float, default=0.2, help="add: refuse a pull that lacks more than this share of the keys (default 0.2)")
    ve.add_argument("--from", dest="start", default="valid_from", help="column with the start of a version (default valid_from)")
    ve.add_argument("--to", dest="end", default="valid_to", help="column with its end (default valid_to); empty means it still holds")
    ve.add_argument("--closed", action="store_true", help="the end day still belongs to the version (default: it is the first day of the next)")
    ve.add_argument("--date", dest="when", help="join: column with the day or time of each fact")
    ve.add_argument("--fact-key", help="join: the key column(s) in the facts when they have other names")
    ve.add_argument("--from-start", action="store_true", help="join: facts older than the first pull get the first version")
    ve.add_argument("--out", help="at, join: write the rows to this CSV")
    ve.add_argument("--show", type=int, default=5, help="examples to print (default 5)")
    ve.add_argument("--json", action="store_true", help="print the result as JSON")
    j = sub.add_parser("join", help="report key cardinality and row counts before a join")
    j.add_argument("left", help="the left table, CSV or JSON"); j.add_argument("right", help="the right table")
    j.add_argument("--key", required=True, help="key column(s) of the left table, comma separated")
    j.add_argument("--right-key", help="key column(s) of the right table, when they have other names")
    j.add_argument("--expect", choices=["one-to-one", "many-to-one", "one-to-many"], help="exit 1 when the keys do not fit this kind of join")
    j.add_argument("--json", action="store_true", help="print the result as JSON")
    t = sub.add_parser("series", help="time column health: duplicates, order, gaps, offsets, stuck values")
    t.add_argument("file", help="CSV file, or JSON holding a list of objects")
    t.add_argument("--time", required=True, help="column with the time stamp")
    t.add_argument("--key", help="series key column(s); checks each series apart")
    t.add_argument("--json", action="store_true", help="print the result as JSON")
    tt = sub.add_parser("totals", help="find the rows that hold the sum of other rows, before a SUM counts them twice")
    tt.add_argument("file", help="CSV file, or JSON holding a list of objects")
    tt.add_argument("--value", help="column(s) of amounts, comma separated (default: up to 6 found by their numbers)")
    tt.add_argument("--by", help="column(s) of levels, comma separated (default: the fewest that tell the rows apart)")
    tt.add_argument("--show", type=int, default=20, help="levels to print (default 20)")
    tt.add_argument("--json", action="store_true", help="print the result as JSON")
    la = sub.add_parser("late", help="how much of each recent day, week or month is in while rows still arrive")
    la.add_argument("file", help="CSV file, or JSON holding a list of objects")
    la.add_argument("--event", required=True, help="column with the day it happened")
    la.add_argument("--arrived", help="column with the day the row came in (created, recorded, first seen); leave it out "
                    "when FILE comes from `index build`: the first run that holds a key counts")
    la.add_argument("--by", choices=list(UNIT), default="month", help="length of a period (default month)")
    la.add_argument("--count", help="column with the number of rows per line, or an amount to add up")
    la.add_argument("--as-of", help="look at the file as it stood on this day (default: the last arrival)")
    la.add_argument("--since", help="learn only from what happened from this day on")
    la.add_argument("--horizon", type=int, help="days after the event when a row counts as final (default: a third of the history, at most 365)")
    la.add_argument("--enough", type=float, default=0.95, help="share of a period that is enough (default 0.95)")
    la.add_argument("--show", type=int, default=6, help="finished periods to list")
    la.add_argument("--json", action="store_true", help="print the result as JSON")
    o = sub.add_parser("corr", help="Pearson and Spearman pairs, for pruning predictors (not cause)")
    o.add_argument("file", help="CSV file, or JSON holding a list of objects")
    o.add_argument("--cols", help="columns to test (default: all numeric)")
    o.add_argument("--min", type=float, default=0.9, help="list pairs with |r| at or above this")
    o.add_argument("--perm", type=int, default=0, help="permutations for a p-value per pair")
    o.add_argument("--shape", action="store_true", help="pairs that corr cannot see: curves that turn, and categories")
    o.add_argument("--to", help="rank every column, categories too, by how much it says about this one")
    o.add_argument("--show", type=int, default=10, help="with --shape or --to: pairs to print of each sort (default 10)")
    o.add_argument("--seed", type=int, default=0, help="seed of the shuffles (default 0)")
    o.add_argument("--json", action="store_true", help="print the result as JSON")
    bn = sub.add_parser("bins", help="mean or rate of Y per quantile bin of X: shape a straight line hides")
    bn.add_argument("file", help="CSV file, or JSON holding a list of objects")
    bn.add_argument("--x", required=True, help="number to cut into bins")
    bn.add_argument("--y", required=True, help="number or 0/1 outcome to average in each bin")
    bn.add_argument("--bins", type=int, default=10, help="bins with about the same number of rows (default 10)")
    bn.add_argument("--min-rows", type=int, default=30, help="fewest rows a bin")
    bn.add_argument("--by", help="one table per value of this column (loan type, county)")
    bn.add_argument("--json", action="store_true", help="print the result as JSON")
    n = sub.add_parser("range", help="NEW rows outside TRAIN's numeric range or categories")
    n.add_argument("train", help="the rows the model was fitted on, CSV or JSON"); n.add_argument("new", help="the rows to predict")
    n.add_argument("--cols", help="columns to check, comma separated (default: all shared ones)")
    n.add_argument("--key", help="key column(s) for sample labels (default: row number)")
    n.add_argument("--json", action="store_true", help="print the result as JSON")
    f = sub.add_parser("lift", help="AUC, lift by depth and best cut-off of a scored file")
    f.add_argument("file", help="CSV file, or JSON holding a list of objects")
    f.add_argument("--score", required=True, help="column with the model's score, higher = more likely")
    f.add_argument("--label", required=True, help="0/1, yes/no or true/false outcome column")
    f.add_argument("--depths", help="fractions of rows, e.g. 0.05,0.1,0.2")
    f.add_argument("--benefit", help="value per row of TP,FP,FN,TN against doing nothing, e.g. 10,-2,0,0")
    f.add_argument("--budget", type=int, help="most rows you can target")
    f.add_argument("--deploy-rate", type=float, help="positive rate expected in use")
    f.add_argument("--json", action="store_true", help="print the result as JSON")
    v = sub.add_parser("drift", help="PSI, empty share and new categories between two snapshots")
    v.add_argument("old", help="the rows the model was fitted on, or the last pull"); v.add_argument("new", help="the new pull")
    v.add_argument("--cols", help="columns to compare, comma separated (default: all shared ones)")
    v.add_argument("--psi", type=float, default=0.2, help="warn above this PSI (convention, default 0.2)")
    v.add_argument("--json", action="store_true", help="print the result as JSON")
    s = sub.add_parser("split", help="stable hash train/test split by key")
    s.add_argument("file", help="CSV file, or JSON holding a list of objects")
    s.add_argument("--key", required=True, help="column(s) that decide the side: rows with the same key stay together")
    s.add_argument("--test", type=float, default=0.2, help="share of rows for the test file (default 0.2)")
    s.add_argument("--seed", default="0", help="another value gives another split (default 0)")
    s.add_argument("--out-train", required=True, help="file for the training rows")
    s.add_argument("--out-test", required=True, help="file for the test rows")
    m = sub.add_parser("sim", help="Monte Carlo from 90%% ranges with the flaw-of-averages gap")
    m.add_argument("file", help="CSV with name,dist,lo,hi: one line per input")
    m.add_argument("--expr", required=True, help="arithmetic over input names, e.g. rent*12/cap")
    m.add_argument("--n", type=int, default=10000, help="trials (default 10000)")
    m.add_argument("--seed", type=int, default=0, help="seed of the trials (default 0)")
    m.add_argument("--over", type=float, action="append", help="report P(result > X); repeatable")
    m.add_argument("--tol", type=float, default=0.02, help="largest P5/P95 move between seeds")
    m.add_argument("--json", action="store_true", help="print the result as JSON")
    b = sub.add_parser("calibrate", help="hit rate of 90%% ranges and Brier score of probabilities")
    b.add_argument("file", help="CSV with lo,hi,actual or p,outcome: one line per estimate")
    b.add_argument("--nominal", type=float, default=0.9, help="share the ranges were meant to hold (default 0.9)")
    b.add_argument("--json", action="store_true", help="print the result as JSON")
    r = sub.add_parser("rate", help="beta posterior interval for a rate from few hits")
    r.add_argument("--hits", type=int, required=True, help="tries where it happened")
    r.add_argument("--misses", type=int, required=True, help="tries where it did not")
    r.add_argument("--prior-lo", type=float, help="low end of a 90%% range you believed before the data; goes with --prior-hi")
    r.add_argument("--prior-hi", type=float, help="high end of that range")
    r.add_argument("--json", action="store_true", help="print the result as JSON")
    e = sub.add_parser("dedupe", help="one row per key: exact repeats vs conflicting rows")
    e.add_argument("file", help="CSV file, or JSON holding a list of objects")
    e.add_argument("--key", required=True, help="column(s) that should be unique, comma separated")
    e.add_argument("--keep", choices=("first", "last", "merge"), default="first", help="row to keep per key; merge also fills its blanks from the others (default first)")
    e.add_argument("--out", required=True, help="file for the kept rows")
    e.add_argument("--show", type=int, default=5, help="conflicting keys to print (default 5)")
    e.add_argument("--json", action="store_true", help="print the result as JSON")
    w = sub.add_parser("fd", help="does one column set determine another: duplicated facts that drift")
    w.add_argument("file", help="CSV file, or JSON holding a list of objects")
    w.add_argument("--given", help="column(s) that should decide the others, comma separated")
    w.add_argument("--determines", help="column(s) that should have one value per --given")
    w.add_argument("--scan", action="store_true", help="list single-column dependencies that hold")
    w.add_argument("--show", type=int, default=5, help="keys with more than one value to print (default 5)")
    w.add_argument("--json", action="store_true", help="print the result as JSON")
    pe = sub.add_parser("peers", help="which source writes its numbers in another unit than the other sources",
                        description="Name the source whose numbers stand a steady factor from the others. Needs an honest majority: "
                        "with as many wrong sources as right ones, or more, it names right ones too.")
    pe.add_argument("file", help="CSV file, or JSON holding a list of objects")
    pe.add_argument("--by", required=True, help="column(s) that say what is measured, comma separated (model,size)")
    pe.add_argument("--source", required=True, help="column that says who gave the number (shop, station, feed)")
    pe.add_argument("--value", required=True, help="the number to compare, above 0")
    pe.add_argument("--far", type=float, default=5.0, help="name a source at this factor or more from the others (default 5)")
    pe.add_argument("--min-groups", type=int, default=3, help="groups a source must share with others to be judged (default 3)")
    pe.add_argument("--json", action="store_true", help="print the result as JSON")
    z = sub.add_parser("normalize", help="fold case and whitespace spellings with a saved, reapplied map")
    z.add_argument("file", help="CSV file, or JSON holding a list of objects")
    z.add_argument("--cols", required=True, help="text columns to fold, comma separated")
    z.add_argument("--map", help="a map saved earlier (columns column,from,to) to apply again, or a pairs file from near")
    z.add_argument("--out", required=True, help="file for the folded rows")
    z.add_argument("--map-out", help="save the map used, for the next pull")
    z.add_argument("--show", type=int, default=10, help="folded spellings to print per column (default 10)")
    z.add_argument("--json", action="store_true", help="print the result as JSON")
    nr = sub.add_parser("near", help="different spellings that may name one thing, for a person to confirm")
    nr.add_argument("file", help="CSV file, or JSON holding a list of objects")
    nr.add_argument("--cols", required=True, help="name column; more columns (address, city) are compared together with it")
    nr.add_argument("--min", type=float, default=0.6, help="how close a pair must be, up to 1 (default 0.6; 0.7 lists fewer wrong pairs and misses more)")
    nr.add_argument("--out", help="write the pairs as CSV with an empty ok column, for normalize --map")
    nr.add_argument("--show", type=int, default=20, help="pairs to print (default 20)")
    nr.add_argument("--json", action="store_true", help="print the result as JSON")
    q = sub.add_parser("ratio", help="IAAO ratio study: level, COD, PRD, PRB, VEI of assessed value vs sale price; "
                       "exit 1 when a range is missed, 2 when no group has 2 usable sales")
    q.add_argument("file", help="CSV file, or JSON holding a list of objects")
    q.add_argument("--value", required=True, help="assessed or estimated value column")
    q.add_argument("--price", required=True, help="sale price column (time-adjusted if you have it)")
    q.add_argument("--by", help="group column (class, neighbourhood)")
    q.add_argument("--trim", type=float, default=1.5, help="IQR fence multiplier, 0 = no trim")
    q.add_argument("--log-trim", action="store_true", help="trim on log ratios (right-skewed data)")
    q.add_argument("--conf", type=float, default=0.90, help="confidence level of the intervals; a range counts as missed only when the whole interval is outside (IAAO uses 0.90)")
    q.add_argument("--tiers", type=int, default=0, help="with --by: compare each group to all sales in the same price tier "
                   "(N quantiles, e.g. 10), so a group of dear homes is not flagged just for the overall regressivity")
    q.add_argument("--quantile", action="store_true", help="quantile regression of ratio on log price at q10/q50/q90")
    q.add_argument("--cod-max", type=float, default=15.0, help="largest COD that passes (default 15, homes)")
    q.add_argument("--cod-min", type=float, default=5.0, help="a COD below this hints at values copied from sales (default 5)")
    q.add_argument("--json", action="store_true", help="print the result as JSON")
    cf = sub.add_parser("conformal", help="split conformal prediction intervals with a coverage check")
    cf.add_argument("calib", help="held-out rows with target and prediction, never used in fitting")
    cf.add_argument("--new", help="rows to give intervals; with the target present, coverage is checked")
    cf.add_argument("--target", required=True, help="column with the real value")
    cf.add_argument("--pred", help="point prediction column (or use --lo/--hi)")
    cf.add_argument("--lo", help="lower quantile prediction column: conformalized quantile regression")
    cf.add_argument("--hi", help="upper quantile prediction column")
    cf.add_argument("--alpha", type=float, default=0.1, help="share of rows the range may miss (default 0.1)")
    cf.add_argument("--relative", action="store_true", help="multiplicative band from log residuals (prices)")
    cf.add_argument("--by", help="report coverage per group")
    cf.add_argument("--per-group", action="store_true", help="give each --by group its own width, not only a check")
    cf.add_argument("--min-group", type=int, default=100, help="a group with fewer rows uses the overall width")
    cf.add_argument("--date", help="date column (YYYY-MM-DD): recalibrate every month on the latest known rows, "
                    "those of --new included once their target is known")
    cf.add_argument("--lag", type=int, default=60, help="with --date: days before a target becomes known")
    cf.add_argument("--window", type=int, default=1000, help="with --date: latest rows used (per group); rows dated "
                    "the same as the oldest of them all count, so month-dated files use whole months")
    cf.add_argument("--feedback", type=float, default=0.0, help="with --date: tighten or loosen a group's level by "
                    "this times its latest coverage error (adaptive conformal inference; 0.1 is a fair start)")
    cf.add_argument("--lat", help="with --lon: weight calibration rows by distance (spatial conformal)")
    cf.add_argument("--lon", help="longitude column, goes with --lat")
    cf.add_argument("--near", type=int, nargs="?", const=30, help="with --lat/--lon/--pred: move each prediction by the median error of its "
                    "K nearest calibration rows and size its range by their spread (default 30; 10 for a few hundred measuring stations)")
    cf.add_argument("--bandwidth", type=float, default=2.0, help="kernel bandwidth in km for --lat/--lon")
    cf.add_argument("--out", help="file for the --new rows with their ranges")
    cf.add_argument("--json", action="store_true", help="print the result as JSON")
    od = sub.add_parser("order", help="which rows of a ranked list are really ahead, from pairs of calibration rows")
    od.add_argument("calib", help="held-out rows with target and prediction, never used in fitting")
    od.add_argument("--new", required=True, help="the rows to rank by their prediction")
    od.add_argument("--target", required=True, help="column with the real value in the calibration rows")
    od.add_argument("--pred", required=True, help="prediction column, in both files")
    od.add_argument("--wrong", type=float, default=0.2, help="how often a pair with the lead asked for may turn out the other way round (default 0.2)")
    od.add_argument("--relative", action="store_true", help="measure leads in percent, not in units (prices)")
    od.add_argument("--key", help="column to print beside each row")
    od.add_argument("--top", type=int, default=20, help="rows to print (default 20)")
    od.add_argument("--out", help="file for all rows, best first, with rank, rank_best, rank_worst and ahead_of_next")
    od.add_argument("--json", action="store_true", help="print the result as JSON")
    tp = sub.add_parser("top", help="how sure a place on a top list is when the values are estimates with a published error")
    tp.add_argument("file", help="CSV file, or JSON holding a list of objects: one row per place, school, hospital")
    tp.add_argument("--value", required=True, help="column with the estimate")
    tp.add_argument("--se", help="column with its standard error")
    tp.add_argument("--margin", help="column with its margin of error (plus or minus), at --level")
    tp.add_argument("--low", help="column with the lower end of its interval, at --level")
    tp.add_argument("--high", help="column with the upper end")
    tp.add_argument("--level", type=float, default=95, help="confidence of the margin or interval in percent (default 95; the American Community Survey prints 90)")
    tp.add_argument("--size", type=float, default=0.1, help="how many make the list: a share (0.1, the default) or a number (25)")
    tp.add_argument("--lowest", action="store_true", help="the list is of the lowest values, not the highest")
    tp.add_argument("--key", help="column to print beside each row")
    tp.add_argument("--top", type=int, default=20, help="rows to print (default 20)")
    tp.add_argument("--out", help="file for all rows, in order, with rank, on_list and chance")
    tp.add_argument("--json", action="store_true", help="print the result as JSON")
    rs = sub.add_parser("repeat", help="repeat-sales price index (BMN / Case-Shiller) from sales of the same homes")
    rs.add_argument("file", help="CSV file, or JSON holding a list of objects")
    rs.add_argument("--id", required=True, help="home / parcel id column")
    rs.add_argument("--date", required=True, help="sale date column, ISO (YYYY-MM-DD or YYYY-MM)")
    rs.add_argument("--price", required=True, help="sale price column")
    rs.add_argument("--by-period", choices=["month", "quarter", "year"], default="quarter", help="length of an index period (default quarter)")
    rs.add_argument("--weighted", action="store_true", help="Case-Shiller interval weights (long gaps count less)")
    rs.add_argument("--min-pairs", type=int, default=10, help="flag periods touched by fewer pairs")
    rs.add_argument("--by", help="area column: one index per area, thin areas joined to the nearest")
    rs.add_argument("--lat", help="with --by and --lon: coordinates, to find the nearest area")
    rs.add_argument("--lon", help="longitude column, goes with --lat")
    rs.add_argument("--weights", help="with --by: CSV of area and size (homes, value) for a total that weighs areas by size, not by sales")
    rs.add_argument("--weight-col", default="weight", help="size column in --weights (default: weight)")
    rs.add_argument("--min-half", type=int, default=40, help="with --by: pairs that must touch both periods of a step (default 40)")
    rs.add_argument("--out", help="with --by: write area, period, index as CSV")
    rs.add_argument("--json", action="store_true", help="print the result as JSON")
    hd = sub.add_parser("hedonic", help="log-price regression: implicit attribute prices, pricing error, Moran's I")
    hd.add_argument("file", help="CSV file, or JSON holding a list of objects")
    hd.add_argument("--target", required=True, help="sale price column")
    hd.add_argument("--x", help="numeric attribute columns, comma separated (log them first if skewed)")
    hd.add_argument("--cat", help="category columns, comma separated; the most common level is the base")
    hd.add_argument("--key", help="id column for the underpriced list; with --area use the home's id, so its other sales are not its neighbours")
    hd.add_argument("--lat", help="latitude column; with --lon the errors are tested for location"); hd.add_argument("--lon", help="longitude column, goes with --lat")
    hd.add_argument("--k", type=int, default=8, help="nearest neighbours for Moran's I")
    hd.add_argument("--area", type=int, nargs="?", const=16, default=0, metavar="K",
                    help="take the area out of the pricing errors, using the K nearest rows (16 if no number is given)")
    hd.add_argument("--perms", type=int, default=499, help="shuffles for the Moran's I test (default 499)")
    hd.add_argument("--seed", type=int, default=0, help="seed of the shuffles (default 0)")
    hd.add_argument("--show", type=int, default=10, help="homes priced low to print (default 10)")
    hd.add_argument("--out", help="rows with fitted value and pricing error")
    hd.add_argument("--json", action="store_true", help="print the result as JSON")
    us = sub.add_parser("unsmooth", help="Geltner reverse filter for appraisal-smoothed returns")
    us.add_argument("file", help="CSV file, or JSON holding a list of objects")
    us.add_argument("--col", required=True, help="period return column, oldest first")
    us.add_argument("--a", type=float, help="smoothing weight; default: lag-1 autocorrelation")
    us.add_argument("--out", help="file for the rows with the unsmoothed return")
    us.add_argument("--json", action="store_true", help="print the result as JSON")
    sp = sub.add_parser("spar", help="price index from sales and one assessment roll, for a market or per area: no repeat sales needed")
    sp.add_argument("file", help="CSV file, or JSON holding a list of objects")
    sp.add_argument("--price", required=True, help="sale price column")
    sp.add_argument("--value", required=True, help="assessed value column; every row from the same roll")
    sp.add_argument("--date", required=True, help="sale date column (YYYY-MM-DD)")
    sp.add_argument("--id", help="home column: finds repeated rows and values taken from more than one roll")
    sp.add_argument("--by", help="area column: one index per area as well")
    sp.add_argument("--by-period", choices=["month", "quarter", "year"], default="year", help="length of an index period (default year)")
    sp.add_argument("--shrink", type=float, default=10, help="sales in a period at which an area counts half and the market half (default 10; 0 = area alone)")
    sp.add_argument("--min-sales", type=int, default=10, help="flag periods with fewer sales")
    sp.add_argument("--out", help="write period, index and sales as CSV, per area with --by")
    sp.add_argument("--json", action="store_true", help="print the result as JSON")
    db = sub.add_parser("debias-weights", help="sample weights that cut AVM regressivity (Fair Property Tax surrogate)")
    db.add_argument("file", help="CSV file, or JSON holding a list of objects")
    db.add_argument("--price", required=True, help="sale price column of the training sales")
    db.add_argument("--rho", type=float, default=1.0, help="strength; 0 = plain least squares")
    db.add_argument("--col", default="debias_w", help="name of the weight column written with --out")
    db.add_argument("--out", help="file for the rows with their weight")
    db.add_argument("--json", action="store_true", help="print the result as JSON")
    hz = sub.add_parser("hazard", help="hazard rate and event probability implied by a credit spread")
    hz.add_argument("--spread", type=float, required=True, help="annual spread as a decimal (0.02), or bp with --bps")
    hz.add_argument("--bps", action="store_true", help="--spread is in basis points")
    hz.add_argument("--recovery", type=float, default=0.4, help="recovery rate R (default 0.40)")
    hz.add_argument("--years", default="1,3,5", help="horizons, comma separated")
    hz.add_argument("--json", action="store_true", help="print the result as JSON")
    sv = sub.add_parser("survival", help="Kaplan-Meier time-to-event with censoring (days on market, time to sale)")
    sv.add_argument("file", help="CSV file, or JSON holding a list of objects")
    sv.add_argument("--time", required=True, help="duration column (days listed, months to default)")
    sv.add_argument("--event", required=True, help="1/true/yes/sold = happened; anything else = censored (still waiting)")
    sv.add_argument("--group", help="column to split by; two groups also get a log-rank test")
    sv.add_argument("--conf", type=float, default=0.95, help="confidence of the bands (default 0.95)")
    sv.add_argument("--curve", action="store_true", help="print the step curve with bands")
    sv.add_argument("--json", action="store_true", help="print the result as JSON")
    us = sub.add_parser("usual", help="is the newest value of a series out of the ordinary, or do its months just swing that much")
    us.add_argument("file", help="CSV file, or JSON holding a list of objects, one row per period (and group)")
    us.add_argument("--time", required=True, help="column of the period: 2026-03-31, 2026-W14, 2026-03, 2026-Q1 or 2026")
    us.add_argument("--value", required=True, help="column to judge")
    us.add_argument("--per", help="divide by this column first: visits per bed, errors per 1,000 calls")
    us.add_argument("--by", help="column(s) that tell the series apart, comma separated")
    us.add_argument("--last", type=int, default=1, help="judge the newest N periods, each from its own past (default 1)")
    us.add_argument("--season", type=int, help="periods in a season (default 12 months, 4 quarters, 52 weeks, 7 days, 5 working days; 1: none)")
    us.add_argument("--show", type=int, default=20, help="unusual values to print (default 20)")
    us.add_argument("--json", action="store_true", help="print the result as JSON")
    sf = sub.add_parser("shift", help="did the number of rows change at a date, beyond season and the usual swings")
    sf.add_argument("file", help="CSV file, or JSON holding a list of objects")
    sf.add_argument("--date", required=True, help="date column, ISO (YYYY-MM-DD, or YYYY-MM with --every month)")
    sf.add_argument("--event", required=True, help="the day it took effect, YYYY-MM-DD")
    sf.add_argument("--announced", help="the day it became known, when earlier")
    sf.add_argument("--count", help="column of totals to add up; default: each row counts one")
    sf.add_argument("--every", choices=["month", "week"], default="month", help="period to count by (default month)")
    sf.add_argument("--window", type=int, default=0, help="months or weeks after the event to judge (default: all, up to a year)")
    sf.add_argument("--from", dest="start", help="ignore rows before this day (bad or sparse early dates)")
    sf.add_argument("--until", help="last day the file is complete for; default: the period of the newest row is left out")
    sf.add_argument("--as-is", action="store_true", help="the file is right: no row means 0, repeated rows count, unreadable totals are skipped")
    sf.add_argument("--json", action="store_true", help="print the result as JSON")
    ix = sub.add_parser("index", help="rebuildable sqlite index over many run folders: new --since, history, seen")
    ix.add_argument("action", choices=["build", "runs", "new", "history", "seen"], help="build the index, list the runs, list new keys, or look up keys")
    ix.add_argument("db", help="sqlite file (a cache: rebuilt, never migrated; keep it out of git)")
    ix.add_argument("keys", nargs="*", help="keys for history or seen (joined with | when the key has several columns)")
    ix.add_argument("--root", help="build: folder whose subfolders (or files) are the runs")
    ix.add_argument("--key", help="build: key column(s), comma separated")
    ix.add_argument("--glob", default="*.csv", help="build: file pattern inside each run (default *.csv)")
    ix.add_argument("--since", help="new: run name; list keys never seen up to and including it")
    ix.add_argument("--show", type=int, default=50, help="rows to print (default 50)")
    ix.add_argument("--json", action="store_true", help="print the result as JSON")
    fi = sub.add_parser("find", help="rows by meaning: a word index picks candidates, a local embedding model may rank them")
    fi.add_argument("file", help="CSV file, or JSON holding a list of objects")
    fi.add_argument("query", nargs="*", help="a full sentence, worded as the row itself might be; several are cheap")
    fi.add_argument("--queries", help="file with one query per line (# comments)")
    fi.add_argument("--text", required=True, help="text columns, comma separated; the first (a title) counts twice")
    fi.add_argument("--id", help="column that names a row (default: its number)")
    fi.add_argument("--db", help="keep the index and the vectors in this sqlite file; rebuilt when FILE changes")
    fi.add_argument("--embed", metavar="MODEL", help="rank the candidates by meaning with this Ollama model, e.g. embeddinggemma")
    fi.add_argument("--embed-url", default="http://127.0.0.1:11434", help="address of the Ollama server that runs --embed (default this computer)")
    fi.add_argument("--pool", type=int, default=200, help="candidates per query the word index hands over (default 200)")
    fi.add_argument("--top", type=int, default=10, help="rows to print per query (default 10)")
    fi.add_argument("--show", type=int, default=200, help="characters of the other text columns to print; 0 for none")
    fi.add_argument("--seen", help="file of row ids to leave out; the rows shown are added to it")
    fi.add_argument("--json", action="store_true", help="print the result as JSON")
    ab = sub.add_parser("about", help="print the notes of a command: how to read it and what it cannot see")
    ab.add_argument("name", nargs="*", help="one or more commands, or a section of the reference pages; none lists them all")
    a, rest = ap.parse_known_args(argv)
    words = {"find": "query", "index": "keys", "versions": "args"}.get(a.cmd)
    if rest and (not words or any(r.startswith("-") for r in rest)):
        ap.error("unrecognized arguments: " + " ".join(rest))
    if rest:  # older argparse (seen on 3.10) ends a "*" positional at the first option and leaves the words after it over
        setattr(a, words, getattr(a, words) + rest)
    global ENCODING
    ENCODING = a.encoding
    try:
        return {"diff": cmd_diff, "same": cmd_same, "tally": cmd_tally, "profile": cmd_profile, "upsert": cmd_upsert, "check": cmd_check, "rules": cmd_rules, "versions": cmd_versions, "duck": cmd_duck,
                "schema-diff": cmd_schema_diff,
                "groups": cmd_groups, "level": cmd_level, "join": cmd_join, "compare": cmd_compare,
                "series": cmd_series, "late": cmd_late, "totals": cmd_totals, "corr": cmd_corr, "bins": cmd_bins, "range": cmd_range,
                "lift": cmd_lift, "drift": cmd_drift, "split": cmd_split,
                "sim": cmd_sim, "calibrate": cmd_calibrate, "rate": cmd_rate,
                "dedupe": cmd_dedupe, "spar": cmd_spar, "normalize": cmd_normalize, "near": cmd_near, "fd": cmd_fd, "peers": cmd_peers,
                "ratio": cmd_ratio, "conformal": cmd_conformal, "order": cmd_order, "top": cmd_top, "repeat": cmd_repeat,
                "hedonic": cmd_hedonic, "unsmooth": cmd_unsmooth, "debias-weights": cmd_debias_weights, "survival": cmd_survival, "hazard": cmd_hazard, "shift": cmd_shift, "usual": cmd_usual, "index": cmd_index, "find": cmd_find, "about": cmd_about}[a.cmd](a)
    except (OSError, ValueError, OverflowError, csv.Error, sqlite3.Error) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
