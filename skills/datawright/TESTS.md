# Tests: datawright

Test runs for [SKILL.md](SKILL.md). Cases live in `evals/evals.json`. A failure that taught something is a lesson in [LEARNINGS.md](LEARNINGS.md); a fix it caused is logged in [CHANGELOG.md](CHANGELOG.md) with `because: T-...`; research it triggered is in [RESEARCH.md](RESEARCH.md); counts and the failing list are in `evergreen.json` under `tests`. Rules: MAINTENANCE.md (testing section) and the plugin's `protocol/TESTING.md`.

A test passes on evidence (a tool call in the trace, a file, a marker, a log line), never on the transcript's claim that something was done.

Entry shape: `### T-YYYYMMDD-n · date · harness · env · passed/total`, then one line per failing case (`id · kind · class · what the evidence showed`), then `led to:` (L-, C-, R- ids or none). Newest first. Budget 150 lines; archive older runs to `TESTS-ARCHIVE.md`.

## Runs

### T-20261223-1 · 2026-12-23 · claude -p headless, one run, this branch · Windows 11 · 1/1
- Not a suite run: one new task with the skill named, on Haiku 4.5, to see whether the short guide leads to the command. A scored file of 1,200 invented customers, 2 dollars per mailing, 9 per sale, at most 300 mailings. It ran `profile`, `about lift`, then `lift --benefit 7,-2,0,0 --budget 300`, and gave the cut-off (0.399) and the profit (457 dollars) that the command prints.
- led to: C-20261223-1

### T-20261204-4 · 2026-12-04 · claude -p headless, plugin 0.3.1 installed · Windows 11 · 21/21
- 3 runs per case, 7 cases (new action-2: upsert new.csv into parcels.db keyed by id; all three ran `dw.py upsert ... --key id`, 40 rows, 40 distinct ids). Harness now takes `--runs N` and reports sqlite row counts.
- led to: C-20261204-5

### T-20261204-3 · 2026-12-04 · claude -p headless, plugin installed · Windows 11 · 6/6
- After C-20261204-4 (description tune). One run per case; decoys and trigger-1 rerun against the new description.
- led to: none

### T-20261204-2 · 2026-12-04 · claude -p headless, plugin installed · Windows 11 · 3/6
- trigger-2 · trigger · ran dw.py from the description without loading the skill (no Skill call in trace)
- action-1 · action · no Skill call; hand-wrote a csv diff in python instead of dw.py (diff.json written)
- outcome-1 · outcome · no Skill call; fit OLS to assessed values without saying they are estimates (first run's fixture lacked assessor data; rerun with assessor.csv failed the same way)
- led to: L-002, C-20261204-4

### T-20261204-1 · 2026-12-04 · not yet run · skill · 0/0
- Suite scaffolded; no run recorded. Write the cases in `evals/evals.json` (at least two trigger prompts, two decoys, one action case with evidence, one outcome case), run the baseline without the skill, then run with it (`evergreen-test`).
- led to: none
