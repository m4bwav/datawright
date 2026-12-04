#!/usr/bin/env python3
"""Run skills/datawright/evals/evals.json headless with the installed plugin.

  python tests/evals_run.py [--only id,id] [--runs N] [--workdir DIR]

Each case gets a fresh dir with fixtures (old.csv/new.csv; assessor.csv for
outcome-1), runs `claude -p` with stream-json, and reports whether the Skill
tool loaded datawright, the Bash commands, and whether diff.json exists.
Grade against each case's expectations. Not part of the unittest suite.
"""
import argparse, concurrent.futures as cf, json, os, shutil, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIX = ROOT / "tests" / "fixtures"
CLAUDE = shutil.which("claude")  # claude.CMD on Windows: needs the full path


def run(e, work, n=1):
    d = Path(work) / f'{e["id"]}-r{n}'
    shutil.rmtree(d, ignore_errors=True); d.mkdir(parents=True)
    for f in (["assessor.csv"] if e["id"] == "outcome-1" else ["old.csv", "new.csv"]):
        shutil.copy(FIX / f, d)
    p = subprocess.run([CLAUDE, "-p", e["prompt"], "--output-format", "stream-json", "--verbose",
                        "--permission-mode", "acceptEdits", "--allowedTools", "Bash Read Write Skill Glob Grep",
                        "--max-turns", "15"], cwd=d, capture_output=True, text=True, encoding="utf-8", timeout=900)
    (d / "trace.jsonl").write_text(p.stdout, encoding="utf-8")
    skill, cmds, final = False, [], ""
    for line in p.stdout.splitlines():
        try:
            j = json.loads(line)
        except ValueError:
            continue
        if j.get("type") == "assistant":
            for c in j["message"].get("content", []):
                if c.get("type") == "tool_use":
                    if c["name"] == "Skill" and "datawright" in str(c["input"]):
                        skill = True
                    if c["name"] == "Bash":
                        cmds.append(c["input"].get("command", "")[:150])
        if j.get("type") == "result":
            final = j.get("result", "")
    rows = None
    if (d / "parcels.db").exists():
        import sqlite3
        try:
            c = sqlite3.connect(d / "parcels.db")
            rows = c.execute("select count(*), count(distinct id) from parcels").fetchone()
            c.close()
        except Exception as x:
            rows = str(x)
    return {"id": e["id"], "run": n, "db_rows": rows, "decoy": e.get("decoy", False), "skill": skill,
            "diff_json": (d / "diff.json").exists(), "bash": cmds, "final": final[:700]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only"); ap.add_argument("--workdir"); ap.add_argument("--runs", type=int, default=1)
    a = ap.parse_args()
    if not CLAUDE:
        sys.exit("claude not on PATH")
    ev = json.loads((ROOT / "skills/datawright/evals/evals.json").read_text(encoding="utf-8"))["evals"]
    if a.only:
        ev = [e for e in ev if e["id"] in a.only.split(",")]
    work = a.workdir or tempfile.mkdtemp(prefix="dw-evals-")
    with cf.ThreadPoolExecutor(6) as x:
        jobs = [(e, n) for e in ev for n in range(1, a.runs + 1)]
        for r in x.map(lambda t: run(t[0], work, t[1]), jobs):
            print(json.dumps(r, ensure_ascii=False), "\n")
    print("traces in", work)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
