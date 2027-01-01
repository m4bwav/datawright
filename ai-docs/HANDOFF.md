# Handoff: datawright

State 2027-01-01: 0.44.0: `schema-diff` names whom a change breaks, `--for files|readers|both` (R-20270101-3). 0.43.0 adds `corr --to COL` and `corr --shape` (R-20270101-2). 0.42.0 compares keys as text in every command (R-20270101-1). Not built: an option that matches 007 with 7 on purpose; the output names such keys instead.

State 2026-12-31: 0.41.0 adds `dw.py rules` (finds what nearly every row keeps between its columns, names the rows that break it, and writes the rules for `check`; R-20261231-4). 0.40.0 adds `dw.py tally` (does a table add up to its source, and which past months did a new pull move; R-20261231-3). Not built: advice for pulls by "changed since", and a file of corrections kept beside the raw data; both need a test with fresh sessions.

State 2026-12-31: 0.39.0 adds `dw.py same` (does a rewritten query still give the old rows; R-20261231-1) and keeps ids of 16 digits and more, and ids with an underscore, apart (R-20261231-2). Not built: a page of polars traps, since polars is not installed here and nothing was run on it.

State 2026-12-30: 0.38.0 makes `upsert` and `versions add` count the values that an empty field replaces, and adds `upsert --keep-filled` (R-20261230-5). Not built: a run that only says what `upsert` would do.

State 2026-12-30: 0.37.0 adds `dw.py totals` (rows that hold the sum of other rows; R-20261230-4) and a line about them in `profile`. Not built: totals over a choice of levels that do not stand together (the EU among countries); a warning in `profile` for numbers that people rounded by hand.

State 2026-12-30: 0.36.0 adds `dw.py usual` (is the newest number of a series out of the ordinary; R-20261230-3). Not built: rare events, judged by the time between them.

State 2026-12-30: 0.35.0 tells a pull that was cut short from deleted rows (`cut_short`, used by `diff`, `index runs`, `versions add` and the new `upsert --delete`; R-20261230-2). Not built: a warning in `late` when the last few periods all came in above what was expected.

State 2026-12-30: 0.34.0 adds `dw.py duck` (the read_csv call that a CSV file needs, proven row by row; R-20261230-1). The proof tests need the duckdb package, which CI installs; the script itself stays standard library only.

State 2026-12-29: 0.33.0 adds `dw.py versions` (a history from dated pulls, and events joined to the version of their day; R-20261229-1). Owed: keys as text in the older commands too.

State 2026-12-25: 0.32.0 adds `dw.py top` (how sure a place on a top list of estimates with a published error is; R-20261225-3). Not built: a mean that follows the size of the error, which helps lists of rare events only.

State 2026-12-23: 0.27.0 splits SKILL.md (45 KB) into a short guide and six reference pages, one section per command; `dw.py about NAME` prints a section, every option has a help text, and tests/test_skill_guide.py guards all of it. 197 unit tests pass on Python 3.11 and 3.14. Tagged only, no GitHub release (see below). Not run: the paid eval suite after the split, only one single run (T-20261223-1).

State 2026-12-22: 0.26.0 joins six pull requests (#51, #54 to #58): dw.py shift, spar and level, repeat --by, conformal --per-group/--date/--feedback, and a rule on interpolated rows. 188 unit tests pass. Tagged only: publishing a GitHub release also starts the PyPI workflow, which has failed on every release so far. Not built: a small-file warning in level (on pure noise with 40 to 100 rows it can advise a finer level than overall); eval cases for shift, spar and level.

State 2026-12-22: 0.25.0 adds dw.py late (how much of the newest periods is in while rows still arrive; also for dated pulls through an index file) and a section on late papers in references/bulk-snapshots.md. 152 unit tests pass. How it was measured: ai-docs/log/2026-12-22-200000-late-rows-replayed.md. Not built: a check for type 2 history tables and a join as of a date; a warning in `diff` when a pull was cut short (a missing tail reads like mass deletion); `upsert` that marks or removes rows gone from a full snapshot; a flag in `index runs` for a run with far fewer rows; an eval case for late.

State 2026-12-22: 0.22.0 adds dw.py find (rows by meaning), date warnings in profile, fixes to load for text fields and wrapped JSON, and references/bulk-snapshots.md. 127 unit tests pass (87 before). Not built: an eval case for find; reading Parquet (export JSON lines with DuckDB); finding rows that share no word with the query (a second pool by embeddings would need every row embedded first).

State 2026-12-12: 0.11.0 adds dw.py dedupe and normalize (Schildgen book round, branch books-schildgen); 61 unit tests pass. Not built: dedupe --agg col=mean and keep-by-max-of-column.

State 2026-12-11: branch learnings-two-machine-run adds six lessons to skills/datawright/LEARNINGS.md (L-003 to L-008), in a pull request, not merged. No change to SKILL.md or dw.py, no version change. 39 unit tests pass. Possible builds they point to, none started: `dw.py join --weight COL` (rows and summed measure behind each unmatched key, largest first; L-003), an as-of field in the snapshot helper already listed under Next (L-004), and a tagged-run compare on top of `diff` (L-005).

State 2026-12-05: branch books11 builds 0.8.0 (dw.py lift, drift, split; profile pile-up; SKILL.md Step 4/4b rules from Data Science for Business (Provost and Fawcett), Hands-On Machine Learning 3rd ed. (Geron), Interpretable AI (Thampi), Weapons of Math Destruction (O'Neil)). 39 unit tests pass (4 added for independent-review bugs: lift ties, label/score validation, drift unparsed share, one-class/no-shared-columns exits). Merged as PR #14 and released v0.8.0. Held-out fixture and measure script: technique-harvest/ai-docs/books/batch11-scratch (`python measure.py DW_PY`): 0.7.0 1/5, 0.8.0 5/5.

State 2026-12-04: v0.3.1 public at m4bwav/datawright (MIT, wiki incl. Upsert page). Installed locally from the `datawright` marketplace (m4bwav/datawright). dw.py diff + profile + upsert (sqlite, keyed, idempotent), 9 unit tests pass. Evals: 21/21 (T-20261204-4, 7 cases x 3 runs, headless `claude -p`, incl. upsert action-2). Versions confirmed on PyPI: DuckDB 2.0.1, polars 2.2.0, deltalake 1.7.0 (R-20261204-2).

## Eval harness
`python tests/evals_run.py [--only id,id] [--runs 3]` (fixtures in tests/fixtures): per case, a fresh dir with fixtures (old.csv/new.csv; assessor.csv for outcome-1), `claude -p PROMPT --output-format stream-json --verbose --allowedTools "Bash Read Write Skill Glob Grep"`, pass = Skill call naming datawright (or none for decoys) plus the case's evidence. Use the full claude.CMD path on Windows.

## Wiki
Two pages are written by a script: `python ai-docs/notes/2026-12-23-wiki-pages.py . <wiki folder>` runs every command of Worked-Examples and pastes its output, and builds Commands-by-Task from the tables of SKILL.md. Run it after a release and read the difference: the sentences beside the outputs name figures from them.

## Next
- Value/judge cases (holdout) once there are 3 outcome cases; baseline run without the skill.
- Possible: dated snapshot store helper (`dw.py snapshot`).
- Next refresh due 2027-01-03 (practice and testing tracks still thin).
