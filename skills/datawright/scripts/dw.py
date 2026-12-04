#!/usr/bin/env python3
"""dw.py - datawright helpers, standard library only.

  dw.py diff OLD NEW --key COL [--fields a,b] [--move 0.10] [--json] [--min-rows 30]
      Change data capture between two snapshots (CSV or JSON list of objects).
      Fingerprints each row by key + chosen fields and reports
      new / dropped / changed / unchanged, plus per-field appeared / gone counts.
      --move: a numeric field only counts as changed when it moves by more
      than this fraction (0.10 = 10 percent).
      Exit 0 = no changes, 1 = changes found, 2 = usage or input error.

  dw.py profile FILE [--min-rows 30] [--json]
      Row count, nulls, distinct, min/max/median per column; columns with
      fewer than --min-rows non-null values are marked "thin".
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import statistics
import sys
from pathlib import Path

NULLS = {"", "null", "none", "na", "n/a", "nan"}


def load(path: str) -> list[dict]:
    p = Path(path)
    text = p.read_text(encoding="utf-8-sig")
    if p.suffix.lower() in (".json", ".jsonl", ".ndjson"):
        s = text.strip()
        if p.suffix.lower() != ".json" or (s and s[0] != "["):
            return [json.loads(l) for l in s.splitlines() if l.strip()]
        data = json.loads(s or "[]")
        if isinstance(data, dict):
            for v in data.values():
                if isinstance(v, list):
                    data = v
                    break
        if not isinstance(data, list):
            raise ValueError(f"{path}: expected a JSON list of objects")
        return [r for r in data if isinstance(r, dict)]
    return list(csv.DictReader(text.splitlines()))


def is_null(v) -> bool:
    return v is None or (isinstance(v, str) and v.strip().lower() in NULLS)


def num(v):
    if is_null(v) or isinstance(v, bool):
        return None
    try:
        return float(str(v).replace(",", "").replace("$", "").strip())
    except ValueError:
        return None


def norm(v) -> str:
    if is_null(v):
        return ""
    n = num(v)
    if n is not None:
        return str(int(n)) if n.is_integer() and abs(n) < 1e15 else repr(n)
    return str(v).strip()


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
        k = tuple(norm(r.get(c)) for c in key)
        if k in out:
            dup += 1
        out[k] = r
    if dup:
        print(f"warning: {label} has {dup} duplicate key(s); last row kept", file=sys.stderr)
    return out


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
    return res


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
        elif present:
            s = sorted(str(v) for v in present)
            info.update(type="text", min=s[0], max=s[-1])
        else:
            info.update(type="empty")
        info["status"] = "thin" if len(present) < min_rows else "ok"
        out["columns"][c] = info
    return out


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
        for f in r["fields"]:
            if r["appeared"][f] or r["gone"][f] or r["moved"][f]:
                print(f"  {f}: appeared {r['appeared'][f]}  gone {r['gone'][f]}  changed {r['moved'][f]}")
        for c in r["changed"][: a.show]:
            print(f"  ~ {c['key']}: " + "; ".join(f"{k} {v[0]!r} -> {v[1]!r}" for k, v in c["fields"].items()))
        if thin:
            print(f"thin: fewer than {a.min_rows} rows on one side; counts are not a trend")
    return 1 if n_change else 0


def cmd_profile(a) -> int:
    p = profile(load(a.file), a.min_rows)
    if a.json:
        print(json.dumps(p, indent=2, default=str))
        return 0
    print(f"{p['rows']} rows (thin below {a.min_rows} non-null values)")
    for c, i in p["columns"].items():
        extra = f" min {i['min']} max {i['max']}" if "min" in i else ""
        if "median" in i:
            extra += f" median {i['median']:g}"
        print(f"  {c}: {i['type']} nulls {i['nulls']} distinct {i['distinct']}{extra} [{i['status']}]")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="dw.py", description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    d = sub.add_parser("diff", help="change data capture between two snapshots")
    d.add_argument("old"); d.add_argument("new")
    d.add_argument("--key", required=True, help="key column(s), comma separated")
    d.add_argument("--fields", help="fields that matter (default: all non-key columns)")
    d.add_argument("--move", type=float, help="numeric change threshold as a fraction, e.g. 0.10")
    d.add_argument("--min-rows", type=int, default=30)
    d.add_argument("--show", type=int, default=10, help="changed rows to print")
    d.add_argument("--json", action="store_true")
    p = sub.add_parser("profile", help="per-column profile with thin-data flags")
    p.add_argument("file")
    p.add_argument("--min-rows", type=int, default=30)
    p.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    try:
        return cmd_diff(a) if a.cmd == "diff" else cmd_profile(a)
    except (OSError, ValueError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
