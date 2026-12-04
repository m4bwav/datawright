# Handoff: datawright

State 2026-12-04: v0.3.1 public at m4bwav/datawright (MIT, wiki incl. Upsert page). Installed locally from the `datawright` marketplace (m4bwav/datawright). dw.py diff + profile + upsert (sqlite, keyed, idempotent), 9 unit tests pass. Evals: 21/21 (T-20261204-4, 7 cases x 3 runs, headless `claude -p`, incl. upsert action-2). Versions confirmed on PyPI: DuckDB 2.0.1, polars 2.2.0, deltalake 1.7.0 (R-20261204-2).

## Eval harness
`python tests/evals_run.py [--only id,id] [--runs 3]` (fixtures in tests/fixtures): per case, a fresh dir with fixtures (old.csv/new.csv; assessor.csv for outcome-1), `claude -p PROMPT --output-format stream-json --verbose --allowedTools "Bash Read Write Skill Glob Grep"`, pass = Skill call naming datawright (or none for decoys) plus the case's evidence. Use the full claude.CMD path on Windows.

## Next
- Value/judge cases (holdout) once there are 3 outcome cases; baseline run without the skill.
- Possible: dated snapshot store helper (`dw.py snapshot`).
- Next refresh due 2027-01-03 (practice and testing tracks still thin).
