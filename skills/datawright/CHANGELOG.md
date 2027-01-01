# Changelog: datawright

Every change to [SKILL.md](SKILL.md) and its companions, newest first, each with the reason. Reasons cite findings in [RESEARCH.md](RESEARCH.md) (`R-`), lessons in [LEARNINGS.md](LEARNINGS.md) (`L-`), and test runs in [TESTS.md](TESTS.md) (`T-`). State in `evergreen.json`. Protocol: MAINTENANCE.md.

Entry shape: `### C-YYYYMMDD-n · date · one-line summary`, then `because:` (IDs or "user request"), `files:` (file and section), and a sentence on what changed. Cite section headings, not line numbers.

<!-- harvestwright: ap-pandera https://github.com/unionai-oss/pandera tier - 2026-12-04 -->

### C-20270101-3 · 2027-01-01 · schema-diff says whom a change breaks (0.44.0)
because: R-20270101-3
files: scripts/dw.py (schema_diff, cmd_schema_diff), SKILL.md (the table for files), references/files.md (schema-diff), README.md, tests/test_dw.py
A loosened rule (a column that may now be empty, a new status, a key no longer unique) was `minor` with exit 0, and it is the change that breaks a program written for the old schema. Two lines now name the columns for each side, files that kept to OLD and programs written for OLD, and `--for files|readers|both` calls major what breaks that side. Without it labels and exit codes are as before. In `--json` each change has `breaks`. Limits written as text compare as numbers (`"9"` to `"10"` is tighter for a minimum), and a schema with the wrong kind of value, such as `allowed` without a list, ends with exit 2; it had been a traceback with exit 1, which reads as a major change.

### C-20270101-2 · 2027-01-01 · corr --to and --shape: curves that turn, and categories (0.43.0)
because: R-20270101-2
files: scripts/dw.py (shape, is_row_id, print_shape, cmd_corr), SKILL.md (the table for models), references/models.md (corr), README.md, tests/test_shape.py
`corr` read number columns only and saw straight or steadily rising pairs, so the month a death rate depends on and the category that sets a price did not show. `--to COL` ranks every column by what it says about one, `--shape` lists the pairs that `corr` misses. The plain command is unchanged.

### C-20270101-1 · 2027-01-01 · keys are text in every command (0.42.0)
because: R-20270101-1
files: scripts/dw.py (norm, norm_key, key_of, one_number, diff, same_result, tally_group, check, upsert, join_report, split, dedupe, series, range_check, level, compare, cmd_rules), references/snapshots.md (diff, join, upsert), references/models.md (Score a model), tests/test_keys.py
`diff` took two rows with the keys 0E1 and 0E2 for one and missed a change, `upsert` refused them as duplicates and `join` counted too many rows. Keys are now compared as text, with 101.0 as 101. Files whose keys lost a zero in front no longer match in silence: `diff` and `join` name the keys that are the same number in another spelling (`one_number` in the JSON). `same` and `tally` only keep codes such as 3E1 apart from 30; `split` leaves every key on the side it had. `upsert` refuses 007 beside 7 when the table holds the key as a number, where the second would overwrite the first. One sentence on fits to group averages.

### C-20261231-4 · 2026-12-31 · rules: which rows contradict themselves, and rules between columns in check (0.41.0)
because: R-20261231-4
files: scripts/dw.py (row_rule, run_rules, find_rules, cmd_rules, check, schema_diff), SKILL.md (Look at a file), references/files.md (check, rules), README.md, tests/test_rules.py
`check` and `profile` looked at each column alone and passed a row with no orders but revenue. `check` now reads rules such as `end >= start` or `total = price * qty within 0.01` from a list `rows` in the schema, `schema-diff` compares them, and `rules` finds them: it names the rows that break what nearly all others keep, without being told what to look for. Whole numbers are compared exactly, long ids too.

### C-20261231-3 · 2026-12-31 · tally: the same sums on both sides of a step (0.40.0)
because: R-20261231-3
files: scripts/dw.py (tally_group, tally_side, tally, cmd_tally), SKILL.md (Compare, join and store pulls), references/snapshots.md (tally, The same thing from several sources), references/files.md (fd), references/models.md (drift), README.md, tests/test_tally.py
A table built from another one was never held against it: `diff`, `same` and `join` need rows with a shared key. `tally` adds up both files by group, says which groups differ and by how much, and does the same for two pulls, where `diff` counts changed rows and does not say that they all lie in April. Three sentences besides: ids of two sources that collide, history tables are checked by `versions check` (files.md still said they were not), and what `drift` misses when a column changes its meaning. The check before the merge ran 4,000 random files against exact fractions and mended four things: a cent was lost in sums over ten million, a total that ends in zeros passed for a rounded one, a summary with the column names of its source had every row count named, and with `--by shop,day` the note on the newest month stood at the wrong groups.

### C-20261231-2 · 2026-12-31 · long ids and ids with an underscore are no longer taken for one another (0.39.0)
because: R-20261231-2
files: scripts/dw.py (num, norm), tests/test_same.py
Every command that compares by key or value read numbers through a float. Ids over 16 digits that differ in the last places became one key, and so did `10_1` and `101`: `diff` kept one row of them (with a warning on duplicate keys) and could miss a change, `upsert` refused the file. Digits are now compared as they stand, and an underscore makes a text.

### C-20261231-1 · 2026-12-31 · same: a rewritten query must give the old rows (0.39.0)
because: R-20261231-1
files: scripts/dw.py (one_spelling, same_result, cmd_same), SKILL.md (Step 2; Compare, join and store pulls; description), references/snapshots.md (same), references/files.md (Before you give a file away), README.md, tests/test_same.py
Nothing said to hold a query made faster, or moved to another tool, against the one it replaces. `same` compares two results row by row and says where they part; the page lists which slip leaves which trace. Added in the check: columns that the first JSON row lacks are compared too (they were left out without a word, and the answer was "same"), small values that pass only beside a huge one are named, and `inf`/`Infinity`, `T` or a blank before an hour with a zone, and the order of keys in a nested value no longer raise an alarm. In the description the prompt about location in residuals made room for "is my faster query still right"; `hedonic` still does that job. New too: a hash does not hide a phone number.

### C-20261230-5 · 2026-12-30 · upsert and versions add count the values that a blank replaces (0.38.0)
because: R-20261230-5
files: scripts/dw.py (is_empty, count_in, by_column, upsert, cmd_upsert, versions_add, cmd_versions), references/snapshots.md (upsert, versions), README.md, tests/test_dw.py, tests/test_versions.py
A change file that leaves a field empty erased the stored value, and `upsert` reported only `updated 2`. It writes the same as before, but names the columns and how many values went; `--keep-filled` leaves them in the table. `versions add` had the same gap for columns outside `--track`, which are overwritten in every version. New in the JSON: `blanked`, `kept`, `null_words`; in `versions add` `blanked` and `blanked_everywhere`.

### C-20261230-4 · 2026-12-30 · totals: rows that hold the sum of other rows (0.37.0)
because: R-20261230-4
files: scripts/dw.py (NO_AMOUNT, written_in, table_key, total_rows, without_totals, cmd_totals, cmd_profile), SKILL.md (Look at a file), references/files.md (totals), README.md, tests/test_totals.py
Nothing here noticed that a table carries its own totals, so a SUM or a group-by counted them again. `totals` finds them by adding up and says how many times too high a sum is; `profile` warns of them in one line.

### C-20261230-3 · 2026-12-30 · usual: is the newest number out of the ordinary (0.36.0)
because: R-20261230-3
files: scripts/dw.py (step_of, guesses, usual, cmd_usual), SKILL.md (Dates, waiting times, risk and estimates), references/time-and-risk.md (usual), README.md, tests/test_usual.py
`shift` needs a known date and rows of events; nothing here answered "is this month high". `usual` holds the miss of a simple forecast against its own earlier misses, for one series or for many with the number expected by chance.

### C-20261230-2 · 2026-12-30 · A pull that was cut short is told from deleted rows; upsert --delete (0.35.0)
because: R-20261230-2
files: scripts/dw.py (cut_short, cut_line, _order, _missing_end, _missing_block, diff, upsert, versions_add, index_runs), SKILL.md (Compare, join and store pulls), references/snapshots.md (cut-short, upsert, versions, index), README.md, tests/test_cut_short.py, tests/test_versions.py
`diff` reported a missing tail as dropped rows, `index runs` said nothing about a short run, `upsert` could not remove rows, and `versions add` refused only what lacked over 20% of the keys. All four use one rule now, which looks at where the missing rows sit. `versions add` therefore refuses some pulls that it took before: a missing end of 5 rows or more. `--max-drop 1` takes them as before. `index runs --json` has a new field `short`. The check found that `--delete` took every row of a table with a key of numbers, made by other code, for gone; the keys are compared in the types of the table now.

### C-20261230-1 · 2026-12-30 · duck: the read_csv call that loses nothing (0.34.0)
because: R-20261230-1
files: scripts/dw.py (csv_layout, csv_rows, duck_options, duck_try, duck, cmd_duck), SKILL.md (Look at a file, Light tools first), references/files.md (duck), references/snapshots.md, README.md, tests/test_duck.py, the tests workflow (installs duckdb)
The skill sent CSV files to DuckDB with a bare `read_csv_auto`. On 530 public files that call was refused 62 times and gave other rows, columns or dates 14 times without an error. `duck` works out the options from the whole file and proves the call against Python's csv module. The check on 55 new files found columns of Yes and No that became true and false (5 files): `duck` names them now, and shows the line it skips above a table.

### C-20261229-1 · 2026-12-29 · versions: which value held on a date, from dated pulls (0.33.0)
because: R-20261229-1
files: scripts/dw.py (versions_add, versions_check, versions_at, versions_join, norm_key, cmd_versions), SKILL.md (Compare, join and store pulls), references/snapshots.md (versions, join), README.md, tests/test_versions.py
`upsert` overwrites and `index` stores whole runs; neither could say which version of a row an event belongs to. `versions` keeps one row per key and period and joins each event to the version of its day. Its keys are text: 007 is not 7, and 1E5 is not 100000. The notes of `join` say why two tables of events are summed before they are joined.
Found by the check on country codes (16 pulls, 56 to 59 columns) before the release: a column called `rowid` closed the wrong rows, `--out` could replace the history it read, an empty `--key` ended in a traceback, and dates such as 03/04/2026 were read month first without a word.

### C-20261226-1 · 2026-12-26 · The margin of a share: divide the count's margin by the base
because: measured on the Census Bureau's variance replicate tables, 9,583 tracts of Georgia and Texas, 2020-2024
files: references/models.md (top)
The handbook's subtraction can leave nearly no margin in a small area, and `top` would then call its place certain.

### C-20261225-4 · 2026-12-25 · top says how sure a place on a top list is when the values carry a published error (0.32.0)
because: R-20261225-3
files: scripts/dw.py (top_chance, cmd_top, _beside, cmd_order), SKILL.md (Fit and judge a model), references/models.md (top), README.md, tests/test_dw.py
`order` needs past rows whose real value is known; survey and rate estimates have none, but they carry a margin of error. `top` turns it into each row's chance to be among the real top N, says how many of the list belong there, and warns where the highest values carry the largest errors. The files of `top` and `order` keep a `rank` column of the input as `rank_in`; `order` used to write over it.

### C-20261225-3 · 2026-12-25 · notes: a pretrained table model, trends and trees, a yardstick for hedonic coefficients (0.31.0)
because: R-20261225-2; Boucher, https://zenodo.org/records/23933423
files: references/paper-notes.md (Round 7), references/models.md (Before fitting), references/prices.md (hedonic)
TabICLv2 with plain coordinates missed by less than boosted trees in eight places of eight; taking the price trend out first helped both. Moran eigenvectors did not beat `--area`.

### C-20261225-2 · 2026-12-25 · order says which rows of a ranked list are really ahead (0.31.0)
because: R-20261225-1
files: scripts/dw.py (order), SKILL.md (Fit and judge a model), references/models.md (order), README.md, tests/test_dw.py
A list sorted by a prediction looks more certain than it is. `order` learns from pairs of calibration rows how large a lead has to be, gives each row the ranks it could have, and exits 1 when nothing is settled.

### C-20261225-1 · 2026-12-25 · conformal --near: ranges from the neighbours' errors; a warning for one price on many rows (0.31.0)
because: R-20261225-1
files: scripts/dw.py (conformal, near_errors, one_deal), references/models.md (conformal), tests/test_dw.py
Moves each prediction by the median error of its nearest calibration rows and sizes the range by how much they disagree. Every `conformal` run now names a value that ten or more calibration rows share and that is missed by five times the usual miss. Without `--near` the numbers stay as they were.

### C-20261223-16 · 2026-12-23 · peers names a source whose numbers are in another unit (0.30.0)
because: R-20261223-12
files: scripts/dw.py (peers), SKILL.md (Compare, join and store pulls), references/snapshots.md (peers), RESEARCH.md, README.md, tests/test_peers.py
One source that writes cents or a price per thousand spoils every "cheapest" list, and `profile`, `groups` and `fd` did not point to it. `peers` takes each source's middle ratio to the others over all groups they share and names those 5 times or more off. In a public price index it named the one shop whose prices stood ten times too high. On models.dev, with one of 240 providers at a time multiplied by ten, it named 225. It needs an honest majority and says so where none decides; it does not find a single wrong row. Seen in the price index by synvia-corp, https://github.com/synvia-corp/Awesome-AI-Video-Models.

### C-20261223-15 · 2026-12-23 · `find` tells C# from C++ (0.29.0)
because: sqlite's word index drops the sign, so C# and C++ both became "c" and gave the same list, topped by plain C. github.com/sickn33/agentic-awesome-skills had lost the same names in its own search. On its 3,913 skill descriptions each query now returns the 9 rows that name it and no other; before, 24 for either
files: scripts/dw.py (`sign_words`, `find_index`, `word_rank`), tests/test_text.py
C#, F# and C++ are words of their own in the index and in the query, also in C++17. An index kept with `--db` is rebuilt once.

### C-20261223-13 · 2026-12-23 · ratio: a range is missed only when its whole interval is outside (0.29.0)
because: R-20261223-10
files: scripts/dw.py (cod_ci, t_crit, median_ci, redraw_errors, ratio_study, ratio_verdict, cmd_ratio), references/prices.md (ratio), RESEARCH.md, tests/test_dw.py
The median, COD, PRB and PRD of a sample were judged on the bare number, so small groups failed by luck: on samples from Philadelphia tracts 17.9% of the ranges a tract keeps were called missed, now 1.3%. The price: 41.3% of the clearly missed ranges are not proven at 10 to 200 sales, 18.1% before. A number outside its range whose interval still reaches it, or that has too few sales for an interval at `--conf`, prints as `?` (JSON: `unsettled`) and no longer gives exit 1; neither does a group under 20 sales by itself. Groups with 0 or 1 usable sales are counted apart, and a file with no group of 2 gives exit 2 instead of 1. The COD interval is Bonett and Seier's as printed in the IAAO standard of 2026 (Appendix D.6), after Davis and Gold 2010, https://doi.org/10.63642/1357-1419.1115. The PRB and PRD intervals take their error from 100 redraws of the sales; the standard's plain PRB interval held only 75 to 79% and is kept as `prb_ci_plain` in the JSON. The median interval now takes the standard's ranks (D.2, D.4); it sat one rank off at one end.

### C-20261223-3 · 2026-12-23 · near lists spellings that may name one thing, and normalize applies the ones you confirm (0.28.0)
because: R-20261223-9
files: scripts/dw.py (near, confirmed, normalize), SKILL.md (Look at a file), references/files.md (near), RESEARCH.md, README.md, tests/test_near.py
`normalize` folded only case and spaces, so `Meridian Holdings Ltd` and `MERIDIAN HOLDINGS, Limited` stayed two names. `near` lists such pairs, closest first, and changes nothing; write `yes` under `ok` in its file and pass that file to `normalize --map`. On two public files looked at only after every setting was fixed it found 82 of the 87 and 23 of the 34 joins that `normalize` leaves open. Lists under about 30 names need `--min 0.3`. Many listed pairs are wrong (86% for film and person names), so read each one. A new casing of a spelling that a saved map already moves now follows the map. Idea from Ishan Dutta's Vishnu, https://github.com/ishandutta2007/Vishnu.

### C-20261223-2 · 2026-12-23 · 0.27.0: every option has a help text, and values may start with a minus
because: 150 options of 35 commands printed no text in `--help`, so an agent had to read the source or guess; `lift --benefit -1,10,0,0` stopped with "expected one argument" on Python 3.10 to 3.13, which the README promises
files: scripts/dw.py (main, _Parser), tests/test_skill_guide.py
No command or default changed.

### C-20261223-1 · 2026-12-23 · 0.27.0: SKILL.md is a short guide, the notes of each command sit in reference pages
because: the file had grown to 45,413 bytes, two thirds of it one step with some forty bullets, and is loaded whole at every use; an agent that cuts a loaded skill at 24,000 bytes (R-20261223-1) lost half the commands
files: SKILL.md, references/files.md, snapshots.md, models.md, prices.md, time-and-risk.md, paper-notes.md (new), scripts/dw.py (about), tests/test_skill_guide.py (new)
SKILL.md is 9,269 bytes: the rules for every task and a table from task to command. The notes moved unchanged, each paragraph checked to be in exactly one page. `dw.py about NAME` prints one section, `dw.py about` lists them. A test keeps the guide under 12,000 bytes and wants a help text, a row and a section for every command.

### C-20261222-12 · 2026-12-22 · 0.26.0: shift says whether a count changed at a date
because: R-20261222-4
files: scripts/dw.py (shift), SKILL.md (Step 4b), RESEARCH.md, README.md, tests/test_dw.py (ShiftTests)
Counts after an event against the same season a year before, judged by the same ratio at every earlier date in the file. `compare` on monthly counts called 26 to 55% of ordinary months a change in three public series; `shift` 0 to 25%. It stops when a month to compare has no row, an unreadable total or the same row twice (`--as-is` gets past), and names months, compared or earlier, whose rows look unusual.

### C-20261222-11 · 2026-12-22 · 0.26.0: interpolated rows leak the next real value
because: R-20261222-8
files: SKILL.md (Step 4b), RESEARCH.md
One bullet: train and score only on observed rows, or carry the last known value forward.

### C-20261222-10 · 2026-12-22 · 0.26.0: level says which level of nested groups to take a median at
because: R-20261222-7
files: scripts/dw.py (level), SKILL.md, RESEARCH.md, README.md, tests/test_dw.py
Compares group medians at each level on held-out rows, with the 30-row rule and a blend beside them. The 30-row rule was the only guidance, and on held-out sales it missed by 40.7% where the neighborhood median missed by 36.5%. Known limit: in small files of pure noise it can still advise a finer level than `overall` (of 200 runs each: 48 at 40 rows, 26 at 60, 10 at 100, 9 at 300, 1 at 1,000), and about half of the 40- and 60-row cases print no warning.

### C-20261222-9 · 2026-12-22 · 0.26.0: conformal --per-group, --date and --feedback, a width per group, recalibrated monthly
because: R-20261222-3
files: scripts/dw.py (rolling_q, cmd_conformal), SKILL.md (Step 4b), RESEARCH.md, tests/test_dw.py
One fixed width missed whole segments and every price move. On held-out Cook County sales the cheapest fifth was covered 63.7% of the time at a 90% target; now the worst fifth is covered 88.6%.

### C-20261222-8 · 2026-12-22 · 0.26.0: spar, a price index from sales and one assessment roll
because: R-20261222-6
files: scripts/dw.py (spar_index, cmd_spar), SKILL.md (Step 4b), RESEARCH.md, tests/test_dw.py
`repeat` throws away every home that sold once and cannot run on a parcel layer with only the last sale. On held-out Philadelphia deeds the median error on homes left out fell from 0.193 to 0.152 in logs.

### C-20261222-7 · 2026-12-22 · 0.26.0: repeat --by, a price index per area and a total weighted by size
because: R-20261222-5
files: scripts/dw.py (repeat), SKILL.md, RESEARCH.md, tests/test_dw.py
A pooled index follows the areas that trade most. `--by AREA [--lat --lon] [--weights FILE]` gives each area its own index, joins thin areas to the nearest, and adds a total weighted by size instead of by sales. `repeat` also reads compact dates, names an unreadable one and skips infinite prices.

### C-20261222-6 · 2026-12-22 · 0.25.0: late says how much of the newest periods is in
because: R-20261222-9, L-021
files: scripts/dw.py (late, arrivals, first_runs, to_day, day_warnings), SKILL.md (Step 1, one more trigger in the description), references/bulk-snapshots.md (The newest months are not all in), README.md, LEARNINGS.md, tests/test_dw.py (LateTests)
Nothing here could see that the newest month was low only because its rows were still on their way. `dw.py late` says how much of each recent day, week, month, quarter or year is in, and how many rows to expect, with a range. It shows what every period held at the age the newest one has now, and how long to wait until a period is 95% in. It needs the day a row happened and the day it came in; for dated pulls the file of `index build` will do. One big load, a last day cut short, dates still to come and arrivals dated 1900-01-01 ("not recorded") are left out and named. Exit 1 while a finished period is not in yet.
Measured with replays that see only what had come in by that day. Held out, 628,395 New York City deeds, signed against recorded, 95 months:

| Days after the month ended | Bare count short by | Expected count off by | Range held | Change from the month before in the wrong direction: bare, same age |
|---|---|---|---|---|
| 0 | 54.5% | 9.5% | 82% | 51 and 20 of 95 |
| 10 | 30.6% | 6.5% | 92% | 50 and 18 |
| 30 | 12.2% | 1.7% | 88% | 27 and 3 |
| 60 | 5.8% | 0.7% | 91% | 8 and 2 |

The misses are medians. By hand one divides by the share of rows that old among all rows so far. That comes close at the median (10.9, 6.7, 2.2 and 0.8%) and is worse in the bad months. One month in ten missed by 35.8, 20.6, 6.0 and 3.7% or more, against 27.7, 14.3, 4.2 and 2.4% here. The range missed 20 times at 30 and 60 days; 18 of those were months of 2020, when recording slowed down.

Then two more sets nobody had looked at, each scored with a second program that cuts the file off at that day: Austin crime reports (1,038,147 rows, 95 months) and New York City crime complaints (5,460,040 rows, 96 months). The expected count was nearer than the bare count in all 764 tries.

| Days after the month ended | Austin: bare short by, expected off by, range held | New York: the same |
|---|---|---|
| 0 | 8.8%, 1.0%, 79% | 8.0%, 0.6%, 92% |
| 10 | 4.3%, 0.4%, 80% | 4.6%, 0.4%, 97% |
| 30 | 2.4%, 0.2%, 87% | 2.9%, 0.2%, 97% |
| 60 | 1.5%, 0.1%, 88% | 1.8%, 0.2%, 98% |

Austin by week, every fourth week: nearer in 414 of 416 tries, range held 90 to 92%. By quarter the range held only 60 to 87% of 30, since there are few quarters to learn from. So read the range as four in five by week or month, not as nine in ten, and less by quarter.

### C-20261222-5 · 2026-12-22 · 0.24.2: the description fits every agent
because: Copilot CLI drops a skill whose description is over 1,024 characters (the limit of the Agent Skills format) and Codex cuts it there, so the skill was missing in one agent and lost its last triggers in the other (https://docs.nvidia.com/skills/skillevaluator/harness-check)
files: SKILL.md (description), tests/test_skill_header.py
The description went from 1383 to 998 characters. It names the kinds of job instead of every dw.py command, and the body still lists them all.

### C-20261222-4 · 2026-12-22 · 0.24.1: bulk-snapshots reference, five more lessons from a pass over OpenAlex
because: L-018
files: references/bulk-snapshots.md (Out of memory, Know what you are counting, One bad row aborts a whole COPY, Papers newer than the dump, Find rows by meaning), SKILL.md (one pointer line), LEARNINGS.md
What DuckDB's two out-of-memory messages mean and what to do about each. A list of names goes in as one parameter, never as pasted text. One OpenAlex record costs nothing and lists every copy. Zenodo has one number for a deposit and one for each version. When two papers with one first-author name are by one person, and how to look up what else the authors of your finds wrote.
Checked by a second session with its own scripts: both messages came back under a 300 MB limit and a 1.2 GB cap, and the limit turned out to have a second wording. Two more months of same-name pairs: one person in 23 of 24 with a shared institution and 23 of 24 where neither names one, 7 of 24 where only one does, 1 of 24 with different ones. DataCite calls OpenAlex's number for a Zenodo deposit the one for all versions, and the number in the file link one version of it, in nine of nine. The author lookup had to be rewritten: joining names across a month took 17 seconds, because one name stood on 6,198 papers; starting from the names of the finds takes 0.1.

### C-20261222-3 · 2026-12-22 · 0.24.0: hedonic --area takes the area out of the pricing errors, and says what location does to the standard errors
because: R-20261222-2, L-017
files: scripts/dw.py (knn, _area_fit, _unseen, hedonic, _ols), SKILL.md (the hedonic line), tests/test_dw.py (seven tests)
`hedonic` could say that location was still in its errors, but not what to do about it beyond adding columns the user may not have. `--area [K]` now takes the area out: the fit also sees the average attributes of the 16 nearest homes, and each error is taken against the median error of those homes. A home's other sales are never its neighbours (`--key`). Five folds of homes the model has not seen are priced with and without the step, and it says so when the step does not help. New JSON fields: `area`, `moran.I_ranks`, `moran.p_ranks`; new `--out` column: `area_error`.
Measured on Cook County IL sales, three townships, 2013 to 2024, one of them held out: the typical miss on unseen homes fell from 26.1% to 20.4%. It fell in all 36 township-years. The assessor's own neighbourhood codes reach 20.2%. On top of those codes the step helped in 21 of 24 years in two townships but in 3 of 12 in the held-out one, so go by the printed line. Homes the model called cheap gained more at their next sale: rank correlation 0.49, 0.48 and 0.45 in three periods of the held-out township, against 0.44, 0.40 and 0.33 before.
While location is in the errors, the printed standard errors are too small. Resampling whole neighbourhoods gave 1.5 to 2.7 times as much spread at the median of seven columns, and up to 6 times for age. With `--area` it was 1.05 to 1.18. The warning now says so.
The location test also runs on the ranks of the errors, and the exit code follows the ranks: a few wild prices drown the plain index. With the codes in the model it flagged 17 of 24 years against 10; on shuffled errors both flagged 1 of 60.
Neighbours are now searched in a grid: 5,000 homes in 0.4 seconds instead of 10, the same neighbours. A model with latitude and longitude as columns no longer overflows.
Checked by a second session with its own least squares and folds. Two more townships (17 and 39): 21.5% to 18.9% and 17.5% to 16.4%, better in all 24 years; on top of the codes a draw, 11 of 24. California block groups of the 1990 census, 19,448 rows: 24.4% to 10.8%, its own figure 24.4% to 10.7%.
Input checks from that session: a mistyped column is named instead of ending in "0 rows", `--k` below 1 and `--perms` below 20 are refused (with fewer than 20 the test can never fail), and a row with an impossible coordinate is skipped and counted.

### C-20261222-2 · 2026-12-22 · 0.23.0: repeat prints the error of every change, its weights get a floor, unsmooth tells noise from smoothing
because: R-20261222-1, L-016
files: scripts/dw.py (repeat_index, repeat, lag1, unsmooth, help texts of sim and calibrate), SKILL.md (repeat and unsmooth lines), tests/test_dw.py (five tests)
`repeat` gave index values with no error, so a quarter's jump could not be told from chance. Each change now has its standard error from the regression, and a closing line says what share of the swing between periods is that error. New JSON fields: `change`, `change_se`, `noise_share`. Exit codes are unchanged.
Fixed: `repeat --weighted` could hand nearly all weight to a few pairs. It expects long gaps to be the noisy ones; where quick resales are noisier, the fitted variance falls below zero at long gaps. In a sample of 1,500 real homes, 3 of 2,295 pairs held all of it. No pair can now weigh more than ten times the average. Indexes built with `--weighted` can change; rebuild any you kept.
`unsmooth` stopped with a bare error when returns undo each other. It now says that this is random error, gives its size, and still exits 2.
`dw.py --help` printed a Python dictionary for `sim` and `calibrate` (a bare percent sign).
Measured on Cook County IL sales, four townships, two random halves of the homes against each other: the true gap was within two printed errors 89 to 96% of the time. With the floor, the halves of a held-out township disagreed by 12.0% on a quarter's change, against 13.7% before and 12.2% with no weights.
Checked again by a second session on two other townships: 88 to 94% within two errors, and the halves agree as well with the weights as without (5.1% and 5.2% on a year's change, 30 draws). The errors match a separate least-squares fit. Of 408 US metros in the FHFA index, 54 are called noise; the level error is 0.94 times the published one at the median, 0.6 to 1.8 for most.
Fixed: `unsmooth` divided by zero on returns that never change; it now says so and exits 2.

### C-20261222-1 · 2026-12-22 · 0.22.0: dw.py find, default-date warning, text fields load intact, bulk-snapshot reference
because: L-014, L-015; lessons from mining an OpenAlex mirror
files: scripts/dw.py (find, date_warnings, load, iter_rows, main), references/bulk-snapshots.md (new), SKILL.md (description, Step 1, Step 5), LEARNINGS.md, README.md, tests/test_text.py (new), tests/test_dw.py (IndexTests)
`dw.py find` ranks the rows of a CSV or JSON file by meaning: words first (BM25 in sqlite's full-text search), then a local embedding model if asked. Held-out nDCG@10 (BEIR, settings chosen on SciFact): NFCorpus 0.211 when every word must match, 0.330 words, 0.372 with `embeddinggemma`; FiQA (100 questions) 0.056, 0.255, 0.396; TREC-COVID (50 needs, 171,332 abstracts, run by the independent check) 0.278, 0.639, 0.828. Before: a hand-written regex. Several searches may share one `--db`; one whose index is rebuilt meanwhile stops with exit 2.
`profile` warns when the 1st of a month or 1 January holds three times its share of the dates, and on stand-ins such as 1900-01-01. It fires on October 2026 papers (45,761 of 282,491), Cook County sales 2018-20 (5,632 of 40,000; the county's own flag marks where a more precise date replaced the first one, and 91% of the unmarked dates are firsts against 3% of the marked) and, held out, Wikidata birth dates (7,451 of 29,305 on 1 January). It stays quiet on ten precisely dated columns from Cook County, Austin, San Francisco and Wikidata. The independent check found it firing on 2 of 12 other day-exact columns, both with dates in clumps, so the first must now also hold 1.5 times what the second busiest other day holds. On a third set, fetched after that change, it fired on Crossref publication dates (half known only to the month or year) and on none of 13 day-exact columns; before the change it fired on one.
Fixed in `load`, so in every command: a line break inside a quoted CSV field was dropped and glued two words together; U+2028, U+0085 and form feed cut a CSV row in two, and the first two broke JSON lines; a `.json` API answer (`{"results": [...]}`) read as one row or was refused; a field over 131,072 characters was refused. sqlite and csv errors now exit 2 instead of a traceback. `index` keys, like `find` queries, may follow an option on every supported Python; 3.10 refused them.
The mirroring paragraph of Step 5 moved to the new reference, which adds cutting, counting, the `TRY()` form for abstracts and the list API.

### C-20261220-2 · 2026-12-20 · 0.21.0: dw.py bins, split-by-unit and forecasting baselines
because: harvest of the AI x real estate x Atlanta OpenAlex subset (technique-harvest log 2026-12-20-atl-papers-mined)
files: scripts/dw.py (bins), SKILL.md (Step 4b), tests/test_dw.py (test_bins_flags_rise_then_fall_a_slope_hides), README.md
`dw.py bins` shows the mean or rate of Y per quantile bin of X with intervals and flags bins that run against the straight-line slope (the FHA lending reversal). Step 4b gains: split listings by unit not post id, location-only and text ablation baselines, and time-ordered persistence baselines for change forecasts.

### C-20261220-1 · 2026-12-20 · L-010: scope keyword counts to content fields
because: L-010
files: LEARNINGS.md (L-010)
Records the false-positive trap from counting papers by keyword over full metadata rows.

### C-20261219-1 · 2026-12-19 · 0.20.1: mirroring bulk public Parquet snapshots
because: user request, L-009
files: SKILL.md (Step 5), LEARNINGS.md (L-009)
Step 5 now says how to mirror a dump of hundreds of GB (manifest first, parallel whole-file downloads, capped DuckDB conversion, column drops, resumable writes) and to check the partition key before planning a date slice.

### C-20261218-1 · 2026-12-18 · 0.20.0: dw.py hazard (credit-spread implied hazard)
because: harvest item spread-hazard (technique-harvest papers-ai-real-estate-2026-12)
files: scripts/dw.py (hazard), SKILL.md (survival section, description), tests/test_dw.py (HazardTests)
A spread s with recovery R implies a constant hazard lambda = s/(1-R) and P(event by T) = 1-exp(-lambda T); the output warns that this is risk-neutral and overstates real-world rates. Held-out: 200 bp, R 0.40, 5 y gives lambda 0.0333 and P 0.1535.

### C-20261213-2 · 2026-12-13 · 0.19.0: dw.py index (build, runs, new --since, history, seen)
because: user request, L-020
files: scripts/dw.py (index), SKILL.md (Step 5, description), tests/test_dw.py (IndexTests)
The index advice of 0.18.2 now has a command: each subfolder of a runs folder is a run, one row per key per run in a stdlib sqlite file rebuilt whole into a temp file and swapped in (WAL, key index); `new --since RUN` lists keys never seen up to that run, `history KEY` marks present, absent and changed columns run by run, `seen KEY` exits 1 for keys never seen.

### C-20261213-1 · 2026-12-13 · 0.18.2: when to add a rebuildable sqlite index over many runs
because: user request, L-020
files: SKILL.md (Step 5), LEARNINGS.md
Signs, shape and limits of a drop-and-rebuild sqlite index as a cache over dated JSON runs.

### C-20261212-11 · 2026-12-12 · 0.18.1: round 5 paper notes (area and time hold-outs, naive baselines, LLM audits)
because: user request (papers round 5 leftovers)
files: SKILL.md (round 5 notes)
Random CV hides spatial and boom-time extrapolation failure; score naive baselines; control listing language.

### C-20261212-10 · 2026-12-12 · 0.18.0: dw.py debias-weights, clustered/LLM conformal rules, round 4 paper notes
because: user request (papers round 4 leftovers; arXiv:2611.27009, 2612.12519, Zenodo 23933434)
files: scripts/dw.py (debias-weights), SKILL.md (Step 4b ratio and conformal, round 4 notes), tests/test_dw.py
Fair Property Tax surrogate weights to cut AVM regressivity (held-out PRB -0.164 to -0.067 at rho 1); split conformal calibration by whole cluster; LLM values need a conformal band.

### C-20261212-9 · 2026-12-12 · 0.17.0: dw.py survival (Kaplan-Meier, log-rank), profile wide-table warning (paper leftovers round 3)
- because: harvestwright km-survival (Kaplan and Meier 1958), wickham-tidy (Wickham 2014); notes: mayer-swiss, pollestad-avm-uq, lorenz-ale, montero-spatial, gw-forest, nowak-text
- files: scripts/dw.py (kaplan_meier, logrank, cmd_survival, wide_columns, profile, cmd_profile), SKILL.md (description, Step 4b), .claude-plugin/plugin.json, tests/test_dw.py

Held-out synthetic seed 20261213 (600 rows, 30% censored, true median 27.7): KM median 23.8 (95% CI 20.3 to 27.3), events-only median 16.6. CI coverage over 300 seeds 94.7%, mean bias -0.05. Before: no censored time-to-event tool; the events-only median was the only route.

### C-20261212-8 · 2026-12-12 · 0.16.0: dw.py hedonic and unsmooth, conformal --lat/--lon, ratio --quantile (paper leftovers round 2)
- because: harvestwright rosen-hedonic (Rosen 1974), anselin-bera-moran (Anselin and Bera 1998), geltner-unsmooth (Geltner 1993), 2312.06531 (spatially weighted conformal), quintos-quantile (Quintos, quantile regression equity); notes: el-maalouf-two-stage, fahrlander-gam, plos-avm-shap, antipov-cart, 2312.05996, 2511.12625
- files: scripts/dw.py (_ols, knn, morans_i, hedonic, cmd_hedonic, unsmooth, cmd_unsmooth, qreg_line, cmd_ratio, cmd_conformal), SKILL.md (description, Step 4b), .claude-plugin/plugin.json, tests/test_dw.py

Held-out synthetic seed 20261213: `hedonic` recovered all five coefficients and Moran's I 0.68 (p 0.002) with a hidden location premium, -0.02 (p 0.79) without; `unsmooth` raw SD 0.038, unsmoothed 0.069, true 0.079; `conformal --lat/--lon` area coverage 75.6/97.0/100% -> 88.9/90.4/91.5%; `ratio --quantile` q10 +0.073, q90 -0.112 per doubling on a roll that passes PRB and VEI. Before: none of these existed.

### C-20261212-7 · 2026-12-12 · 0.15.0: `ratio` median 95% CI and `--tiers` same-price comparison per group
because: user request (follow up parcelwright's Davidson ratio leads)
files: scripts/dw.py (median_ci, price_tiers, tier_relative, cmd_ratio, ratio parser), SKILL.md (ratio bullet), tests/test_dw.py
Groups compared with the overall median ratio inherit the roll's regressivity: Davidson's five "under-appraised" tracts were dear-home tracts on the county's own price curve (top decile median 0.879). `--tiers N` divides each sale's ratio by the median ratio of its sale-price quantile and reports the group's median and CI of that; the median CI follows IAAO's order-statistic rule.

### C-20261212-6 · 2026-12-12 · 0.14.0: VEI confidence interval, conformalized quantile regression, dw.py repeat (paper leftovers)
- because: harvestwright lo-vei-ci (IAAO Standard on Ratio Studies 2026, Appendix E step 6), 1905.03222 (Romano, Patterson, Candes), lo-repeat-sales (Bailey, Muth, Nourse; Case and Shiller), 2611.31619 (leaderboard resolution; note only)
- files: scripts/dw.py (ratio_study, ratio_flags, cmd_conformal, repeat_index, cmd_repeat), SKILL.md (description, Step 4b), .claude-plugin/plugin.json, tests/test_dw.py

`ratio` gives the VEI 90% interval and fails VEI only when the whole interval clears +-10%; it reproduces Table 10.2's (29.52%, 67.54%) exactly (sample SD of end-group log ratios times sqrt(pi/2) over sqrt(n), times the group median, combined in quadrature). `conformal --lo/--hi` conformalizes a quantile model's band. `repeat` builds a repeat-sales index; on a held-out synthetic market with mix shift its worst error was 2.0 index points against 13.5 for a median-price index. Before: none of the three existed (ratio printed a VEI point estimate only).

### C-20261212-5 · 2026-12-12 · 0.13.0: dw.py ratio (IAAO ratio study) and conformal (prediction intervals) (paper round)
- because: harvestwright papers iaao-ratio-2013 (IAAO Standard on Ratio Studies, 2026 edition) and 2107.07511 (Angelopoulos and Bates)
- files: scripts/dw.py (ratio_study, ratio_flags, conformal_q, cmd_ratio, cmd_conformal), SKILL.md (description, Step 4b), .claude-plugin/plugin.json, tests/test_dw.py, tests/fixtures/iaao-2026-table-10-1.csv

Also SKILL.md Step 4b: trees first for medium tabular data (arXiv:2207.08815) and point-in-time rules (arXiv:2612.13003). An independent rerun (seed 4242) found ratio silent on an empty file; it now exits 2, and dropped rows are counted. Before: no command compared assessed values with sale prices or gave per-prediction ranges (exit 2). `ratio` reproduces every statistic of the standard's own Table 10.2 from its Table 10.1 data (54 sales: median 0.8678, COD 24.65, PRD 0.993, PRB 0.1871, VEI 48.53 with the R7 grouping of Appendix E.5). `conformal` on synthetic multiplicative-noise home prices (400 calibration, 2000 test rows): a plus-or-minus 1.645 RMSE band covered 75.8% of high-tier homes on the tuning seed and 78.3% on the held-out seed; the relative conformal band covered 90.9% and 88.8%, all tiers 88.8-91.8%. The additive conformal band also undercovers the high tier (71.6%, 68.9%) and `--by` flags it.

### C-20261212-4 · 2026-12-12 · 0.12.0: dw.py fd, functional dependency check (book round)
- because: harvestwright book shan-universal-data-modeling (Universal Data Modeling, Jun Shan, ch. 2, 7, 8)
- files: scripts/dw.py (fd, fd_scan), SKILL.md (Step 1), .claude-plugin/plugin.json, tests/test_dw.py, tests/fixtures/heldout-fd-orders.csv

`fd` tests whether a column set determines another and lists keys holding more than one value (a partial-key or non-key dependency in a flat export); `--scan` lists single-column dependencies that hold with repeats. Held-out orders file written before coding, with three planted drifts (a renamed product, a changed price, a recased city): before, no command reported them (`dedupe` by order key sees distinct rows, `profile` looks at one column); after, `fd` finds all three and passes the true key (order_id, line -> product_id). Not built: a type 2 history check (open row per key, overlapping periods), recorded in SKILL.md as the rules.

### C-20261212-3 · 2026-12-12 · 0.11.0: dw.py dedupe and normalize (book round)
- because: harvestwright book python-for-ai-and-data-analysis (Python for AI and Data Analysis, Schildgen, ch. 5.4.3, 5.4.4, 5.4.6)
- files: scripts/dw.py (dedupe, normalize), SKILL.md (description, Step 1), README, .claude-plugin/plugin.json, tests/test_dw.py

`dedupe` keeps one row per key, separates exact repeats from conflicting rows, lists the differing columns (and which are blank on one side only), and with `--keep merge` prints every cell it filled; it warns when most keys conflict. `normalize` folds case and whitespace variants onto the most common spelling (ties: trimmed, then sort order, never row order), writes `column,from,to,code` and reapplies a saved map. Before: neither command existed (exit 2). Generated 100-row file with 3 exact repeats and 2 conflicting key pairs: exact 3, conflict 2, 95 rows out; rerun on OUT 0 and 0. Location Chicago/chicago/"Seattle "/Seattle: 4 distinct to 2, rerun with the map changes 0 rows. Held-out (not used while building): a 1,589-row playlist export keyed on track and artist gave 0 exact and 54 conflicting keys (the same song on a single and an album, different URI and date: real conflicts, not repeats), rerun 0 and 0; normalize on its label and album columns folded 315 to 311 and 815 to 814 labels, rerun with the map 0. Two fixes came from held-out runs: a 1,402-row bundle file keyed on the wrong column printed 57-line lists, so lines are capped at 5 and a wrong-key warning fires when most keys conflict. The album fold 'fade' to 'Fade' may join two different albums; SKILL.md says to read the folded list. Tests 55 to 61.

### C-20261212-2 · 2026-12-12 · 0.10.0: dw.py schema-diff; check pattern, required, min_rows, fresh, contract header (book round)
- because: harvestwright book building-data-products-by-jean-georges (Building Data Products, Perrin)
- files: scripts/dw.py (check, schema-diff), SKILL.md (description, Step 1), README, .claude-plugin/plugin.json, tests/test_dw.py

`check` gains a per-column `pattern` with `max_invalid_share`, `required: false` for optional columns (a missing column already failed and still does), dataset rules `min_rows` and `fresh` (newest time in a column within `max_age_days`; unreadable times are skipped with a warning), and an optional header (id, version, status, owner, description) that turns on a warning for undescribed columns. A bad regex or an out-of-range share exits 2 naming the column. `schema-diff` labels changes major, minor or patch, suggests the next version and exits 1 on a major change. Before: a file with two malformed emails, a missing column, 40 of 100 required rows and data 2,511 days old failed 1 of 4 planted problems (the missing column); after: 4 of 4. Held-out schema pair (looser null share, tighter invalid share, required turned on, shorter freshness; not used while building): 4 of 4 changes labelled as expected, bump 3.0.1 to 4.0.0, and check under the new schema caught the three planted failures; the only miss was in the test's own expectation (fresh reported under its column name). The major/minor split follows the book's contract-versioning rule, unverified beyond these cases; a changed pattern counts as major because a wider regex cannot be proven. The SKILL.md paragraph on keeping superseded schemas and pinning versions is a book rule, unverified. Tests 49 to 55.

### C-20261212-1 · 2026-12-12 · 0.9.0: dw.py sim, calibrate, rate (book round)
- because: harvestwright book measure-cybersecurity-risk-2nd (How to Measure Anything in Cybersecurity Risk 2e, Hubbard and Seiersen)
- files: scripts/dw.py (sim, calibrate, rate), SKILL.md (description, new Step 4c), README, .claude-plugin/plugin.json, tests/test_dw.py

`sim` turns 90% ranges into a Monte Carlo over an arithmetic-only formula (AST-checked), with percentiles, exceedance, a second-seed tail check and the formula at input means beside the simulated mean. `calibrate` gives the hit rate of past ranges with an exact binomial p and the Brier score of past probabilities. `rate` gives a beta posterior interval and the rule of succession at zero hits. Before: no such commands. Known case (product of two lognormals, 90% ranges 10-100 and 2-8): simulated median 126.5 against analytic 126.49 (0.0%), mean at input means 176.6 against simulated 177.4. Held-out residual value (rent uniform, vacancy and cap beta, cost normal; not used while building): formula at input means 141,500 against simulated mean 148,500, a +4.9% flaw-of-averages gap. The beta fit is a moment fit, and the value-of-information and bounds-first lines in Step 4c are book rules, unverified. Tests 40 to 48.

### C-20261211-1 · 2026-12-11 · Six lessons from a two-machine research run (no version change)
- because: user request; L-003 to L-008
- files: LEARNINGS.md (Active), evergreen.json (counts), ai-docs/HANDOFF.md, ai-docs/log

Six lessons recorded from a run split between a hosted session with the repository and a PC with the data: count the measure behind unread categories (L-003), as-of dates per source and per column (L-004), rules in a file with tagged runs and a diff (L-005), licensed values as pass or fail with a scan before a merge (L-006), the repository as the channel between two machines (L-007), and a checked list of hosts that refuse scripts (L-008). SKILL.md and dw.py are unchanged; two possible commands are noted in the handoff.

### C-20261205-4 · 2026-12-05 · 0.8.0: dw.py lift, drift, split; profile pile-up (book round)
- because: harvestwright books data-science-for-business-foster-provost, hands-on-machine-learning-with-scikit, interpretable-ai-building-explainable-machine-learning, weapons-of-math-destruction-cathy-o (Data Science for Business (Provost and Fawcett), Hands-On Machine Learning 3rd ed. (Geron), Interpretable AI (Thampi), Weapons of Math Destruction (O'Neil)); R-20261205-2
- files: scripts/dw.py (lift, drift, split, profile pile-up warning), SKILL.md (description, Step 1, Step 4, Step 4b), README, .claude-plugin/plugin.json, tests/test_dw.py

`lift` reports base rate, majority accuracy, rank-sum AUC with ties averaged, hit rate and lift by depth, and with a benefit matrix the expected profit per cut-off, the best cut-off and the best under a budget; it warns on a 0.5 cut-off that predicts nobody, a deploy rate unlike the file's and a matrix that counts a gain twice (Provost ch. 7-8). `drift` gives PSI over OLD's deciles, centre shift in OLD sd, new categories and empty-share change (Thampi ch. 1, Geron ch. 2). `split` is a stable hash split by key. `profile` warns on a pile-up at the exact max or min. SKILL.md: baselines beside every score, inputs known at decision time, selective labels, proxies, test set aside early, 95% interval, datasheet. Held-out fixture (capped column, drifted column, new category, scored file with a known best cut-off, snapshot pair with rows added): 0.7.0 catches 1/5 (new category, via range), 0.8.0 catches 5/5. Tests 29 to 35.

### C-20261205-3 · 2026-12-05 · 0.7.0: dw.py series, corr, range; Cohen's d (book round)
- because: harvestwright books think-stats-allen-downey (Think Stats, Downey), applied-predictive-modeling (Applied Predictive Modeling, Kuhn and Johnson), interpretable-machine-learning-python-2nd (Interpretable Machine Learning with Python 2e, Masis), time-series-analysis-python-cookbook-engineering (Time Series Analysis with Python Cookbook 2e, Atwan)
- files: scripts/dw.py (series, corr, range, compare Cohen's d and `< 1/N` p), SKILL.md (description, Step 1, Step 4b), README, tests/test_dw.py

`series` checks a time column per series: unparsed, duplicate and out-of-order stamps, gaps over 2x the median interval, mixed UTC offsets, epoch unit, stuck-value runs (Atwan). `corr` gives Pearson and Spearman per numeric pair, the greedy-filter drop at |r| >= 0.9 and a nonlinearity warning; prediction pruning, not cause (Kuhn and Johnson, Downey). `range` flags NEW rows outside TRAIN's numeric range or categories (Kuhn and Johnson on extrapolation). `compare` adds Cohen's d (Downey on effect size) and prints a zero-hit permutation p as `< 1/N`. SKILL.md: store UTC and fill gaps only with a reason, no binning before modelling, per-group error rates naming the favourable label (Masis). Held-out messy file (duplicate stamp, gap, out-of-order row, unseen category, out-of-range value, correlated pair): 0.6.0 flags 2/6 (out-of-range and unseen category, via profile --schema-out then check), 0.7.0 flags 6/6. Tests 21 to 27.

### C-20261205-2 · 2026-12-05 · 0.6.0: profile warnings, max_null_share, dw.py compare (book round)
- because: harvestwright books kohavi-online-experiments (Trustworthy Online Controlled Experiments, Kohavi, Tang, Xu), bruce-practical-statistics (Practical Statistics for Data Scientists, Bruce and Bruce), kuhn-feature-engineering (Feature Engineering and Selection, Kuhn and Johnson), walker-data-cleaning-cookbook (Python Data Cleaning Cookbook, Walker); R-20261205-1
- files: scripts/dw.py (profile warnings, check max_null_share, compare), SKILL.md (Step 1, Step 4b, Report), README, tests/test_dw.py

`profile` prints `warn` lines per column: placeholder values meaning missing, numbers stored as text, case/space spelling variants, near-zero variance (Kuhn's 19x ratio), 1.5 IQR outliers with skew, and a skew-versus-row-count flag (Kohavi's 355 x skew squared). Schema rule `max_null_share`. New `compare`: sample ratio mismatch test first, keys in both groups, then difference with bootstrap CI and permutation p; non-significant reads "inconclusive". Held-out messy file: 0/6 planted problems flagged before, 6/6 after. Tests 16 to 21. The leakage rule Kuhn proposes was already in Step 4b; A/A simulation and missing-together patterns deferred.

### C-20261205-1 · 2026-12-05 · 0.5.1: description cut from 935 to 654 characters
- because: user request (token budget clean-up; the description is loaded in every session)
- files: SKILL.md (frontmatter description)
- Same trigger phrases and boundary clause (checked with tokenwright-catalog `tidy.py check`: no lost triggers); dropped the long tool list and restated rationale.

### C-20261204-8 · 2026-12-04 · 0.5.0: dw.py groups, join, --encoding; Step 4b assess honestly
- because: harvestwright book harvest of The Elements of Statistical Learning (Hastie, Tibshirani, Friedman), An Introduction to Statistical Learning with Python (James et al.), Statistical Rethinking 2e (McElreath), Python for Data Analysis 3e (McKinney)
- files: scripts/dw.py, SKILL.md (Step 2 join note, new Step 4b), README, tests/test_dw.py
- `groups` scans groups with a sign test, Benjamini-Hochberg correction, bootstrap SE and thin groups untested (synthetic 40 groups with 2 planted: old >10% ratio rule 9 false hits, groups 1; held-out 60 groups: 13 vs 0, both planted found each time). `join` reports key cardinality and join row counts before a merge. `--encoding` with byte offset on decode errors. Step 4b: cross-validation with selection inside the fold, shuffled-target leak test, nested CV for p > n, causal controls, missing data, extrapolation.

### C-20261204-7 · 2026-12-04 · 0.4.0: dw.py check and profile --schema-out
- because: harvestwright ap-pandera (unionai-oss/pandera, pattern only), R-20261204-3
- files: scripts/dw.py, SKILL.md (description, Step 1), README, RESEARCH.md, tests/test_dw.py

`profile --schema-out` drafts a per-column schema; `check FILE --schema` validates all rules lazily with counts and sample keys, thin columns reported as thin. 3 tests. RESEARCH.md gains the dlt and pandera/great-expectations notes.

### C-20261204-6 · 2026-12-04 · Step 2: cross-source matching and enrichment rules
- because: harvestwright fredy-fp-dedup, fredy-host-pacer, fredy-geocode-guard (orangecoding/fredy, ideas only)
- files: SKILL.md (Step 2)
Two paragraphs: match records from several sources in two tiers (exact hash, then a blocked fingerprint of physical attributes with tolerance; text corroborates only; removed records readmit their duplicates), and enrich rows politely (keep source values, coordinate pairs both or neither, dated misses retried, one queue per host with capped Retry-After).

### C-20261204-5 · 2026-12-04 · evals: upsert action case, 3 runs per case
- because: T-20261204-4
- files: evals/evals.json (action-2), tests/evals_run.py (--runs, db_rows)

Added an upsert action case and multi-run support in the harness. No skill text changed.

### C-20261204-4 · 2026-12-04 · 0.3.1: description tuned from the first eval run
- because: T-20261204-2, L-002
- files: SKILL.md (description)

Description now says to load the skill before comparing, profiling or loading rows, and quotes the diff-by-id and regression-on-assessor-values prompt shapes. T-20261204-3: 6/6.

### C-20261204-3 · 2026-12-04 · 0.3.0: dw.py upsert
- because: user request (continue prompt)
- files: scripts/dw.py, SKILL.md (description, Step 3), README

`dw.py upsert` writes CSV or JSON rows into sqlite by key, idempotently; 3 tests added.

### C-20261204-2 · 2026-12-04 · 0.2.0: public launch
- because: user request
- files: repo root (README, LICENSE, SECURITY.md, .claude-plugin, .github/images)

MIT licence, marketplace manifest, banner and social preview, wiki; the skill text did not change.

### C-20261204-1 · 2026-12-04 · Created as an evergreen unit
- because: user request
- files: SKILL.md, RESEARCH.md, LEARNINGS.md, evergreen.json (skills: also TESTS.md and evals/evals.json)
- Initial version. Tier `moderate`, interval 30d. See R-20261204-1 for the research basis; the first test run, for a skill, is logged in TESTS.md.
