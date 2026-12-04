# Handoff: datawright

State 2026-12-04: v0.3.1 public at m4bwav/datawright (MIT, wiki incl. Upsert page). Installed locally from the `datawright` marketplace (m4bwav/datawright). dw.py diff + profile + upsert (sqlite, keyed, idempotent), 9 unit tests pass. Evals: 6/6 (T-20261204-3, one run per case, headless `claude -p`). Versions confirmed on PyPI: DuckDB 2.0.1, polars 2.2.0, deltalake 1.7.0 (R-20261204-2).

## Eval harness
The runner lives only in a session scratchpad: per case, a fresh dir with fixtures (old.csv/new.csv; assessor.csv for outcome-1), `claude -p PROMPT --output-format stream-json --verbose --allowedTools "Bash Read Write Skill Glob Grep"`, pass = Skill call naming datawright (or none for decoys) plus the case's evidence. Use the full claude.CMD path on Windows. Worth committing as tests/evals_run.py next time.

## Next
- Commit the eval runner; raise runs to 3 per case; add an upsert action case.
- Possible: dated snapshot store helper (`dw.py snapshot`).
- Next refresh due 2027-01-03 (practice and testing tracks still thin).
