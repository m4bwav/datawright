# Compare, join and store pulls

For a source that is pulled again and again: a county export, an API dump, a scrape, a folder of runs. `DW` is `python "<the skill's folder>/scripts/dw.py"`; `DW about NAME` prints one section of this page.

Contents: [diff](#diff) · [same](#same) · [tally](#tally) · [The same thing from several sources](#the-same-thing-from-several-sources) · [Rows filled in from a service](#rows-filled-in-from-a-service) · [peers](#peers) · [join](#join) · [upsert](#upsert) · [versions](#versions) · [index](#index) · [find](#find)

## diff

When a source is pulled repeatedly (a county export, an API dump, a scrape):

1. Keep every snapshot, dated in the file name (`parcels-2026-12-04.csv`). Never overwrite the previous one.
2. Pick the key and the fields that matter. Cosmetic columns (fetch time, row order, formatting) stay out of the fingerprint or every run shows false changes.
3. `DW diff OLD NEW --key COL [--fields a,b] [--move 0.10] [--json]`. It fingerprints key plus fields, anti-joins, and reports new, dropped, changed and unchanged rows plus per-field appeared, gone and changed counts. `--move 0.10` ignores numeric wiggles under 10 percent. Exit 1 means changes, 0 none, 2 input error.
4. Process only the new and changed rows downstream.
5. Prove it before relying on it: a rerun of the same snapshot must report zero changes (numbers like `101` and `101.0` compare equal), and a planted change in a copy must be found. Report both results.

Keys are text in every command: `007` is not `7`, `3E1` is not `30`, and only `101.0` counts as `101`. A zero lost in front (pandas and Excel read a ZIP code, a district code or a census id as a number) therefore leaves keys without a partner. `diff` and `join` then say how many have one that is the same number in another spelling. Put the zeros back in the file that lost them (`str(x).zfill(5)`), or read the column as text there. In fields that are no key, `007` and `7` still count as no change.

## cut-short

A pull that broke off reads like a mass deletion. `diff`, `index runs`, `versions add` and `upsert --delete` share one rule, and it looks at where the missing rows sit, because that tells more than how many there are. Deleted rows lie scattered over the file. A pull that broke off lacks its end, and a lost page is a block of neighbours. The rule speaks when at least 5 rows, 19 of 20 in that stretch, are gone at one end, and they are a twentieth of all that is missing; when 10 or more neighbours are gone and they are half of all that is missing; when more than 20% of the keys are gone; when the file has no rows; or when its last line stops before the last field.

- `diff` prints `cut short?` with the reason (`short` in the JSON). The exit code stays as it was.
- `versions add` and `upsert --delete` refuse the file and write nothing. `--max-drop 1` turns the check off, once you have looked.
- `index runs` marks the run. Each run is held against the last whole one, so the good run after a short one is not marked. Two short runs that agree with each other mean that the source itself got smaller.

A list that shows only its newest rows (the last 30 days, the top 500) loses its old end at every pull and is marked too. Rightly so: those rows were not deleted either. Do not use `--delete` on it.

Measured on neighbouring versions of 13 public registers out of their git histories (250 to 86,000 rows). Three of them were fetched after the rule was final: on their 163 whole pairs it spoke twice, both times about a whole group that really went (one firm's bike systems, the districts of Prague). It noticed all 157 copies cut by 5%, and 156 of 163 that lacked a page in the middle; a limit of 20% of the keys noticed none of either. On the ten others: 1 of 548 whole pairs, and 548 of 548 and 545 of 548 cut ones. Two of the 13 registers did publish a file with a header and no rows, on one day each. `diff` on 86,000 rows takes 5.5 seconds, 4.9 before.

Between pulls that lie years apart the 20% limit speaks often, and rightly asks: over half of a stock list was gone within six years.

`diff` on two files sees more than `upsert --delete` and `versions add`, whose table stands in the order of arrival. They look again in the order of each column by which the new file is sorted; a list sorted by none (bike systems, grouped by country) showed only 11 of 38 files cut by 5%. For such a list run `diff` on the two files first.

Not seen either: a cut of fewer than 5 rows, a cut in a source that gives its rows in another order each time, and in a table fed by many pulls a small cut inside a run of equal dates. The first pull has nothing to be held against: ask whether its row count is a round number (1,000, 5,000), the usual limit of an API.

## same

A query was made faster, tidied, or moved to another tool. Write what the old one and the new one give on the same input to two files, then `DW same OLD NEW --key COL [--tol 1e-6]`. The key names one row of the result: the group columns of a summary, the id of a list. Exit 0: every row and column agrees. Exit 1: it says where they part.

`diff` is for two pulls of a source, `same` for two ways to compute one thing. It takes `True` and `true`, a day and its midnight, and numbers a billionth apart for equal, because each tool writes them its own way and the last digits depend on the order of adding up. Whole numbers must match exactly, and so must text: `02139` and `2139` are two things here, `diff` calls them one. A key that NEW holds twice is a finding, while `diff` keeps the last row. When sums cancel out, what is left over is noise that no share of its own size covers: a step under a thousandth of `--tol` times the largest value of the column passes, and the output names the column and an example. In a table with units beside trillions, read that line.

Use the whole input. The first 100 rows showed 389 of the 424 slips below.

| What it prints | Usual cause |
|---|---|
| rows missing from NEW | an inner join where the old one kept rows without a partner; a blank group (pandas `groupby` drops it unless `dropna=False`, SQL and polars keep it) |
| rows only in NEW | a filter got lost |
| the same rows, but ranks, shares or running totals differ | the filter now runs before the window function instead of after it |
| counts differ, sums do not | `count(col)` leaves blanks out, `count(*)` does not |
| a mean differs where the column has blanks | sum divided by all rows |
| blank in NEW only | `CASE` without `ELSE`, or `a + b` with one of them blank |
| ranks differ at ties only | pandas gives tied values their average rank, SQL `rank()` the lowest |
| an average per week differs after a day without rows | 7 rows are not 7 days: SQL `RANGE BETWEEN INTERVAL 6 DAYS PRECEDING AND CURRENT ROW`, pandas `rolling("7D")`. On six lists of homes a sum over 7 rows was 4 to 60% too high in the middle case |
| NEW holds a key more than once | a join that finds several partners: run `join` |
| tiny gaps everywhere | 32-bit numbers or rounded output: `--tol 1e-6` |

Measured on 55 public tables (205 to 38,553 rows; home lists, road, land and health registers), each query once in pandas and once in DuckDB; 39 of the tables were drawn after the command was done. Of 424 rewrites with one of these slips that changed the result, the row count showed 141, the total of a number column 205, the first five rows 339, `same` all 424. On 339 right rewrites it raised no alarm; `diff` without `--move` raised 87, all from the last digits. The slips were chosen by us, so the 424 say what the command can see, not how often people make them.

Not seen: a mistake that both queries share, the order of the rows, and a slip that this input does not touch (a table without blanks hides the ones about blanks).

## tally

You made a table out of another one: orders into sales per month, counties into states. Or a source sent a new pull and past months may have moved. `DW tally A B --by COL [--per month] [--sum COL,COL] [--count COL]` adds up both files by group and names the groups that differ.

- Names that differ are written `A=B`: `DW tally orders.csv monthly.csv --by date=month --per month --sum amount=revenue --count n`. `--per day|week|month|quarter|year` puts dates of any spelling into their period.
- `--count n` names the column of the summary that holds counts. Without it only the sums are compared, and lost rows whose value was blank or 0 stay hidden.
- Two pulls with the same columns are compared by rows as well; a summary that kept the names of its source is told apart by its one line per group. `--limit 0.01` lets a group move by under 1%. The newest period of the old pull is marked, because it was probably still filling ([late](files.md#late)).
- A summary rounded to whole numbers, or a pull with fewer decimals, may be off by half a unit for each number added. Anything else counts, one cent in ten million too.
- Exit 0: every group agrees. Exit 1: some do not, or a group stands in one file only.

A matching grand total is no proof: hold the sums against each other by a column that the step did not group by too (built per month, check per shop as well), when both files have it. Then a row that landed in the wrong group shows.

Measured on 100 public tables, each summed by DuckDB and rounded in three ways: 600 right summaries, no alarm. With one fault planted (a third of one group lost, a group twice, a group gone, one row lost, one value ten times too high) it named that group and no other in 1,500 of 1,500 with counts, and in 1,475 with sums alone; the other 25 were lost rows without a value. On published data: the New York Times file of US states adds up to its national file on all 1,158 days, and its county file for 2020 differs from its state file in the deaths of 9 of 16,734 state-days (Virginia at the end of March: 12 against 27).

Not seen: a mistake in A itself, two faults in one group that cancel out, and a wrong value in a column you did not name.

## The same thing from several sources

When the same thing arrives from several sources (one property on three listing sites, one parcel in two county exports), no key or hash of text fields will match: every source writes its own title, address line and even price basis. Match in two tiers: an exact hash for the same source re-sending a row, then a fingerprint of physical attributes that survive the trip (size within a tolerance, room or unit count, location), compared only within blocks keyed on those attributes. Text and price may support a match, never refuse one. When the kept record is removed (sold, delisted), let its hidden duplicates back in.

The opposite happens too: two sources number their customers from 1, and one id then stands for two people. Before you stack such files, put the source into the key; `DW fd STACKED --given id --determines name` lists the ids that already collide.

## Rows filled in from a service

When enriching rows from an outside service (geocoding, an API per row): keep values a source already gave (its coordinates beat a geocode of its address text), take a coordinate pair both or neither, store a miss with its date and retry it later rather than caching it forever, and pace requests one queue per host with a capped `Retry-After` wait.

## peers

Many sources price or measure the same things, and one of them writes cents, a price per thousand, or a decimal in the wrong place: `DW peers FILE --by model,size --source shop --value price`. For each source it takes the middle one of its ratios to the other sources, over every group they share, and names those at `--far` (5) times or more. Exit 1 when it names one. Then read that source's own page before you change a number.

Run it before you print the cheapest, the dearest or the biggest gap: wrong numbers gather at the ends of such lists. In a public price index 5 of 796 prices stood ten times too high, all from one shop, and they gave the two biggest savings in its headline table. `profile` said "outliers:77" there.

It judges sources, not rows. A single price far from its peers was a real price in most cases tried, so a lone wrong row is not named. A named source can also be a very cheap or a very dear one: a factor close to 10, 60, 100 or 1000 speaks for a unit. Units less than 5 times apart (pounds and kilos, kilocalories and kilojoules) need `--far 2`, which names more real differences too. Values of 0 or less and text such as `€30.00` are left out and counted, and a source with no usable number at all is listed.

**It needs an honest majority.** With as many wrong sources as right ones it names a right one in about half of all tables. The finding then mostly ends in "no majority says which" and lists the other side; two sources that only disagree with each other are such a case, and both are named. When most sources are wrong it names the right ones, and nothing in the file shows that.

More that it cannot see: sources with different price levels, such as regions, get an honest one named in 5 to 12% of tables, and in far more when the levels lie very far apart. With only 3 shared groups it found a tenfold error in 37 to 68% of tables, with 6 in 85 to 100%. `Shop`, `shop` and `shop ` count as three sources, so run [normalize](files.md#normalize) first. The time grows with the square of the sources per group. When no source shares enough groups it stops with exit 2, as nothing was judged.

## join

Before joining two tables, run `DW join LEFT RIGHT --key COL [--expect many-to-one]`. It prints duplicate and empty keys per side, keys on one side only, those that would match as numbers ([diff](#diff)), and the inner and left join row counts, so a lookup table with a repeated key cannot silently multiply rows.

Two tables of events (orders and returns, payments and visits) are never joined on the customer or the product: each order meets each return. Sum each table to the columns both have first, then join the two sums. When you add up, a balance or a stock count adds over things and not over days, and a ratio not at all: keep its two parts.

A file that is not UTF-8 (many Windows exports are cp1252): put `--encoding cp1252` before the command name; the error names the byte offset.

## upsert

Write changes into the stored table by key (`INSERT ... ON CONFLICT (key) DO UPDATE` in sqlite or DuckDB, `MERGE` in delta-rs or DuckDB). A rerun with the same input must leave the table identical: idempotent.

For CSV or JSON into sqlite, `DW upsert FILE DB --table T --key COL` does it: it creates the table, adds new columns, refuses duplicate or empty keys (also `007` beside `7` when the table holds the key as a number), and reports inserted / updated / unchanged (a rerun shows 0 / 0 / all).

An empty value in the file replaces the stored one. That is right when the source cleared it, and a loss when the file only names what changed, so the output counts such values by column (`blanked` in the JSON; also for a field that some rows of a JSON file lack). When empty means "not sent", use `--keep-filled` from the first run on: the stored values stay and are counted as kept. What a run without it replaced is gone, so look at the first result, or run it on a copy. A word such as `N/A` or `NA` over a value is written in both cases and named, because it can be a real value: in the public list of airports `NA` is North America.

Rows that are gone at the source stay in the table unless the source marks them. When each file holds the whole table, `--delete` removes what the file lacks, and refuses a file that looks [cut short](#cut-short). Never run an older file over a newer one: it brings old values back, and with `--delete` it removes the newest rows. `versions add` refuses that by date.

Rewriting the whole table each run hides deletes, loses history and costs the most.

## versions

`upsert` keeps only the newest value, so an event of last year joined to that table gets the team, price or category of today. `versions` keeps one row per key and period: `valid_from` is included, `valid_to` is not, 9999-12-31 means it still holds.

1. `DW versions add h.db parcels-*.csv --table parcels --key id` reads the date from each file name (`--on` for one file without) and prints new, changed, gone and back per pull. The same pulls again write nothing.
2. Keep noise out from the first pull on: `--ignore fetched_at`, or name the columns that open a version with `--track`; the others are then overwritten in every version of the key. A line `warn COL: changed in 480 of 500 rows` means that you missed one. The rule cannot change later: build the history again from the files, they are the record.
3. `DW versions join h.db sales.csv --key id --date sold --out joined.csv` gives each event the version of its own day. No event is lost: those without a version stay, with the reason counted, and the exit code is then 1. It also says how many events today's version describes differently.
4. `DW versions at h.db 2026-03-31 --key id --out then.csv` is the table as it was. `DW versions check h.db --key id` tests a history, also one made elsewhere as CSV (`--from`, `--to`, and `--closed` when the end day still belongs to the row): two rows for one date, two open rows, an end before its start.

A value that goes empty is counted too. In a column that opens versions, the version before still has it (`blank now`); in a column left out of `--track` it is overwritten in every version, so it is lost, and a `warn` line says so.

What is refused, with nothing written: a pull that looks [cut short](#cut-short) (`--max-drop 1` if it is not; a pull that holds only changes: `--partial`), other columns than before (`--columns-changed`), a date older than the newest pull.

**A pull's date is when a change was seen, not when it happened.** The change came after the pull before. The join counts the events in that stretch ("fall between two pulls that differ"); in the test below every wrong value was among them. Pull more often if the count matters. Events older than the first pull have no version; `--from-start` gives them the first one, which is a guess, so say so.

Measured on the public list of S&P 500 companies (30 pulls, 2023 to 2026) with 20,000 made events: joined to the newest pull, 11% had another industry than on their day; on 86,000 airports over eight months 0.3% had another type. The history gave back each pull exactly, and agreed with DuckDB's `ASOF JOIN` on every event. For a history that is already in DuckDB use `ASOF JOIN ... AND f.day >= h.valid_from` and test `f.day < h.valid_to` yourself: it takes the last version of a key that is gone. In dbt this is a snapshot, in dlt `scd2`.

## index

**When JSON files pile up, add a sqlite index.** Signs: many dated runs as JSON or CSV, and the same cross-run questions answered by a new hand-written diff script each time ("has this key been seen", "history of one key across runs", "what is new since run X").

Then write one stdlib `sqlite3` loader that rebuilds the whole database from the files in seconds (drop and reload; no migrations), with a `runs` table, one row per key per run, the side lists (seen, dropped) as tables, and the recurring questions as subcommands.

The files stay the record; the database is a cache, kept out of git, and rebuilt after every run.

For CSV or JSON run folders `DW index build DB --root RUNS --key COL [--glob "*.json"]` builds it (each subfolder is a run, named so it sorts in time), then `DW index new DB --since RUN`, `DW index history DB KEY`, `DW index seen DB KEY` answer the three questions, and `DW index runs DB` marks runs that look [cut short](#cut-short); write your own loader only when a run is not a flat table of keyed rows.

For one-off SQL over the files themselves, DuckDB reads CSV and JSON in place; get the call for a CSV file from [`DW duck`](files.md#duck), because its guesses can lose rows. Skip it when one diff answers the question once; `DW diff` and `DW upsert` cover that.

## find

**Which rows are about X?** `DW find FILE --text title,body [--id id] [--db i.sqlite] [--embed embeddinggemma] "a full sentence, worded as the row might be" ["another wording"]` ranks rows by the telling words they share with each query, and with `--embed` lets a local Ollama model reorder the best 200.

Use it before a regex or `ILIKE`: on three public test sets it was not tuned on, requiring every query word scored nDCG@10 0.06 to 0.28, words alone 0.26 to 0.64, words then meaning 0.37 to 0.83.

It ranks, it does not count: for "how many", label a sample of the hits.
