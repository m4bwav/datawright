# Learnings: datawright

Procedural lessons for [SKILL.md](SKILL.md). Research findings live in [RESEARCH.md](RESEARCH.md); every change is logged in [CHANGELOG.md](CHANGELOG.md); test runs in [TESTS.md](TESTS.md); state in `evergreen.json`. Format and write-time gate: MAINTENANCE.md (LEARNINGS-FORMAT). Retired entries go to LEARNINGS-ARCHIVE.md with a reason.

Write an entry the moment a real signal happens: a user correction, the same error twice, a discovered workaround, an environment fact, a stated preference, a failed test or a failure in use. Check existing entries first, by meaning (`evergreen.py search "<the lesson>" --kinds learnings` finds near-duplicates in every registered unit): add / update / retire / none. Trigger and Hypothesis are required. Promote after three confirmations; retire when harmful > helpful.

## Active

### L-021 · 2026-12-22 · Choose a method on two unlike data sets, then hold a third back
- Trigger: 2026-12-22, building `late`: delay rates pooled over all events did as well as medians on San Francisco police reports and were about to be built in. On OpenAlex they missed by 9 to 13% where the medians missed by 2 to 3%.
- Hypothesis: one data set has one kind of trouble. San Francisco has steady delays; the odd group (papers dated only to the year) was not in it.
- Rule: before settling on a method, run every candidate on a second set from another source with other faults. Then test the winner once on a third set nobody has looked at.
- Evidence: R-20261222-9, ai-docs/log/2026-12-22-200000-late-rows-replayed.md
- Scope: global
- Status: active · helpful 1 · harmful 0 · last_confirmed 2026-12-22

### L-018 · 2026-12-22 · DuckDB's "Allocation failure" is the machine, not your memory_limit
- Trigger: 2026-12-22, cutting a mirror into monthly files: a pass of 101 batches died at batch 34 with `Out of Memory Error: Allocation failure`; five minutes later 42 GB were free.
- Hypothesis: both cases raise the same `OutOfMemoryException`, so it reads as one's own limit. Only the text tells them apart: the limit's message (`could not allocate block of size`, `failed to allocate data of size`) ends in how much of the limit is used.
- Rule: on `Allocation failure` close the connection, wait three minutes, delete the batch's half-written files and try again, four times at most. Change `memory_limit` only for the message that shows used and total.
- Evidence: both messages reproduced twice on DuckDB 2.0.1, by two sessions (limit 400 and 300 MB; process capped at 1.5 and 1.2 GB, where a 600 MB limit with a `temp_directory` finished); a planted failure in the cutting script cost one wait, four in a row ended the pass; references/bulk-snapshots.md
- Scope: global
- Status: active · helpful 1 · harmful 0 · last_confirmed 2026-12-22

### L-017 · 2026-12-22 · A test on the same neighbours the correction used passes by itself
- Trigger: 2026-12-22, after `hedonic --area` subtracted each home's neighbours' median error, Moran's I found no location in any of 72 runs (36 township-years, with and without neighbourhood codes), also in the twelve where the step did not price unseen homes better. With errors shuffled between homes, so no location at all, the index still fell, from 0.002 to -0.065.
- Hypothesis: the correction removes exactly what the test looks for, namely likeness between near homes, whether or not it was signal.
- Rule: judge a correction on rows it has not seen, and print that figure next to the diagnostic. On the shuffled errors the unseen figure was right 20 times out of 20: the step made it worse. Give the baseline the trivial part of the correction first. Least-squares errors average zero but their median does not, and that shift alone was about half of the gain first measured on top of the neighbourhood codes.
- Evidence: Cook County IL sales, townships 21, 31 and 71; C-20261222-3
- Scope: global
- Status: active · helpful 1 · harmful 0 · last_confirmed 2026-12-22

### L-016 · 2026-12-22 · A weight of one over a fitted variance needs a floor tied to the average, not to the smallest value
- Trigger: 2026-12-22, printing standard errors for `repeat --weighted` on real sales gave errors of 100% and more. The fitted variance had crossed zero, and the floor was the smallest squared residual, close to zero: 3 of 2,295 pairs held all the weight. The index itself had looked normal.
- Hypothesis: a straight line through squared residuals can go below zero at either end, and a near-zero floor turns that into a near-infinite weight. Synthetic tests never showed it, because they were built with the slope the method expects.
- Rule: floor a fitted variance at a share of its mean (a tenth here) and check the largest weight against the median. Test a weighted fit on real data, or with the slope reversed. Print the error next to the estimate: it shows a fault the estimate hides.
- Evidence: Cook County IL parcel sales, split halves of the homes; C-20261222-2
- Scope: global
- Status: active · helpful 1 · harmful 0 · last_confirmed 2026-12-22

### L-015 · 2026-12-22 · One bad row aborts a whole COPY, and a trial on good files will not show it
- Trigger: 2026-12-21, rebuilding OpenAlex abstracts in DuckDB with a cast from JSON to MAP: the first 185 files ran clean, then two passes died within three batches, on a word held twice (`Map keys must be unique`) and an index cut off at 32,759 bytes (`Malformed JSON`).
- Hypothesis: a strict cast is all or nothing per query, and damage of one row in thousands does not show in a small trial.
- Rule: wrap a conversion of outside data in `TRY(...)`, keep the rows that come out NULL countable, and compare that count with the rows read; plant one bad row of each known kind in the test.
- Evidence: 1 of 14,220 and 1 of 2,507 rows NULL in the batches that had crashed, same text in 5,340 of 5,340 on a clean file; planted rows rerun 2026-12-22; references/bulk-snapshots.md
- Scope: global
- Status: active · helpful 1 · harmful 0 · last_confirmed 2026-12-22

### L-014 · 2026-12-22 · A job publishes its own result; the shell around it cannot know that it worked
- Trigger: 2026-12-21, a three-pass cut in a shell loop printed "moved" after every pass; two of the three had failed and moved nothing, which only a look at the log showed.
- Hypothesis: a loop that prints a fixed line after each command reports that the loop ran, not that the command did.
- Rule: move or rename the finished output inside the script, after its last step; let the wrapper write FAILED on a non-zero exit; count the result against a count made another way before anything reads it.
- Evidence: the cut log of 2026-12-21; references/bulk-snapshots.md
- Scope: global
- Status: active · helpful 1 · harmful 0 · last_confirmed 2026-12-22

### L-013 · 2026-12-20 · OpenAlex misses most US dissertations: ask for the school, then read the department's PhD alumni list
- Trigger: 2026-12-20, a person's 2011 classics PhD: a full scan of 1,563 name matches in the OpenAlex works mirror and the live API found nothing; the department's alumni web page listed the name, dissertation title, year and advisor at once.
- Hypothesis: theses reach OpenAlex only through repositories that feed it; ProQuest-only theses are absent, so an empty result says nothing about whether the work exists.
- Rule: for a dissertation or a person's early work, ask for the school and field before any full scan; check the department's PhD alumni or dissertation list, then the university repository and WorldCat; report an OpenAlex miss on a thesis as "not indexed", never as "none".
- Evidence: a private person lookup on a local OpenAlex mirror, 2026-12-20
- Scope: global
- Status: active · helpful 1 · harmful 0 · last_confirmed 2026-12-20

### L-012 · 2026-12-20 · A regex over a nested list column costs five times a plain scan; DuckDB 2 drops the arrow lambda
- Trigger: 2026-12-20, OpenAlex works (744 GB): a filter applying regexp_matches to every authorships[].raw_author_name took 22 minutes at 12 threads, against about 4 minutes for a full-table group-by. DuckDB 2.0.1 then refused `list_filter(x, x -> ...)` (deprecated arrow lambda) and `ilike any([...])`.
- Hypothesis: the list comprehension unnests and runs the regex per element of every row; no pruning helps on a nested column.
- Rule: quote 20-25 minutes, not the plain-scan time, for a regex over a nested list; run it once in the background, save every hit with the columns later questions need to a small parquet, and ask the follow-up questions of that file. Put a cheap prefilter first when one exists (a contains() on the lowercased surname before the regex). In DuckDB 2 write list comprehensions `[x for x in l if ...]` and `regexp_matches(col, 'a|b')` instead of the arrow lambda and ilike any.
- Evidence: a private person lookup on a local OpenAlex mirror, 2026-12-20
- Scope: global
- Status: active · helpful 1 · harmful 0 · last_confirmed 2026-12-20

### L-019 · 2026-12-20 · A heavy filter over a full dump: extract the subset once, then ask every question of the subset
- Trigger: 2026-12-20, OpenAlex mirror (release 2026-10-14), "AI x real estate x Atlanta": one DuckDB pass filtering works by `list_has_any(flatten([[i.id for i in a.institutions] for a in authorships]), <316 Atlanta ids>)` OR `lower(abstract_inverted_index::varchar) like '%atlanta%'` took 1 h 32 min at 12 threads, against about 3 to 4 min for a plain group-by over the same table. The 692,602-row subset it wrote (608 MB parquet) then answered the AI and real estate filters in about 15 s.
- Hypothesis: building nested lists per row and casting a large map or struct column to text on every row cost far more than the scan itself; the progress bar's early estimate (4 min) was off by 20x.
- Rule: when a filter builds lists or casts nested columns per row, run it once in the background, write the matching rows (with the columns later questions need, abstract already cast) to a parquet subset, and run every follow-up question against the subset. Don't trust DuckDB's early time estimate for such a filter. Also, an abstract stored as an inverted index (word -> positions) cannot match a phrase: match each word as a quoted key (`'%"estate"%'`) and require all of them, accept that word order is lost, and check a sample of the hits by hand (18 keyword hits, 10 genuine).
- Evidence: technique-harvest ai-docs/log/2026-12-20-openalex-ai-realestate-atlanta.md
- Scope: global
- Status: active · helpful 1 · harmful 0 · last_confirmed 2026-12-20

### L-011 · 2026-12-20 · Person lookups in a bibliographic dump: name regex over all variants, then a human picks the cluster
- Trigger: 2026-12-20, OpenAlex mirror, a family member's papers: the authors table (48 GB, unpartitioned by name) took 4 min 45 s at 12 threads for one regex pass, about as long as the works scan. A name regex over display_name and display_name_alternatives returned 17 records for one common name: a 1891-1970 political scientist, a CHOP cardiologist, a UBC proteomics researcher, split one-work records of the same people, and an alternative that was a garbled coauthor string. Printing the rows on Windows wrote cp1252, so reading the file back as UTF-8 failed on a non-breaking space.
- Hypothesis: author disambiguation splits one person into several records and merges strangers; the name alone cannot say who is who, and only the person asking knows the field and employer.
- Rule: match a lowercase regex with word boundaries over the display name and every alternative in one pass, write the candidates to a file, group them by institution and topics, and let the requester choose; never pick one. Budget a full scan for authors too, and collect several questions into that one pass. On Windows set PYTHONIOENCODING=utf-8 (or write files with encoding='utf-8') before saving query output.
- Evidence: a private person lookup on a local OpenAlex mirror, 2026-12-20
- Scope: global
- Status: active · helpful 1 · harmful 0 · last_confirmed 2026-12-20

### L-010 · 2026-12-20 · Keyword counts over records need field scoping and word boundaries
- Trigger: technique-harvest, 2026-12-20, "how many papers discuss real estate and Atlanta": a regex over whole candidate rows gave 20 hits; all were false (`Georgia` matched the Georgia Tech affiliation field, `rent` matched "current", `property` matched math properties). Scoped to title plus abstract with `\b` boundaries and exact place names: 1 hit, and it was off topic too.
- Hypothesis: metadata fields (affiliations, venues, tags) and substrings of common words carry the search terms far more often than the topic does.
- Rule: before reporting a keyword count, match only the content fields, use word boundaries, read a sample of 10 hits, and give the count together with its scope (which corpus and fields); state that the number is approximate.
- Evidence: technique-harvest ai-docs/log/2026-12-20-institutions-all-subjects-s7.md
- Scope: global
- Status: active · helpful 1 · harmful 0 · last_confirmed 2026-12-20

### L-009 · 2026-12-19 · Mirror a bulk Parquet dump by download-then-convert, with memory caps, never by remote queries
- Trigger: 2026-12-19, OpenAlex snapshot (744 GB works, 1898 files). Remote DuckDB httpfs ran at 13 MB/s total (about 17 h); 16 parallel remote readers used up 61 GB of RAM and wrote empty temp files. A publication-date slice saved nothing because the dump is partitioned by update date and row groups mix all years.
- Hypothesis: one S3 stream is slow here (about 2.5 MB/s) but many streams add up; DuckDB's default memory limit is per connection, so parallel connections multiply it.
- Rule: read the manifest and quote sizes first; download whole files about 32 at once, convert at most 6 at once with threads, memory_limit and temp_directory set; write .tmp then rename, skip done files, log one line per file; check the partition key before planning a filtered slice.
- Evidence: technique-harvest ai-docs/log/2026-12-19-openalex-snapshot-test.md; the mirror build script beside the data; 867 files OK, 0 FAIL at 48 MB/s
- Scope: global
- Status: active · helpful 1 · harmful 0 · last_confirmed 2026-12-19

### L-008 · 2026-12-11 · A source that refuses a script is out for every tool: keep a list the fetch step checks
- Trigger: one research run of 2026-12-09 to 12-11 met about 25 hosts that turned a script or a fetch tool away. Before a list existed, helper sessions tried a browser tool, an unofficial copy and a content delivery address for the same pages.
- Hypothesis: a refusal read as a technical fault invites a second route; read as the site's decision it ends the matter. A hold that lives in prose never reaches the brief a helper actually gets.
- Rule: record the refusing host the same day in one list file; have the fetch step check every address against it before any request; try no other tool, cache, archive or mirror; name the step for a person instead. A hold covers the whole host until its owner narrows it.
- Evidence: a private land-records project, 2026-12-11: a host list of 28 entries with a checker script and tests
- Scope: global
- Status: active · helpful 0 · harmful 0 · last_confirmed 2026-12-11

### L-007 · 2026-12-11 · When the code session and the data sit on different machines, the repository is the only channel
- Trigger: on 2026-12-11 a hosted session had the repository and web search but could not reach the data servers; a PC had the data and the licensed files. Eight request parts went across and came back in about four hours once the pattern settled. Before that, prompts that held state went stale after one commit, the hosted clone was shallow so a comparison with main failed, and its remote refs for the other side's branches were stale because the clone tracked only main.
- Hypothesis: two sessions that cannot talk will each rebuild what the other has unless one written request and one written answer pass between them; anything that needs a person's hands gets found last unless it is named first.
- Rule: the data machine pushes each dated snapshot to an orphan branch and its answers as files on its own branch; the code session writes one request file a day, parts lettered, and never edits the answers. Each side pushes only its own branch. Fetch the other side's branches by name and unshallow before comparing with main. Keep one standing prompt per job that holds no state. Say in the first message of a plan which steps only the data machine, or only a person, can do.
- Evidence: a private land-records project, 2026-12-11: request file, standing prompt and eight answer notes
- Scope: env:hosted-session
- Status: active · helpful 0 · harmful 0 · last_confirmed 2026-12-11

### L-006 · 2026-12-11 · Licensed values cross a boundary as pass or fail and a count, and a scan that errors has not run
- Trigger: on 2026-12-11 research notes written beside a vendor-licensed workbook were merged into a shared history. The first scan for licensed figures, one long search pattern, stopped with an error and printed nothing, which looks the same as a clean result. Rewritten as a short script over the added lines of the diff, it gave 32 hits to read, none of them licensed. Seven files looked like whole-file changes until their line endings on the target branch were compared.
- Hypothesis: an empty result and a failed command both print nothing; a merge is the last point where licensed data can still be kept out of a history.
- Rule: a check against licensed data records pass or fail and the number of rows behind it, never the value. Before a merge, list every added line that holds a figure near a word for the licensed measure, read each hit and say what it is; treat an error or an empty run as not run. Compare line endings with the target branch before calling a file changed.
- Evidence: a private land-records project, 2026-12-11: two merges scanned by script (32 hits and 3 hits read, none licensed); tests run on each merge result
- Scope: global
- Status: active · helpful 0 · harmful 0 · last_confirmed 2026-12-11

### L-005 · 2026-12-11 · Keep the rules in a file, rerun them on a saved snapshot, and diff two tagged runs
- Trigger: over 2026-12-10 and 12-11 the thresholds of a screening funnel changed more than once. They lived in script flags and in prose, so each change meant edits in several scripts, and nobody could say which rows a change had moved without reading two whole lists.
- Hypothesis: when fetch, rules and output are one step, a rule change costs a fetch and its effect is invisible; split, the fetch is paid once and the effect is a diff.
- Rule: fetch once into a dated snapshot. Keep every threshold in one dated rules file. Tag each run with its snapshot and its rules file, write its output under that tag, and `dw.py diff` two tagged outputs by key before anyone reads the new list: rows in, rows out, rows whose verdict moved.
- Evidence: a private land-records project, 2026-12-11: a runner with a rules file and a run comparison, 15 tests
- Scope: skill
- Status: active · helpful 0 · harmful 0 · last_confirmed 2026-12-11

### L-004 · 2026-12-11 · A fresh file can hold a stale column: record an as-of date per source and per column
- Trigger: on 2026-12-11 one day of checking records turned up three stale facts inside sources that were themselves current: a case layer that still showed a decision as pending two years after it was made, a yearly layer whose older year gave an older class than the newest year for the same record, and a watch-list line that was true on the day it was written. A point lookup also placed one record in the wrong area until its outline was used. Each read as a present fact.
- Hypothesis: a snapshot is dated by its fetch, but a column inside it can be loaded on its own schedule, and a derived list is true only on the day it was made.
- Rule: store with each snapshot the source's own as-of date, and a separate one for any column or table with its own refresh. When two sources disagree, take the newest dated one and say which. Report "not covered after DATE", never "no change". Re-read any carried-over status at its source before it reaches a result.
- Evidence: a private land-records project, 2026-12-11: vetting notes
- Scope: skill
- Status: active · helpful 0 · harmful 0 · last_confirmed 2026-12-11

### L-003 · 2026-12-11 · Count the measure behind every category a rule table has never read
- Trigger: on 2026-12-11 a filter keyed on a category label kept rows whose label was in a rule table and filed every other row as "check later". A hand count of the unread labels, weighted by the measure the work cared about instead of by rows, found one unread label that held a material amount and should have passed, and showed the rest held nothing worth a read. `dw.py join --expect many-to-one` reports unmatched keys as a count of keys ("left only: 1 keys"), which hides both cases.
- Hypothesis: a key with no rule reads as "nothing there"; a count of keys or rows hides it when a few rows carry most of the measure.
- Rule: after every load, list each key value that has no rule with its rows and its summed measure, largest first. Read the top ones before trusting the filter. Report the rest as unread, never as a fail or a pass.
- Evidence: a private land-records project, 2026-12-11: a label census script with tests
- Scope: skill
- Status: active · helpful 0 · harmful 0 · last_confirmed 2026-12-11

### L-002 · 2026-12-04 · A description that names the CLI's subcommands lets the model skip the skill
- Trigger: T-20261204-2; the model ran or reimplemented dw.py without loading SKILL.md, and a regression prompt missed 'fit a model to these values'
- Hypothesis: a description that already says what the script does reads as enough; matching needs the user's words (regression, assessor, diff X by id)
- Rule: say in the description that the skill holds the script's path and flags and must load first; quote real prompt shapes, not paraphrases
- Evidence: T-20261204-2, C-20261204-4

### L-020 · 2026-12-13 · A rebuildable sqlite index beats per-question diff scripts across many runs
- Trigger: parcelwright Atlanta squeeze, 2026-12-13: 186 dated runs in JSON, 92,376 parcels; the agent kept writing one-off diff scripts to compare runs and check the seen list. One `parcel_index.py` (stdlib sqlite3, about 240 lines, 5 s rebuild) replaced them at once.
- Hypothesis: when questions repeat across runs, joins in SQL are cheaper than re-reading files each time; a cache rebuilt from the files avoids schema migration and drift.
- Rule: at the second hand-written cross-run diff, build a drop-and-rebuild sqlite index with the recurring questions as subcommands; keep files as the source of truth and the database out of git.
- Evidence: parcelwright 0.89.0 (PR 136), C-20261213-1
- Scope: global
- Status: active · helpful 1 · harmful 0 · last_confirmed 2026-12-13

### L-001 · 2026-12-04 · Numeric text must compare by value in a diff
- Trigger: first dw.py test run; keys and values like 101 vs 101.0 and 2 vs 2.0 showed as changes or mismatched keys
- Hypothesis: CSV gives strings, JSON gives numbers; comparing raw text makes false positives
- Rule: normalize numbers (integral floats as ints) before fingerprinting; keep the no-change rerun test
- Evidence: tests/test_dw.py test_no_change_rerun_has_zero_false_positives
- Scope: skill
- Status: active · helpful 1 · harmful 0 · last_confirmed 2026-12-04
