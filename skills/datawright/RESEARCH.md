# Research: datawright

Findings that back [SKILL.md](SKILL.md). Changes they caused are logged in [CHANGELOG.md](CHANGELOG.md); procedural lessons live in [LEARNINGS.md](LEARNINGS.md); test runs and their evidence in [TESTS.md](TESTS.md); schedule and state in `evergreen.json`. Protocol: MAINTENANCE.md.

<!-- harvestwright: ap-pandera https://github.com/unionai-oss/pandera tier - 2026-12-04 -->

Topic: Local data engineering and data science: change data capture, upserts, profiling, small-sample rules, DuckDB/polars/delta-rs versions. Tier `moderate`. Last refresh 2026-12-04; next due 2027-01-03.

## Current understanding

- Light local stack (checked 2026-12-04): DuckDB 2.0.1 LTS (2026-11-20; 2.0.0 of 2026-10-21 broke storage compatibility on purpose, 1.5 supported to March 2027); polars 2.2.0 (2026-11-24; 2.0 of 2026-10-06 turned out-of-core streaming on by default at 80% of RAM, deprecated cut/qcut, types exact SQL numeric literals as Decimal; 2.2 makes SQL `DELETE` change the registered table and returns char offsets from `str.find`); deltalake 1.7.0 (2026-11-23: faster, lower-memory merges, parallel writes; breaking: `DeltaTable.history()` returns an iterator). All three confirmed on the PyPI JSON API and the GitHub release notes, 2026-12-04.
- Settled practice (seed lessons, 2026-12-04): fingerprint + anti-join CDC between dated snapshots; upsert by key with idempotent reruns; minimum sample before a statistic counts; models need real outcomes, not another model's estimates; one-machine work on DuckDB/polars/delta-rs, not Spark. The harvested repo (ssp-data/practical-data-engineering) itself moved from Spark to delta-rs.

- Heavier libraries to call instead of extending dw.py (2026-12-04): **dlt** (dlt-hub/dlt, Apache-2.0) for real pipelines: incremental cursor with saved state and a lag window, write dispositions append/replace/merge (delete-insert, upsert, scd2), in-batch dedupe by a sort column, hard-delete markers. **pandera** (MIT) or **great-expectations** for declared dataframe checks in pandas/polars code; dw.py check is the stdlib version of the same pattern.
- Backlog gaps vs dlt, build only when a real use asks: (1) a `--since` cursor watermark with lag for incremental pulls; (2) `upsert --dedupe-by COL` keeping the newest row per key instead of refusing duplicates; (3) delete-marker apply and scd2 row-version history.

## Open questions


## Search plan

Four tracks; every refresh runs at least one query on each (scope each to the period since the last refresh; add the year). Protocol §4 explains the tracks and how tooling, practice and testing findings are judged.

Subject (the goal and the latest thinking on reaching it):

- `duckdb release <month> <year>` (duckdb.org/news, duckdb.org/feed.xml)
- `polars release notes <year>` (github.com/pola-rs/polars/releases); `deltalake python release <year>` (github.com/delta-io/delta-rs/releases)
- Official forums of each tool, platform or vendor this unit depends on (announcements, deprecations, breaking changes and known bugs often land there before the docs): `<forum URL>` (announcements category: `<URL>`); a vendor Discourse, community site or the tool repository's GitHub Discussions. Search announcements first, then known issues, since the last check (`site:<forum host> <terms> <month>`, or Discourse `/latest.json`, a category `.rss`, `search.json?q=<terms> after:<date>`). Staff posts are primary sources; user posts are leads to confirm.

Tooling (skills, plugins, MCP servers, scripts, knowledge graphs built for this subject):

- `path:SKILL.md "data engineering"` on GitHub code search, sorted by recently updated; `npx skills find "data engineering"` and skills.sh for install counts
- `https://registry.modelcontextprotocol.io/v0/servers?search=data engineering`; fallback `"data engineering" mcp server site:glama.ai OR site:pulsemcp.com`
- `"data engineering" skill OR plugin OR "mcp server" <year> site:github.com`
- Most used: skills.sh weekly and 24-hour installs for `data engineering` (never all-time; exclude meta and installer skills); `anthropics/claude-plugins-official` and `claude-plugins-community` searched for `data engineering` (record the tier)
- Practitioner test on every candidate: commit in the last 90 days, issues answered, no bundled `*.test.*` or `conftest.py` from an unknown author, author has other work in the area, ships `evals/` or paired results; `path:SKILL.md "data engineering" evals OR benchmark`
- Provenance tiebreaker: which model and reasoning setting wrote each candidate (`evals.json` / frontmatter `model`, README or changelog credit, commit messages); prefer the latest frontier model at its highest reasoning setting, read over inferred
- Supersession sweep: `"data engineering" skill deprecated OR superseded OR archived <year>`; archive flag on every tool already listed here

Most discussed and the converged thinking (comment volume over points; what the most-used and most-discussed sources agree on becomes a claim in Current understanding):

- `hn.algolia.com/api/v1/search_by_date?query=data engineering` and `site:reddit.com/r/ClaudeAI OR r/ClaudeCode "data engineering" <month>`
- OpenAlex `works?search=data engineering agent&sort=cited_by_count:desc&filter=from_publication_date:<last check>`; the two most-cited through Semantic Scholar

Practice (how others use AI agents on this goal, and everything in between):

- `"how I use" OR "my workflow" "data engineering" "claude code" OR codex OR cursor <year>`
- `site:arxiv.org "data engineering" agent "case study" OR empirical OR telemetry <year>`
- `"data engineering" site:simonwillison.net OR site:latent.space OR site:anthropic.com/engineering <year>`; hn.algolia.com `"data engineering" agent` sorted by date

Testing (how work on this subject is verified, and how skills for it are tuned):

- `"data engineering" verify OR validate OR "smoke test" OR checker agent <year>` (what evidence shows the job was done)
- `path:SKILL.md "data engineering" test OR eval OR evals` on GitHub; `"data engineering" evals OR "eval suite" OR regression "agent skill" <year>`
- `site:arxiv.org "data engineering" agent evaluation OR benchmark <year>`; promptfoo, Inspect or DeepEval docs for assertion types that fit this subject

Best sources (primary first): <official docs / changelog / official forums of the tools used / standards body / key papers; for tooling: skills.sh, the MCP registry, the anthropics plugin catalogs; for testing: the subject's own test tools and the eval-framework docs>. Sources that proved noisy: <list, so they are skipped next time; SEO "top 10" listicles and scraped mega-directories are noise by default>.

## Findings log

Newest first. One entry per material finding; a quiet refresh gets one entry saying so. `Track` is subject, tooling, practice, or testing.

### R-20270101-3 · 2027-01-01 · A schema change has two directions
- Summary: Martin Kleppmann and Chris Riccomini, *Designing Data-Intensive Applications*, 2nd edition, ch. 5: new code has to read old data, and while both run, old code has to read new data. Adding a field without a default breaks the first, removing one the second, allowing a further kind of value the second too. `schema-diff` mixed them: removed and added columns were judged for the reader, ranges, statuses and blanks for the files.
- Own check with `check` as the judge: 20,000 random pairs of schemas, 60 small files each. A file that one schema took and the other refused proved 12,392 breaks; every one is now named for the right side. The old label was not major for 2,002 of them.
- Real tables, schemas drafted from dated versions of public CSV files (types, blanks and lists of values, no ranges): in 36 of 187 pairs the newer file held something the older schema ruled out, and the old label called 10 of those minor; on 168 pairs of other makers, run once, 27 of 60. Many of these are drafted lists of values that were never meant as a promise, so the share says how often the question comes up, not how often a program broke.
- Held already: `upsert` and `versions add` were ended 12 times each in the middle of 150,000 rows, and the file was the old one every time; `upsert` keeps a column the file does not have; whole numbers above 2^53 stay exact in `diff` and `upsert`.
- Left out: clusters, replication, consensus (ch. 6, 7, 9, 10). Late rows are `late`, one version per period `versions`, the audit of a derived table `tally` and `same`.
- Magnitude: moderate
- Applied: C-20270101-3

### R-20270101-2 · 2027-01-01 · Which column says something about this one
- Summary: Chen and others, *Information Theory Tools for Visualization* (2016), ch. 6, rank pairs of columns by mutual information, because it sees any shape. They do not say that the value is above zero for unrelated columns too, and that it moves with the bins.
- So the value is only the test (G = 2 n I or Pearson's X2, whichever is smaller, against chi-square, corrected for all pairs). G alone is too ready to find something when cells are few: with a category of 20 values and 200 rows it called 27 of 100 unrelated pairs related at the 5 percent level, X2 alone 13 of 100 for two uneven categories of 20; the smaller one about 5 at most. The size shown is the share of the order of Y that the bins of X explain, less what chance gives, or Cramer's V for two categories.
- Own check on public tables (data portals of Canada, California, Virginia and the UK), set on 72 tables and then run once on 89 others. Every column shuffled by itself: 2 of 267 runs (60, 200 and 1,000 rows) named a pair. Planted into those: a U found in 46, 83 and 85 of the 89, a category that sets a number in 43, 80 and 86.
- What it is good for: in 197 number columns of the 89 tables the best partner was chosen on half the rows, by `--to` and by the strongest Spearman value, and scored on the other half. `--to` was better by more than 0.05 in 38, worse in 6, 0.09 better on average (on 60 other tables: 28 and 3 of 142). Most gains are categories; the plain `corr` has none.
- Limits: unrelated series that drift look related (259 of 600 pairs of random walks), so such pairs get a mark, a category in blocks too. Row numbers and ids are left out by name and by their values.
- Magnitude: moderate
- Applied: C-20270101-2

### R-20270101-1 · 2027-01-01 · Keys compared as numbers run into each other
- Summary: R-20261231-2 kept long ids apart, and `norm` still read every key as a number: 0E1 and 0E2 were 0, 3E1 was 30, 007 was 7, and a trip id such as 2026122514756e7127 was infinity. `versions` had compared keys as text since 0.33.0, the other commands had not.
- Own check: 490 public tables (data portals of Canada, California and Virginia), 988 columns that name every row as text, each taken as the key of a `diff` with one planted change; 986 had a second column to change. The released version lost rows in 2 (219 of 15,539 trips in one), the new one in none. Of these tables 154 with 284 columns were set aside until the code was done.
- What it costs: the same tables read and written by pandas lost the zeros in front of 11 of the 988 columns (ZIP, school district, licence and census ids). The released `join` matched them all the same, which a join in SQL or pandas would not do. Now they stand without a partner, and the new line names every one of them.
- Fits on groups: density against distance in 40 US metros, R2 .74 on rings of 1 km at the median, 22% of the differences between single tracts.
- Magnitude: moderate
- Applied: C-20270101-1

### R-20261231-4 · 2026-12-31 · Rows that contradict themselves, found without a list of rules
- Summary: Georgi Ivanov, *Data Quality Management with AI* (Packt, 2026), ch. 5: a search for outliers does not see a customer with no orders but revenue; ask for contradictions by name. Rahul Kumar Thatikonda, *Predictive Analytics with Python* (Orange Education, 2026), ch. 4: recompute a derived column from its sources within a tolerance and say what a zero divisor gives. Both write the rules by hand. That the rules can be read off the table itself is our addition: a rule counts when chance alone would break it far more often than the rows do, and when the breaks are not the thin end of a spread.
- Own check, unseen: 89 public tables (four open data portals, a fresh draw) after the method was fixed on 180 others. 14 of them held 25 broken rules; read by eye, 20 are worth a look (meter readings that end before they start or do not add up, answers dated before their question, a flag without its value) and 5 need not hold (two causes of death that are zero together). Every formula found in the 269 tables was a true one (17 without a break, 1 with).
- Planted: one wrong cell (ten times the value, one digit off, two cells swapped) in a column of a rule that held. Of the faults that broke the rule, `rules` named the row in 45 of 45 unseen cases, and `check` with the drafted schema of the single columns in 21.
- The Census file of 3,144 counties: it found that each year's population is last year's plus the change, births less deaths, and both kinds of migration, 15 formulas, and no false one.
- A first version without the test against chance took 82 seconds for 127 columns and called hundreds of quotients near zero a rule; with it 2.4 seconds. A single cell with many decimals once undid the rounding of its column, so the places are those of nearly all values.
- A second check on 95 more tables (seed 6262062) and five of New York, Chicago and the Census: 9 of 25 broken rules were one false kind, a percentage held against its own count (`Foster (%) <= Foster`). They are no longer compared; over 476 tables that took out 10 of 120 broken rules, all of that kind, and no other. The language agreed with a second evaluator on 159,272 random cells but for one where terms cancel out. Whole numbers are now compared exactly: ids that differ in the last digit had passed as equal.
- Not tested: whether an agent picks `rules` by itself when a table looks clean.
- Sources: https://www2.census.gov/programs-surveys/popest/datasets/2020-2024/ (read 2026-12-31)
- Magnitude: moderate
- Applied: C-20261231-4

### R-20261231-3 · 2026-12-31 · Does a table add up to its source, and which past months did a pull move
- Summary: James Serra, *Deciphering Data Architectures* (O'Reilly), ch. 5 and 15: add up the same measure in every layer and hold a new report against a known total. Richard J. Schiller and David Larochelle, *Data Engineering Best Practices* (Packt, 2024), ch. 4 and 15: a restated period needs other handling than a small correction. The books give the idea, no method and no numbers.
- Own check: 53 public tables, one summary each by DuckDB (group, count, sum; not rounded, to 2 places, to whole numbers), clean and with one of five planted faults, then 47 other tables after the last change of the program. Clean: 0 alarms in 600 comparisons. Faults with counts: 1,500 of 1,500 named the right group alone. Sums alone: 1,475 of 1,500; the 25 missed are single lost rows with a blank or 0.
- Real pairs: New York Times covid files (states against the country: all 1,158 days agree; counties 2020 against states: 9 of 16,734 state-days differ, all in deaths; the state file of July 2020 against that of December 2020: April to June moved by 0.01% or less). Johns Hopkins daily files on three days: the US state file differs from the sum of its counties in 4 or 5 of 57 or 58 places (Tennessee, California and two cruise ships each time).
- Two faults of the first version came out on real pairs only: lines of a summary were counted against rows of the source, and groups that stand in one file only filled the list.
- `drift` on 78 public number columns, halves of one column: same meaning, no warning; every value less 0 to 40%, 47 warnings (median PSI 0.28); a third of the rows less half, 29; three times the value, 77.
- Not taken from the books: smoothing gaps and peaks until the data fits the trend (it removes news), limits of one to three standard deviations (`usual` found more), a fixed 4% or 10% for restatements (no reason given). Not tested: what a pull of "changed since" misses (deleted rows, late rows with an old time stamp), and a file of corrections kept beside the raw data.
- Sources: https://github.com/nytimes/covid-19-data and https://github.com/CSSEGISandData/COVID-19 (read 2026-12-31)
- Magnitude: moderate
- Applied: C-20261231-3

### R-20261231-2 · 2026-12-31 · Ids read as numbers run into each other
- Summary: found while testing `same`. `norm` turned every number-like text into a float, which holds about 16 digits, and Python's `float` reads `10_1` as 101. Three ids 1234567890123456781 to 3 gave one key in `diff`, `upsert`, `join`, `dedupe`, `index` and `versions`; a planted change in the second went unseen.
- Magnitude: moderate
- Applied: C-20261231-2

### R-20261231-1 · 2026-12-31 · Does a rewritten query give the old rows, and what would notice if not
- Summary: two books on polars print a rewritten query that gives something else, and neither remarks on it. Jeroen Janssens and Thijs Nieuwdorp, *Python Polars: The Definitive Guide* (early release, 2025, ch. 1): the lazy version of a showcase lacks a date filter, and the row counts in print differ by 208. Yuki Kakegawa, *Polars Cookbook* (2024, ch. 12): the query called optimized filters before it ranks, so the ranks mean something else.
- Own check: 16 public tables (7 from open-data portals of Canada and Virginia, 9 lists of homes sold, for sale or for rent), six or seven queries each, the old one in pandas, the right and the slipped new one in DuckDB 2.0.1. Of 169 slipped rewrites 144 changed the result. Seen by the row count 42, by the total of one number column 64, by the first five rows 108, by `same` 144, by `same` on the first 100 rows of the result 134. Right rewrites: 105, no alarm from `same`, 33 from `diff` without `--move`.
- Held-out: 39 more tables (California, Virginia, United Kingdom, Canada), drawn at random after the command was done; one of them showed that keys which differ by a blank at the end were merged, so text is now compared as it stands, and all three sets were run again. Of 280 slips that changed the result: row count 99, total 141, first five rows 231, `same` 280, `same` on 100 rows 255. Right rewrites: 234, no alarm, 54 from `diff`, 3 from `diff --move 1e-9` (sums that cancel to nothing).
- A sum over 7 rows against one over 7 days, homes sold or listed per day in six lists: 1.04 to 1.60 times as high in the middle case, the same on 0 to 50% of the days.
- Hashes: 1.4 million SHA-256 a second in plain Python on one core; 1,000 phone numbers of a known area code all found in 6 seconds.
- Not taken: traps of polars itself (nulls sorted first, `unique` without a fixed order, `set_sorted` on unsorted rows). The books are written for 1.x, polars is not installed here, and nothing was run on 2.x.
- Sources: https://www.ftc.gov/policy/advocacy-research/tech-at-ftc/2024/07/no-hashing-still-doesnt-make-your-data-anonymous (read 2026-12-31)
- Magnitude: moderate
- Applied: C-20261231-1

### R-20261230-5 · 2026-12-30 · A change file with empty fields: cleared, or not sent
<!-- harvestwright: book snowflake-data-warehouse-engineering-by-martin tier - 2026-12-30 -->
- Summary: found while reading the chapter on loading changes (ch. 7) of Martin, Snowflake Data Warehouse Engineering: our `upsert` replaced a stored price with an empty one and called the row updated. Both readings of an empty field are common, and the file cannot tell which one holds, so the default stays and the result says what was replaced.
- Tried on the public list of S&P 500 companies (30 and 42 pulls) and of airports (9 pulls, 86,000 rows), one after the other into one table: the tables are the same as with 0.37.0, and the counts agree with a count made another way. The stock lists never lost a value. The airports lost 1,121 in nine columns, nearly all of them codes.
- A first version took NA, N/A and null for empty, as the rest of dw.py does. In the airports list `NA` is North America, and `--keep-filled` then kept a wrong continent for airports that had been corrected. Now only an empty value counts, and such words are named apart.
- Held out, after the last change: the public list of shared bike systems (12 pulls; nine have a key twice and are refused). Same tables, and the count is right: three values went.
- Time on the airports: 13.3 seconds for nine pulls before, 16.6 with the count.
- Not tested: a source that documents its empty fields as "unchanged".
- Track: practice
- Magnitude: minor
- Applied: C-20261230-5

### R-20261230-4 · 2026-12-30 · Total rows among the data: found by adding up, not by name
<!-- harvestwright: book avoiding-data-pitfalls-ben-jones tier - 2026-12-30 -->
- Summary: Jones, Avoiding Data Pitfalls (2020), ch. 4, tells of a public file of infectious diseases whose sum came out four times too high: rows for a whole state stood among its counties and rows for both sexes beside each sex, and after finding the first he missed the second. In the file that California publishes today, a SUM of the cases is still 3.97 times too high. The names do not settle it (the total is called California), and a name with "total" or "all" in it is often no total ("All other food manufacturing"). Adding up does: a level equals the sum of the other levels wherever all remaining columns are equal, more often than chance allows, within the rounding of the file.
- Tuned on: 135 files from open-data portals, the California file and eight Eurostat tables; then on 154 more portal files and nine more Eurostat tables, which began as a held-out set and were used up by the fixes they led to.
- Held out, run once with the frozen script, every find read by eye: eight tables of Statistics Canada (deaths by cause, population, manufacturing, vehicles, cattle, crime, graduates; the last 60,000 rows of each). Proved totals in six, all right; nothing found in manufacturing, only the name in vehicles, where the parts add up to 174% of the total. 147 files from the portals of California, Virginia, the United Kingdom and Canada, 109 with amounts and a key: right finds in three files (deaths and cases by state, sex and age; transit spending), false finds in one (school and district numbers read as amounts). That one was mended after the run, by the names of the columns, and nothing else in the results changed.
- Checked by a second session on other sources. Statistics Norway, OECD and World Bank tables: every proved total was one, and the sums without them matched a count by hand. 80 random Socrata files: right finds in ten, false ones in four (a permit number and its longer twin, a map coordinate, a procedure code summed as an amount, a clinic called All Saints). Mended by rules, not only by names: pairs of a code and one longer code need a real tree of codes beside them, a column with one value per level is no amount, a miss counts against a find, a name counts only where it stands in half of the places. Four fresh draws followed, each used once: 0 false files of 66; 2 of 80 (round prices, time stamps); 2 of 75 (a month loaded twice, a clinic called Total Spine); and after the mends for those, 0 of 76 with right finds in ten. The 92 finds in the first held-out set stayed the same.
- Named totals that stay unproved in the portal files are nearly all rates and percentages, which do not add up.
- Not tested: tables with three or more overlapping splits, and files over 100,000 rows of real data (a made one of that size takes under a second).
- Track: practice
- Sources: the book; https://data.ca.gov, https://data.chhs.ca.gov, https://data.virginia.gov, https://www.data.gov.uk, https://open.canada.ca, https://ec.europa.eu/eurostat, https://www150.statcan.gc.ca, fetched 2026-12-30
- Magnitude: minor
- Applied: C-20261230-4

### R-20261230-3 · 2026-12-30 · Is this month unusual: control charts against the misses of a forecast
<!-- harvestwright: book wiley-visualizing-health-and-healthcare-data tier - 2026-12-30 -->
- Summary: Rowell, Betzendahl and Brown, Visualizing Health and Healthcare Data (2020), ch. 6, give the control chart (limits at three sigma) as the tool that separates ordinary variation from a special cause. The question is right; the raw chart is not, on series with a season or a trend. 514 monthly public series (Australian prescriptions, births, retail and livestock, crimes in New South Wales), 8 months each, judged from earlier months only: the individuals chart (2.66 times the mean moving range, 24 months) called 2 to 20% of untouched months unusual, mean plus or minus three standard deviations 0 to 6%. The rank of a seasonal forecast's miss among its past misses called 3 to 4%. Of planted changes of 30% (births left out, where every rule finds them) the three standard deviations found 7 to 44%, the rank 26 to 92%.
- Choices made on those series and on 44 from FRED: the root of the values instead of logs or raw values, and the forecast with the smallest misses so far out of three.
- Held out, run once with the frozen script: weekly deaths in the United States by state and cause (CDC, 307 series, 1,660 periods) and motor collisions in New York by borough (12 series, 72 periods). Untouched periods called unusual: 3.7% and 0% (chart 10.7% and 11.1%, three standard deviations 1.6% and 0%). Raised or cut by 30% and found: 56 and 63%, 40 and 51% (chart 48 and 52%, 50 and 72%; three standard deviations 39 and 40%, 22 and 28%).
- Checked by a second session on 273 other series, 2,183 periods, through the command line: daily downloads (npm) and page views (Wikipedia), exchange rates on working days (ECB), and from Eurostat hotel nights, consumer confidence, unemployment, output by quarter, population by year and deaths by week. Untouched periods called: 4.2%, from 2.5% (downloads) to 5.5% (page views), where 3.3% would be by chance. Raised by 30% and found: 19% (confidence, which swings around zero) to 100% (exchange rates); three standard deviations found fewer on every source but the exchange rates, where both found all.
- Not tested: changes that build up slowly, and which of the called periods had a real cause.
- Track: practice
- Sources: the book; https://github.com/vincentarelbundock/Rdatasets, https://fred.stlouisfed.org, https://data.cdc.gov/d/muzy-jte6, https://data.cityofnewyork.us/d/h9gi-nx95, https://api.npmjs.org, https://wikimedia.org/api/rest_v1, https://www.ecb.europa.eu/stats/eurofxref, https://ec.europa.eu/eurostat, fetched 2026-12-30
- Magnitude: minor
- Applied: C-20261230-3

### R-20261230-2 · 2026-12-30 · Cut short or deleted: the place of the missing rows
<!-- harvestwright: book data-engineering-design-patterns-recipes-for - 2026-12-30 -->
- Konieczny, Data Engineering Design Patterns (ch. 2, 4, 9, 10): compare the size of each load with an earlier one and a tolerance (his example: half), hold it against the last accepted load and not the last one, and expect no deletes from a merge.
- Tested on 13 public registers out of their git histories, whole pairs of versions and pairs cut on purpose. Where the missing rows sit tells more than their number: neighbouring versions differ by scattered rows, and a cut leaves a solid stretch. Three registers fetched after the rule was final: 2 of 163 whole pairs marked (groups that really went), 157 of 157 cut by 5% noticed, 156 of 163 with a lost page; the limit of 20% of the keys, which `versions add` had, noticed 0 of either. The book's half noticed none of the cut neighbours.
- One held-out register broke the first form of the rule: 38 airport codes at the end of the alphabet had been renamed while 6,300 went elsewhere, and 128 of 300 distant pairs were marked. The stretch at the end now has to be a twentieth of all that is missing; 5 of the 300 are still marked. That register then counts as used, so three new ones were fetched.
- Weak: in a table fed by many pulls, for a list sorted by no column, 11 of 38 cut by 5% were noticed.
- Two of the 13 published a file without rows once (cisagov/dotgov-data 2024-03-06, ourairports navaids 2025-01-31).
- Track: practice
- Sources: the book; the git histories of datasets/s-and-p-500-companies, datasets/country-codes, cisagov/kev-data, cisagov/dotgov-data, iptv-org/database, rreichel3/US-Stock-Symbols, davidmegginson/ourairports-data, MobilityData/gbfs, dr5hn/countries-states-cities-database and GSA/federal-website-index on GitHub, read 2026-12-30
- Magnitude: minor
- Applied: C-20261230-2

### R-20261230-1 · 2026-12-30 · DuckDB's guesses about a CSV file, and the call that reads it whole
<!-- harvestwright: book duckdb-in-action-mark-needham - 2026-12-30 -->
- Needham, Hunger and Simons, DuckDB in Action (ch. 3.5, 5.2), and Aubury and Letcher, Getting Started with DuckDB (ch. 2, 6): let the reader detect the file, override single types, and skip rows that do not fit with `ignore_errors`.
- Tested on DuckDB 2.0.1 against Python's csv module. Of 530 different files from four open data portals the bare call read 454 right, refused 62 and silently gave other rows, columns or dates for 14. The call from `duck` was proven for 74 of the 76. Files not seen before: 44 of 46 on the first run of 279 files (one more fallback came from it), then 8 of 8 on 86 more. The 76 gave the same results on DuckDB 1.5.6.
- `ignore_errors=true` on 56 of the refused files: rows lost in 49, median 50% (tuning) and 27% (unseen), up to all of them. 53 of the 56 were only not UTF-8.
- Two claims of the books do not hold on 2.0.1: files with another column order are matched by name, not by position, and a relation has no `fetchone`.
- `USING SAMPLE 10%` works on whole blocks: 0 of 3,000 rows in 8 of 8 tries, 286 to 309 with `bernoulli`.
- Track: practice
- Sources: the books; https://data.ca.gov, https://data.virginia.gov, https://data.gov.uk, https://open.canada.ca, read 2026-12-30
- Magnitude: minor
- Applied: C-20261230-1

### R-20261229-1 · 2026-12-29 · A row per version, and events joined to the version of their date
<!-- harvestwright: book the-data-warehouse-toolkit-3rd-edition - 2026-12-29 -->
- Kimball and Ross, The Data Warehouse Toolkit, 3rd edition (ch. 2, 5, 9, 19, 20): overwriting changes the past as well, so a changed row gets a new row with its dates; a key that returns to earlier values gets a new row too; events that arrive late look for the version of their own day.
- Taken otherwise than in the book: the end day is excluded for days and times alike (the book lets days end the day before), no surrogate key, and a second column with today's value is replaced by the count of events that today's version describes differently.
- Built on 30 pulls of the public S&P 500 constituents (15,087 rows, 1,292 versions, 2023-04 to 2026-12), then run unchanged but for one repair on 9 monthly pulls of the OurAirports table (773,607 rows, 89,877 versions, 30 s). Each pull came back exactly on its date. Of 20,000 made events per table none differed from the newest pull before them or from DuckDB 2.0.1's ASOF JOIN. Joined to the newest pull instead, 1,777 of 16,465 had another industry and 49 of 16,601 another type.
- The repair: two airports differed at first, because the shared number rule read the code 1E5 as 100000. Keys of `versions` are compared as text now. `diff`, `upsert`, `join` and others still use the number rule for keys (0E1 and 0E2 count as one key); that is owed.
- Against 143 and 49 denser pulls all wrong values (60 and 4) were in events between two pulls that differ (1,057 and 61), and none outside.
- Book rule, unverified: a reason per change; hashes instead of comparing columns.
- Track: practice
- Sources: the book; https://github.com/datasets/s-and-p-500-companies, https://github.com/davidmegginson/ourairports-data, read 2026-12-29
- Magnitude: medium
- Applied: C-20261229-1

### R-20261225-3 · 2026-12-25 · Who belongs on a top list of estimates with a published error
<!-- harvestwright: 2610.15672 https://arxiv.org/abs/2610.15672 tier - 2026-12-25 -->
- Two papers count how often a label drawn from census estimates (gentrifying tract, ranked place) hangs on the margin of error (arXiv:2610.15672 and OpenAlex W7221723494). The repair is old: normal shrinkage of every estimate by its own error, then the chance to lie above the cut.
- Chosen on 11 county health measures (County Health Rankings 2015 against 2022, windows that do not overlap), batting averages against the next season (five years) and price per square foot by neighbourhood against sales held back (seven cities). On simulated lists of 20 to 3,000 rows the mean chance of the listed rows was within 6 points of the true share.
- Fixed, then scored on 17 lists nobody had read: 11 other county measures and tract income and home value of Georgia, North Carolina and Tennessee (2015-19 against 2020-24). Listed rows at 50% or more against those under it, share on the later list: highest third 76 and 47%, lowest third 76 and 43%, highest tenth 69 and 34%, lowest tenth 64 and 38%. Mean chance against later share: 87 and 78, 86 and 75, 81 and 67, 77 and 60%.
- Not taken: a mean that follows the size of the error. It mended the lists of rare events where small counties really are higher (child mortality, highest tenth: 61 against 30% instead of 42 against 47%), and on the held-out lists its Brier score was 0.7% worse, so the bar was missed. The command warns instead, from a rank correlation of 0.4 between value and error: in the lists where rows under 50% stayed as often as the others it was 0.41 to 0.80. Most lists above 0.4 were fine all the same.
- Picking the same number of rows by chance or by the shrunk value instead of the estimate gave no better list (0 points at a third, 3 worse at a tenth).
- Checked again by a second session. Tracts of Virginia and Colorado (income, rent and home value, 24 lists of 98 to 530 rows): highest tenth 81% of the rows at 50% or more on the later list against 56% of those under it, lowest tenth 73 and 39%, highest third 88 and 70%, lowest third 86 and 46%; mean chance 6 to 14 points above the later share. Made lists with a known truth (12, 60 and 500 rows; normal, skewed, heavy tails): each band of chances within 10 points of what was so. A list mixing two kinds: rows said at 80% were there in 64 to 66%.
- Track: methods
- Sources: https://arxiv.org/abs/2610.15672, https://www.countyhealthrankings.org (analytic data 2015 and 2022), American Community Survey 5-year tables 2019 and 2024, read 2026-12-25
- Magnitude: medium
- Applied: C-20261225-4

### R-20261225-1 · 2026-12-25 · Ranges from the neighbours' errors, and the order of a ranked list
<!-- harvestwright: 2610.10168 https://arxiv.org/abs/2610.10168 tier - 2026-12-24 -->
<!-- harvestwright: 2610.40340 https://arxiv.org/abs/2610.40340 tier - 2026-12-24 -->
- Ranges. Sen and Saha 2026 (arXiv:2610.10168) make conformal ranges for places by taking out of each calibration error what its neighbours' errors predict (kriging, one covariance for the map). Tried on sold homes, fit on the first 60%, calibrated on the next 20%, scored on the last 20%, 80% ranges, with a straight line without location and boosted trees with it. While choosing (King County, Miami, two Cook County townships, Philadelphia) the median error of the 30 nearest did as well as the kriging or better, and a width from their disagreement added a little.
- Fixed, then scored on Cook County 25 and 31, Cincinnati, Milwaukee and Richmond: the interval score fell in 7 of 10 cases, by 7.8% on average. The bar set before was 8. Both Cincinnati cases got worse, because 82 of its 1,101 calibration rows carry the price of one package sale; without them they gain too (20% and 0.4%). The rule stayed, a warning for such rows was added, and six more places were scored (Omaha, Columbus, Minneapolis, Pittsburgh, Cook County 24 and 37): lower in 11 of 12, 10.6% on average; worst twelfth of the town 12 points better covered, overall coverage 1 point up. Yearly means of EPA stations, 20 random splits: PM2.5 2022, 839 stations, score 6.17 without, 5.09 with 10 neighbours, 5.01 kriged; ozone 2023, 1,169 stations, 0.0155, 0.0104, 0.0099.
- `--lat --lon` alone (Gaussian weights) gave a home with too few calibration rows near it an endless range, in 14 of the 22 cases at least one.
- Order. Conformal ordering (arXiv:2610.40340) settles pairs of a ranked list by comparing calibration pairs, with the wrong share held over all settled pairs. On random lists that held (7.6 to 10.5% at 10%). On short lists of close homes it let through pairs that were near a coin flip. `order` asks it of each lead and draws the pairs from calibration rows in the list's range. Fixed on King County and Miami; on the five places of the first run, 60 lists of 20 each and two models, random lists had 47% of the pairs settled (18% for 80% ranges that do not overlap), 9.7% of them wrong, 17.5% in the closest tenth; top 20 of 400: 32% settled, 12.7% wrong, 22% in the closest tenth, 40% in the worst case; 20 from the middle: none. The real rank lay in the printed ranks for 86 and 88%.
- Track: methods
- Sources: https://arxiv.org/abs/2610.10168, https://arxiv.org/abs/2610.40340, https://datacatalog.cookcountyil.gov/d/wvhk-k5uv, https://aqs.epa.gov/aqsweb/airdata/download_files.html
- Magnitude: medium
- Applied: C-20261225-1, C-20261225-2

### R-20261225-2 · 2026-12-25 · A pretrained table model, a trend trees cannot carry, eigenvectors
- Summary: read in full: Location, location, location (https://zenodo.org/records/23474127, preprint) and Mass appraisal with Moran's eigenvectors (https://doi.org/10.3390/realestate3040019). Tried on eight places, 4,000 rows to fit and 700 later ones to score, median miss in percent, boosted trees / TabICLv2 / both with the trend of a straight-line fit taken out first: Miami 7.7, 7.1, 8.2, 7.1; King County 11.3, 9.8, 10.4, 9.9; Richmond 14.9, 12.0, 12.8, 11.0; Columbus 13.8, 13.3, 12.6, 11.7; Cook County 24 20.6, 17.3, 13.5, 11.3 and 25 16.7, 16.7, 14.2, 13.5; Philadelphia 28.1, 25.5, 26.9, 23.5; Minneapolis 13.6, 11.6, 12.9, 11.1. One run each, one seed, nothing tuned.
- Eigenvectors against `hedonic --area` on five places: worse in four, equal in one.
- Limits: homes only; the shares of fit and test differ from the paper's; TabPFN itself was not run (hosted, or weights without commercial use).
- Track: methods
- Sources: the two above, https://github.com/soda-inria/tabicl (BSD-3), https://huggingface.co/jingang/TabICL (BSD-3)
- Magnitude: minor
- Applied: C-20261225-3

### R-20261223-12 · 2026-12-23 · A slipped unit belongs to a source, not to a row
- Summary: a public price index of video models lists 796 prices from 37 shops. All 5 prices of one shop stood ten times too high (0.5 dollars a second for 0.05 on the maker's page). The index ranks savings against the dearest shop where one big shop has no price, so two of the five led its headline table of 15. LiteLLM's price map shows the same at a larger scale: 13 of 14 models of one host were about 100,000 times too high from September 2025 until after a user reported it in March 2026.
- Tried first: each value against the median of its own group. It found the 5 prices, but on LiteLLM's map of July 2025 none of its 14 hits was corrected later; 10 stood unchanged 17 months on. Shops do ask 3 to 12 times each other's price for single things. Judging each source over all the groups it shares names that host in all three states of the map with the fault, and nobody in two earlier states without it.
- Seen only after the rules were fixed: models.dev, 282 providers with a price, 240 of them with enough shared groups and not named as they are. With all prices of one provider multiplied, one provider at a time, it named that provider in 225 of 240 cases at 10, 236 at 0.1 and 239 at 0.001, 1/60, 60 and 1000. No honest provider was named alone; one was named beside its only partner. The misses at 10 are cheap providers that land near the others. Unchanged, the file gives two names: one provider at a steady 0.14 of the others, which is the dollar price over the yuan rate, and one at 0.03. Neither was settled.
- Track: subject
- Sources: https://github.com/synvia-corp/Awesome-AI-Video-Models at 1204dff (data CC BY 4.0); https://github.com/BerriAI/litellm/issues/23503; https://models.dev/api.json, read 2026-12-23
- Magnitude: minor
- Applied: C-20261223-16

### R-20261223-9 · 2026-12-23 · Different spellings of one name: which pairs to show a person
<!-- harvestwright: ishandutta2007-vishnu https://github.com/ishandutta2007/Vishnu tier - 2026-12-23 -->
- Summary: Vishnu, an entity graph app, compares every two names of a type with Python's `SequenceMatcher`, groups those at 0.80 or closer, and lets the user merge two records; the merge keeps one value where the two disagree and does not say so. Tried on public files with known answers, against letter runs of four weighted by how rare they are in the column (tf-idf cosine, 0.60). Pairs that follow from closer ones are left out on both sides, as nobody has to read them.
- Joins found of those needed once spellings that differ only by case or spaces count as one, with the pairs to read in brackets, `SequenceMatcher` 0.80 first: preschool site names 371 (945) and 744 (1,211) of 986; product titles 128 (936) and 588 (1,095) of 1,071; restaurant names 6 (37) and 24 (78) of 30; the same with addresses 30 (71) and 60 (65) of 64. About equal: company names on patents 831 (840) and 829 (847) of 887; made-up persons with typos and addresses 379 (379) and 384 (385) of 440. The last two files were looked at only after every setting was fixed: paper titles 73 (82) and 82 (122) of 87, film and person names 26 (122) and 23 (165) of 34, so there plain string similarity did better.
- By that count `normalize` alone starts from none. Counting every raw spelling it does much of the work: of 437 joins in the paper titles it makes 350, and `near` with its pairs confirmed brings that to 432; for film and person names 5 and then 28 of 39.
- A file made afterwards by someone who had not built it, 200 invented organisations: 187 of 225 joins, 99 of the 286 listed pairs wrong; at 0.70, 138 joins and 47 wrong.
- Short lists need a lower bar, because no letter run is rare among a few names. With the spellings of 10 things drawn at random from five of the files, 0.60 finds 81% of the joins and 0.30 finds 97%, 3% of its pairs wrong; with 100 things 0.30 finds 98% and 13% are wrong.
- Leaving out pairs that follow from others matters more than the measure: 14,204 pairs of company names shrink to 847 with the same 829 joins. In a file with false pairs it costs a few: 744 joins instead of 792 for the preschool sites, with 1,211 pairs to read instead of 3,169.
- Tried and dropped: squared rarity weights (better on site names, but one company with 255 spellings makes its own name common, and 82 joins were lost); a lower score when the numbers in two names differ (no gain); the mean with `SequenceMatcher` (more joins where only typos differ, fewer for site names and products).
- Track: subject
- Sources: https://github.com/ishandutta2007/Vishnu (commit 63a6ae2, MIT); test files from https://github.com/dedupeio/dedupe, https://github.com/dedupeio/dedupe-examples, https://github.com/J535D165/recordlinkage and https://github.com/AI-team-UoA/pyJedAI, all read 2026-12-23
- Magnitude: minor
- Applied: C-20261223-12

### R-20261223-1 · 2026-12-23 · A long SKILL.md is cut or costly in some agents
- Summary: Google's docs for Antigravity say that a preloaded SKILL.md body is cut at 24,000 bytes and that one file read returns at most 800 lines or 46,080 bytes. Every agent loads the file whole when the skill is used. At 45,413 bytes this one lost its second half in the first case and cost about 11,000 tokens in the others, for notes on 35 commands of which a task needs one or two. Read from the docs, not run.
- Track: practice
- Sources: https://antigravity.google/docs/skills/ (read 2026-12-22)
- Magnitude: minor
- Applied: C-20261223-1

### R-20261222-9 · 2026-12-22 · Rows that come in late: how much of a period is in
- Summary: Late rows are normal in every feed. Reports that take the arrival time for the event time come out wrong, and a cutoff has to be chosen (Reis and Housley 2022, ch. 7). Streaming engines call it a watermark, a guess at how complete the input is (Akidau et al. 2015). Two other fields have worked on it for longer. Insurers carry claims from one age to the next with the growth of earlier years, the chain ladder (Mack 1993). Epidemiologists add the AIDS cases not reported yet, with delay rates taken backwards in time (Kalbfleisch and Lawless 1989; Lawless 1994).
- Tried as replays that see only what had come in by then, on San Francisco police reports (1,093,117, incident against report day, 2018 to 2026) and OpenAlex articles (publication against creation day, 11 months). Ten days after a month ended, daily delay rates pooled over all events missed by 0.6% at the median in San Francisco and medians of the monthly growth by 0.5%. On OpenAlex the pooled rates missed by 9 to 13% and the medians by 2 to 3%: January holds the papers dated only to the year, and those come in all year long.
- Six months of history beat 12 and 24, because delays drift. Steps that double beat steps of one period when the period is a day: a median over hundreds of small steps loses the slow tail (6% too low on average).
- The arrivals of one load (83 million works on 2025-10-09) say nothing about delay, and a last day cut short makes the newest day look empty. Both are taken out by rule: a fifth of all rows on one day; under half the usual day.
- Track: subject
- Sources: Reis and Housley, Fundamentals of Data Engineering, 2022, ch. 5, 7 and 8; Mack 1993, https://doi.org/10.2143/AST.23.2.2005092; Kalbfleisch and Lawless 1989, https://doi.org/10.1080/01621459.1989.10478780; Lawless 1994, https://doi.org/10.2307/3315826.n1; Akidau et al. 2015, https://doi.org/10.14778/2824032.2824076; https://data.sf.gov/resource/wg3w-h783, https://data.cityofnewyork.us/resource/bnx9-e6tj, both read 2026-12-22
- Magnitude: minor
- Applied: C-20261222-6

### R-20261222-3 · 2026-12-22 · Prediction intervals that hold in every segment and in a moving market
<!-- harvestwright: ssrn-7460013 https://doi.org/10.2139/ssrn.7460013 tier - 2026-12-22 -->
- Summary: Vochozka and Vrbka 2026 (preprint, not peer reviewed; read from the open replication deposit, SSRN itself refuses scripts) tested 16 calibration schemes on 8.8 million English and Welsh sales, 2013-26, nominal 90%, gradient boosting. One width from the year before covered 86.5%, and only 27% of the band x region x type groups fell within 2 points of target. The latest 50,000 published sales with a two-month lag gave 88.9% and 72%; per-group widths with feedback on realized coverage gave 89.7% and 91%, with the second-best interval score (1.043 against 1.066 for the fixed width; spatial weighting had 1.023 but covered 86.5%). Assuming sales are known at once overstates coverage by 0.6 points.
- Rerun here on public sales with an old assessment as the prediction, target 90%, every run with `--relative` (a plain plus-or-minus band gives other figures). Connecticut 2020-24 (used to choose the defaults): fixed width 53.3%, per group 52.2%, per group and monthly 86.5%, with feedback 89.4%. Cook County IL 2021-24 (held out): 85.7%, 80.9%, 88.2%, 89.2%; largest gap of a price fifth 26.3, 11.7, 2.2, 1.4 points.
- Limits: no finite-sample guarantee once rows drift, coverage is checked, not promised; the first months after a shock stay under target (worst month 73% in Cook County).
- Track: methods
- Sources: https://doi.org/10.2139/ssrn.7460013, https://doi.org/10.5281/zenodo.24050102 (CC-BY-4.0), https://data.ct.gov/d/5mzw-sjtu, https://datacatalog.cookcountyil.gov/d/wvhk-k5uv, https://datacatalog.cookcountyil.gov/d/uzyt-m557
- Magnitude: medium
- Applied: C-20261222-9

### R-20261216-1 · 2026-12-16 · Practice: expected answers as code, factoid scoring
- harvestwright: 2609.16487 https://arxiv.org/abs/2609.16487 tier - 2026-12-16
- Summary: Ground truth as code (arXiv:2609.16487, read 2026-12-16; harvest paper 2609.16487). Expected answers stored as functions run against live data, then an LLM judge compares atomic facts (precision, recall). Judge agreement with experts (MCC, 53 cases): 0.427 with code as reference, 0.331 with a written reference, -0.379 with none. One skill, same model as judge, no interval. Factoid scoring needs an LLM extractor, so datawright keeps it as a note; evergreen built `claims --run` from it.
- Track: practice
- Sources: https://arxiv.org/abs/2609.16487

### R-20261205-2 · 2026-12-05 · Four books: business evaluation, ML practice, interpretability, harms
Notes in technique-harvest ai-docs/books (data-science-for-business-foster-provost, hands-on-machine-learning-with-scikit, interpretable-ai-building-explainable-machine-learning, weapons-of-math-destruction-cathy-o). Adopted: majority-class baseline, lift and profit curves, cut-off from a cost-benefit matrix and the deployment class rate (Provost and Fawcett ch. 7-8); stratified, stable test split set aside before exploring and an interval on test error (Geron ch. 2); drift and leakage checks, proxies for protected groups (Thampi ch. 1, 8); selective labels and feedback loops (O'Neil, introduction and ch. 1). PSI 0.1/0.2 bands are an industry convention with no test behind them; the double-count warning is a simple check (FN with TP, TN with FP), not proof. Held-out fixture (capped column, drifted column, new category, scored file with a known best cut-off, snapshot pair with rows added): 0.7.0 catches 1/5 (new category, via range), 0.8.0 catches 5/5. Tests 29 to 35.

### R-20261205-1 · 2026-12-05 · Four books: experiments, practical statistics, feature engineering, cleaning
Notes in technique-harvest ai-docs/books (kohavi-online-experiments, bruce-practical-statistics, kuhn-feature-engineering, walker-data-cleaning-cookbook). Adopted: sample ratio check before any group comparison and "inconclusive, not no effect" (Kohavi ch. 3, 17, 21); permutation test and bootstrap interval as the small-data default (Bruce ch. 2-3); near-zero-variance ratio (Kuhn ch. 5); placeholder, numeric-as-text and spelling checks, IQR outliers labelled as prompts (Walker ch. 4, 6, 7). Kohavi's thresholds assume very large groups; on small files the permutation p is the one to read. Book rules unverified beyond the held-out fixture test.

### R-20261204-3 · 2026-12-04 · dlt and pandera as heavier options; schema check adopted
- Summary: harvestwright notes ap-dlt (verdict note: dlt is the pipeline library to call; three gaps recorded in Current understanding) and ap-pandera (adopt-partly: infer draft schema, hand-edit, validate later pulls lazily, built as dw.py check in stdlib; pandera needs pandas+numpy+pydantic, ~60 MB). Sources: https://github.com/dlt-hub/dlt, https://github.com/unionai-oss/pandera (docs and READMEs; no code read).
- Track: tooling, practice

### R-20261204-2 · 2026-12-04 · Versions from primary sources
- Summary: PyPI JSON API: duckdb 2.0.1 (2026-11-20), polars 2.2.0 (2026-11-24), deltalake 1.7.0 (2026-11-23; the mirror's 1.6.6 was stale). Release notes read for polars 2.0 and 2.2 and deltalake 1.7.0; breaking changes recorded in Current understanding. Advice in SKILL.md unchanged: streaming by default in polars strengthens the lazy-first route, and delta-rs merge got cheaper.
- Track: subject, tooling
- Sources: https://pypi.org/pypi/duckdb/json · https://pypi.org/pypi/polars/json · https://pypi.org/pypi/deltalake/json · https://github.com/pola-rs/polars/releases/tag/py-2.2.0 · https://github.com/pola-rs/polars/releases/tag/py-2.0.0 · https://github.com/delta-io/delta-rs/releases/tag/python-v1.7.0
- Magnitude: minor (version facts; no step changes)

### R-20261204-1 · 2026-12-04 · Creation pass (short)
- Summary: Versions of the light stack, as in Current understanding. Short pass by request: subject track only (3 searches, 0 fetches); tooling, practice and testing tracks owed at the first refresh. Seed lessons came from a harvest of github.com/ssp-data/practical-data-engineering and parcelwright scan work, written fresh, no code taken.
- Track: subject
- Sources: https://duckdb.org/2026/11/20/announcing-duckdb-201 · https://duckdb.org/2026/10/21/announcing-duckdb-200 · https://pepy.tech/projects/polars · https://www.piwheels.org/project/deltalake
- Magnitude: n/a (creation)

### R-20261218-1 · 2026-12-18 · Tradeoffs are Domain Dependent: Improving Accuracy and Fairness in Property Tax Assessments
- Summary: Using 26 million sales covering 95% of US counties, assessment accuracy and fairness (regressivity) are strongly correlated; adding property features almost always improves both, and adding public Census data would improve both relative to status quo assessments. For datawright: when fitting assessor-style AVMs, add tract-level Census covariates and report COD/PRD/PRB with accuracy, since better accuracy usually reduces regressivity here.
- Track: subject
- Sources: https://doi.org/10.1145/3805689.3812318
- Magnitude: minor
- Applied: none (note from the institutions backfill, technique-harvest candidates/inst-2026-backfill-b1-keepers.json)

### R-20261218-2 · 2026-12-18 · Hidden Errors in Big Data: The Case of Property Records
- Summary: Auditing two brokered property datasets against Cook County ground truth: 1-2% of matched sale prices differ by more than 5%, coverage errors reach 12-15% of transactions, and brokers usually repeat the same errors, so cross-checking two brokers does not catch them; the errors bias regressivity estimates. For datawright: validate vendor property records against county recorder/assessor data, not against a second vendor, before running ratio studies.
- Track: subject
- Sources: https://doi.org/10.1609/aies.v9i4.43314
- Magnitude: minor
- Applied: none (note from the institutions backfill, technique-harvest candidates/inst-2026-backfill-b1-keepers.json)

### R-20261219-1 · 2026-12-19 · Graph-Laplacian modeling of spatiotemporal effects for house price estimation
- Summary: Spatiotemporal random effects encoded as a parameter-free graph Laplacian over space and time, used as a ridge penalty or Bayesian prior; a spectral decomposition keeps it cheap. For datawright: a candidate location-and-time term for the hedonic model when residuals still carry location.
- Track: subject
- Sources: https://doi.org/10.1111/1540-6229.70062
- Magnitude: minor
- Applied: none (note from the institutions backfill, technique-harvest candidates/inst-2026-backfill-b2-keepers.json)

### R-20261222-1 · 2026-12-22 · Random error against lag in a price index, and what a repeat-sales change is worth
- Summary: Two different faults sit in property indexes (ch. 25, p. 661-682). Random error from few sales makes neighbouring changes undo each other. Lag from old valuations makes them move together. Each hides the other, and undoing the lag magnifies the error. With the sales at hand the regression gives the error of every change directly. With only the finished index, a negative lag-1 autocovariance gives it: the square root of its size is the error of one level, and a least value, since momentum hides part.
- Checked on known truth (40 quarters, 150 to 5,000 homes): the regression errors held the true change within two errors 94 to 96% of the time. The lag-1 figure agreed without momentum (5.45 against 5.36%) and failed with it (0.15 against 1.50%). So `repeat` uses the first and only `unsmooth` the second.
- Checked on real data: Cook County IL sales, four townships, halves of 400 to 4,000 homes: the halves disagreed by 0.96 to 1.37 times the printed error, so take the printed error as a least value. FHFA quarterly indexes, 410 metros in three periods: the lag-1 figure ranks them like the errors FHFA publishes (rank correlation 0.78 to 0.85); Manhattan KS, 2015 to 2025: 2.7% against 2.9% published.
- Weights: a floor of a tenth of the mean squared residual was as good as or better than the old weights in five simulated markets where long gaps are noisier, and never worse than no weights in four townships. Dropping pairs under 12 months apart made the halves disagree more in most cases.
- Track: subject
- Sources: Geltner, Miller, Clayton and Eichholtz, Commercial Real Estate Analysis and Investments, 2nd ed., 2007; https://datacatalog.cookcountyil.gov/resource/wvhk-k5uv (Assessor parcel sales); https://www.fhfa.gov/hpi/download/monthly/hpi_master.csv (both read 2026-12-22)
- Magnitude: minor
- Applied: C-20261222-2

### R-20261222-2 · 2026-12-22 · Taking the area out of a price model's errors
- Summary: Look at a price model's errors by neighbourhood and against the nearest homes' errors before trusting them (ch. 11, p. 288-293). One distance column rarely removes the pattern (p. 294-297). Three remedies: a column per neighbourhood (p. 298-303), the neighbours' average attributes in the fit, which least squares can handle (p. 308-314), and a model of the error itself, needed because the usual intervals are wrong when errors are related in space (p. 315-318). The gap between a home's error and its neighbours' errors grows with the number of neighbours and levels off near 20 (p. 321-323).
- Checked on real sales (Cook County IL, single homes, ordinary and other deeds): neighbours' attributes alone, neighbours' errors alone and both, in six windows of two townships. Rank correlation of the pricing error with the gain at the next sale: 0.32 today, 0.33 errors only, 0.38 attributes only, 0.43 both, 0.43 with the assessor's codes. Sixteen neighbours did as well as 24 and better than 8. Of 40 random draws of one year's sales the step won 38 with 500 homes, 37 with 300, 34 with 150, 28 with 100 and 21 with 60. The last is a coin toss, hence the floor of 6 K rows.
- Tried and left out: the mean instead of the median of the neighbours' errors, distance weights, taking off only a share of the area error, averages of the category columns. None gained more than the spread between windows.
- Replaces the earlier advice to fit a second stage on the residuals by hand (Fahrländer 2005, a smooth surface over coordinates; El Maalouf and Ajami 2026, ridge first and spatial learning on the residuals). Both remain options where the sales are too few for neighbours.
- Track: subject
- Sources: Rey, Arribas-Bel and Wolf, Geographic Data Science with Python, 2023, ch. 7, 11 and 12; https://datacatalog.cookcountyil.gov/resource/wvhk-k5uv (sales), https://datacatalog.cookcountyil.gov/resource/x54s-btds (building facts), https://datacatalog.cookcountyil.gov/resource/pabr-t5kh (coordinates and codes), all read 2026-12-22
- Magnitude: minor
- Applied: C-20261222-3

### R-20261222-4 · 2026-12-22 · Whether a count changed at a date
<!-- harvestwright: 2502.03012 https://arxiv.org/abs/2502.03012 tier - 2026-12-22 -->
- Summary: Hahn, Omerovic and Waltl (arXiv 2502.03012; Journal of Housing Economics 2026, doi 10.1016/j.jhe.2026.102166; the arXiv version was read) sort a shock by three questions: prices or quantities, at once or gradual, sellers or buyers first. The answer picks the data. Austrian deeds fell to 0.73 of their level after a lending rule and listings only to 0.91. Their count model is negative binomial with a yearly wave; announcement and enactment are separate periods; the count index is this quarter over the same quarter a year before. Deeds had been falling before the rule was announced, which the single before-and-after figure hides.
- What we did not take: the model's own standard errors treat weeks as independent. On synthetic counts whose errors carry over (300 runs per case, no change planted) a season-and-trend count regression with overdispersion flagged 3 to 35%, and on Connecticut deeds 23 to 79% of the pretend dates of 2012 to 2019. An AR(1) correction left 10 to 57%. So `shift` uses their year-on-year ratio and takes the yardstick from the file: the same ratio at every earlier date.
- Checked with every month as a pretend event, windows of 3, 6 and 12 months. Months flagged with nothing planted, `compare` on the 24 months before against `shift`: Cook County IL deeds 28 to 38% against 0 to 15%; Chicago crime reports 26 to 55% against 17 to 25%; Connecticut deeds (used while choosing the method) 28 to 43% against 0 to 1%. With a planted 30% drop `shift` caught 63 to 66%, 97 to 100% and 26 to 44%. The floor of 8 windows of history comes from synthetic runs, where 5 windows gave 11 to 15% false alarms and 9 windows 5 to 13%.
- Track: subject
- Sources: https://arxiv.org/abs/2502.03012; https://data.ct.gov/d/5mzw-sjtu, https://datacatalog.cookcountyil.gov/resource/wvhk-k5uv and https://data.cityofchicago.org/d/ijzp-q8t2 (monthly counts, read 2026-12-22)
- Magnitude: minor
- Applied: C-20261222-12

### R-20261222-5 · 2026-12-22 · A city price index from its areas, weighted by what stands there
- Summary: A pooled repeat-sales index weighs each area by its sales, so it drifts from the market it is meant to stand for whenever areas gain at different rates and trade at different rates; both must hold. Remedy: an index per area, then a weighted mean of the areas' changes with weights chosen for the question (homes, value, loans, people). For thin areas, at each step an area with fewer than 40 pairs touching either period joins the nearest one by centre until the group has enough, and its index uses all of the group's sales. The authors tried 25 and 100 with like results.
- Checked on real sales, yearly, single homes, after the paper's three filters. Tuning, Connecticut 2007 to 2025, 169 towns weighted by homes: median error on held-out homes 0.0921 pooled, 0.0931 by area (no gain: towns moved together); after removing four in five homes in the slower half of towns the pooled index moved by 0.0103 on average, the total by size by 0.0034. Held out, Cook County IL 2007 to 2025, 846 neighbourhoods: 0.1767 against 0.1466, and 0.0254 against 0.0070.
- Limits: a thin area far from any like it still joins its nearest, and the printed error does not cover that. In a made-up city where a whole side had 25 sales a year, that side joined the other and the total read 0.62 where the truth was 0.35 in logs; `--min-half 10` put it right. Joining neighbours is the smaller part of the gain: an own index for areas with 200 pairs or more, and the market's for the rest, gave about three quarters of it. The printed errors treat a home's pairs as independent, so with homes sold many times they covered the truth about 92% of the time instead of 95%, in the pooled index as well.
- Track: subject
- Sources: Contat and Larson, A flexible method of housing price index construction using repeat-sales aggregates, Real Estate Economics 2024, doi 10.1111/1540-6229.12474, read as FHFA Working Paper 21-01 (https://www.fhfa.gov/research/papers/wp2101); https://data.ct.gov/resource/5mzw-sjtu and 3udy-56vi; https://datacatalog.cookcountyil.gov/resource/wvhk-k5uv and nj4t-kc8j, all read 2026-12-22
- Magnitude: minor
- Applied: C-20261222-7

### R-20261222-6 · 2026-12-22 · A price index from sales and one assessment roll
- Summary: The sale price appraisal ratio method divides each sale price by the home's assessed value from one roll and follows the typical ratio over time. It uses single sales, which a repeat-sales index throws away, and is not revised when later sales arrive. In the Netherlands it moved less from month to month than the repeat-sales index and showed less upward bias. It cannot see renovations, and it is only as good as the roll (de Haan and others 2009, sections 10 and 11; the Eurostat handbook, 7.29 to 7.34). Clapp and Giaccotto 1992 compared assessed values with repeat sales; that paper is closed and was not read, only what later work says of it.
- Ours differs: the median log ratio instead of the mean, because deeds hold wild prices, and an area's gap to the market shrinks by n / (n + 10).
- Checked on public deeds, yearly, a fifth of the homes left out, median error of their log price change. Cook County IL 2010-25, 275 neighbourhoods, 2019 roll (used to choose the shrinkage; 5, 10 and 20 were within 0.002): `repeat` 0.174, `spar --by` 0.127. Philadelphia 2010-25, 321 tracts, 7,011 pairs, 2019 roll (held out, run once): `repeat` 0.193, `spar` 0.177, `spar --by` 0.152. With one home in ten: 0.196, 0.175, 0.170. With only the last sale of each home: median price by area 0.193, `spar --by` 0.158. The 2024 roll gave the same picture in both. Closer rivals on the same Philadelphia homes: median price of the market 0.178, median price by area 0.178, `repeat --by` 0.167. A second split by an independent check: `spar --by` 0.150, area median 0.171, `spar` 0.177, market median 0.180, `repeat` 0.197; so without `--by` it only equals the market's median price.
- Those numbers rest on cleaned sales: homes with a resale within 12 months, a move over 30% a year, or a ratio outside 0.25x to 10x were dropped. Without that filter, in fitting and scoring, the errors were `spar --by` 0.336, `spar` 0.350, `repeat` 0.414.
- The standard error held the true change 93 to 96% of the time on made-up sales with one in ten wild and 12 or more sales a period. In the independent check it held 76 to 82% with 3 sales a period and 86 to 91% with 5, and 85% when the mix of areas sold shifted under a roll uneven between areas. It covers the luck of which homes sold, not a bad roll.
- Values copied from the prices are caught from 5 sales in all; copied with 5% noise they are not, and the index then stays flat (true rise 44%, shown 1%). Honest prices and values both rounded to 25,000 can set the warning off.
- Not built: joining rolls of different years into one index.
- Track: subject
- Sources: https://doi.org/10.1007/BF00174805 ; https://doi.org/10.3233/JEM-2009-0317 (open copy at repository.tudelft.nl); Handbook on Residential Property Prices Indices, Eurostat 2013, ch. 7; https://datacatalog.cookcountyil.gov/resource/wvhk-k5uv and uzyt-m557 ; https://phl.carto.com (rtt_summary, assessments, opa_properties_public), all read 2026-12-22
- Magnitude: minor
- Applied: C-20261222-8

### R-20261222-7 · 2026-12-22 · The level a group median or a model is taken at is a choice to test
- Summary: Four kinds of price model were trained at several spatial levels on 1.2 million German homes. The level changed the accuracy, and by how much differed by method. The paper is closed and only its abstract was read, so its levels and figures are not repeated here.
- Tested with group medians on public sales, each home predicted from other homes; the average miss is exp of the mean absolute log error, minus 1. Tuning data: 9,675 one-family sales in New York City, price per square foot. The average miss was 36.3% with the borough, 30.4% with the neighborhood, 32.9% with the block and 32.8% with the finest group of 30 or more rows. Held-out data: 29,536 sales of single homes in Cook County IL, 2023, whole price: township 48.7%, neighborhood 36.5%, block 40.8%, finest group of 30 or more 40.7%.
- A blend in which a group of n rows weighs n/(n+k) was about as good as the best level on both (30.2% and 36.6%), but not clearly better, so `level` advises the plain level there. On made-up data with real differences between thin areas the blend missed by 5.6% less than the best level and was advised on 34 of 40 seeds. On pure noise the overall median was advised on 40 of 40.
- A one-standard-error rule alone fails here: with two groups of unequal size it advised the overall median though the group medians missed 16 times less, because the group that carries the gain also makes up its standard error. A broader level must now also miss at most 2% more than the best. On 60 random sets of two to four Cook townships the advised level was never more than 1.8% above the lowest miss.
- Limits: medians only, no size, date or other attribute; the standard error counts rows of one area together, not neighbouring areas.
- Track: subject
- Sources: https://doi.org/10.1080/09599916.2023.2206823 (abstract), https://data.cityofnewyork.us/resource/usep-8jbt (NYC rolling sales), https://datacatalog.cookcountyil.gov/resource/wvhk-k5uv (Cook County sales), all read 2026-12-22
- Magnitude: minor
- Applied: C-20261222-10

### R-20261222-8 · 2026-12-22 · Interpolated rows leak the next real value
- Summary: A set of 122 economics chart scripts fills between known years by straight line (one draws monthly values from seven known years per country) and extends series by a growth rate, then treats both like observations. Charted, that is a labelling fault; modelled, it is a leak, because a filled row is computed from the next known one.
- Checked on 200 Gaussian random walks of 240 steps, 1 row in 12 kept and the rest filled by straight line. Forecasting each step as the one before it explains -0.99 of the step variance on the walks and 0.84 on the filled copies. A random walk's steps cannot be forecast, so all of the gain is the fill.
- Track: subject
- Sources: https://github.com/ishandutta2007/economics_plots (MIT, commit 2dd8b606), read 2026-12-22
- Magnitude: minor
- Applied: C-20261222-11

### R-20261223-10 · 2026-12-23 · A ratio study's numbers are judged by their intervals
- Summary: Davis and Gold (2010, abstract read) worked out intervals for the median ratio and the coefficient of dispersion (COD) of a stratified sample, the COD one after Bonett and Seier (2006), and report good coverage. The IAAO standard of 2026 prints the Bonett-Seier steps for a plain sample (Appendix D.6) and says that a COD outside its range is an indicator, not proof; the same holds for the level. `ratio` had such an interval for the VEI alone and failed a group on the bare median, COD, PRB or PRD.
- Checked against the standard's own example of 54 sales: median 0.7867 to 0.9840, COD 21.878 to 28.618, plain PRB interval 0.0864 to 0.2878, all to the printed digit. All 50 rows of its two small-sample tables from 6 to 30 sales come out as printed. The old median interval was one rank off at one end.
- The COD differs in one thing. The steps assume an untrimmed sample, but `ratio` drops ratios beyond 1.5 IQR first, and what is left looks too even: on samples of 20 to 200 sales from Cook County IL neighbourhoods the 90% interval held the true COD 74 to 77% of the time and lay wholly above it 10 to 13% of the time instead of 5%. The width is now taken from all sales, the far ones moved in to 6 IQR: 85 to 88% and 6 to 7%; on held-out Philadelphia tracts 87 to 89% and 6 to 8%. Without that limit 2% of one-dollar deeds make the interval so wide that hardly anything is ever proven.
- PRB and PRD differ too. With the standard's plain regression error (as in its Table 10.2) the 90% interval of the PRB held 75 to 79% on Philadelphia tracts, a first-order one for the PRD 67 to 75%. Two causes, found on Cook County samples of 50 where the PRB held 82%: ratios spread differently for cheap and dear homes (a robust HC3 error gave 87%), and the trim's own fences move from sample to sample (with the neighbourhood's fences as well, 92%). So the error now comes from 100 redraws of the sales, each trimmed anew, as the standard allows for any statistic (section 7.5): Cook County PRB 89 to 98%, PRD 86 to 89%; held-out Philadelphia PRB 87 to 97%, PRD 86 to 88%. A jackknife and capped influence values were tried and held less for the PRD or were much wider for the PRB.
- The VEI keeps the standard's interval (Appendix E), which holds 61 to 81%. At 50 sales most of the shortfall is the measure, not the interval: the VEI of 50 sales compares halves, that of the whole tract quarters. Against the tract's VEI from halves it held 85% instead of 64%.
- Verdicts on samples of 10 to 200 sales from areas whose own numbers are known (sales of 2022 to 2024 against the 2024 roll). Tuning, 25 Cook County neighbourhoods: ranges wrongly called missed 12.1% before, 0.8% after. Held out, 51 Philadelphia tracts: 17.9% before, 1.3% after. Only 3 of those tracts keep all five ranges: of 300 samples from them 205 failed before (172 when the line for under 20 sales is not counted), 20 after.
- The price: of the ranges an area clearly misses, 41.3% are not proven at these sizes (18.1% before). They print as not settled, except 14.0% that show no sign at all, mostly the VEI, which needs 20 sales and is coarse under 50.
- Not taken: the paper's interval for a stratified sample (its formula is not in the abstract), and the standard's tolerance factor (D.8), which gave nearly the same verdicts.
- Track: subject
- Sources: https://doi.org/10.63642/1357-1419.1115 (abstract), https://www.iaao.org/wp-content/uploads/Standard_on_Ratio_Studies.pdf (2026, sections 7.5, 11.1 to 11.2, 13.6, Appendix D), https://datacatalog.cookcountyil.gov/resource/wvhk-k5uv (Cook County sales) and https://phl.carto.com (Philadelphia deeds and assessments), read 2026-12-23
- Magnitude: minor
- Applied: C-20261223-13
