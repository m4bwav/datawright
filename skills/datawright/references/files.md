# Look at a file before you trust it

What a file holds, whether it keeps its promises, and two repairs with a stated policy. `DW` is `python "<the skill's folder>/scripts/dw.py"`; `DW about NAME` prints one section of this page.

Contents: [profile](#profile) · [totals](#totals) · [check](#check) · [schema-diff](#schema-diff) · [series](#series) · [late](#late) · [dedupe](#dedupe) · [normalize](#normalize) · [near](#near) · [fd](#fd) · [duck](#duck) · [Before you give a file away](#before-you-give-a-file-away)

## profile

Run `DW profile FILE [--min-rows 30]` on every input you did not make. It prints rows, nulls, distinct, min/max/median per column and marks columns with fewer non-null values than `--min-rows` as `thin`.

A thin column is reported as thin, never as a pass or a fail: a median of six values is not a finding.

Under a column, `warn` lines are prompts to look, not failures: placeholder values that mean missing (`-`, `..`, `unknown`, -99), numbers stored as text, spellings that differ only by case or spaces, near-zero variance (top value over 19 times the next; expected for rare 0/1 flags), values beyond 1.5 IQR, a pile-up at the exact max or min (capped or clipped), dates that pile up on the 1st of a month or 1 January (known only to the month or year), stand-in dates such as 1900-01-01, and skew too strong for a mean at this row count.

Settle each before trusting the column; outlier counts on skewed columns include real values.

A schema rule `max_null_share` (e.g. 0.05) fails a column whose empty share grows past it.

`profile` warns when three or more column names hold values (2019, 2020, ... or Q1_2024): Wickham's (2014) wide table. Melt to long rows (id, period, value) before groups, diff or modelling.

## totals

Published tables carry their own totals as rows: `Sex: Total`, but also `County: California`, a blank state or the code `DE1` over `DE11` and `DE12`. A SUM counts them again, once for each column that has one. `DW totals FILE [--value COL] [--by COL,...]` finds them by adding up, not by name: for each level of each column it asks whether the other levels add up to it wherever the remaining columns are equal.

- `TOTAL  County = California: the sum of all the others; 3,881 of 4,202 comparisons` is proved by the numbers. Rounding is allowed for, and so are parts that were left out in fewer than half of the comparisons.
- `named like one, and the others add up to 99.2% of it`: the name says so and the numbers come within 3%. The rest is what the office could not place.
- `?` in front: only the name says so. The other levels overlap, or many are missing. Read the file's notes.
- `which hold it 2 times over`: the other levels split the whole in two ways (by region and by county). Leaving out the total is not enough, keep one of the splits.
- `(the rows marked ? are still in it)` after a sum: that figure is still too high. The same holds for totals it missed, so look at the levels before you quote it.
- `(row) = ... (row 48)`: one row of its own, as at the foot of a pivot table.

The last lines say how many times too high a SUM over all rows is. `profile` gives a one-line warning for files of up to 100,000 rows.

It cannot find a total over a choice of the levels that do not stand together, such as the EU among the countries of Europe, nor a total for which the parts are missing in most places. A blank is not a total by itself. If a column of codes was taken for an amount, name the columns with `--value` and `--by`.

Tried on files that had no part in writing it: in eight tables of Statistics Canada every row it called a total was one, and it found some in six of them, none in a table of manufacturing sales and only `?` for vehicles. Of 109 files from open-data portals with amounts in them, three held proved totals and one gave a false find, from school numbers taken for amounts (columns named so are left out now). A second check on random files of other portals found false totals in 4 of 64, then in 2 of 80 and 2 of 75 of the next draws, each mended by a rule; the last draw, 76 files, had none and right ones in ten.

## check

For a source you will pull again, save its expectations once: `DW profile FILE --schema-out schema.json` writes a draft (type, nullable, unique, min/max, allowed values when 20 or fewer), which you hand-edit (widen ranges, set `min` 0 for prices, set a bound to `null` to drop it).

Then `DW check NEW --schema schema.json [--key id] [--json]` tests every rule at once and lists each failing column and rule with its row count and sample keys; exit 1 on any failure. Profile only describes, so a stray category or a negative price passes it unnoticed; check catches them. Thin columns report `thin`, not pass.

Further rules: `pattern` (full-match regex) with `max_invalid_share`, `required: false` for a column that may be absent, and under `dataset` a `min_rows` and `fresh: {column, max_age_days}`. Patterns run on Python `re` with no timeout: avoid nested quantifiers like `(a+)+`, which can hang on long values.

Rules between columns go in a list `rows` beside `columns`; the next section says how they are written and how to find them.

pandas users who want the heavy version: pandera or great-expectations.

## rules

A row can pass every check on its single columns and still be impossible: no orders but revenue, an end before its start, a rate that is not its own quotient. `DW rules FILE [--key id]` finds what nearly every row keeps between its columns and names the rows that break it. Nobody has to know the rules first. It looks for:

- a column that never lies above another (days, or numbers whose names are related);
- a column that is the sum, difference, product, quotient or percentage of two others, or the total of three or more neighbours, within its rounding;
- one fact stored in two columns;
- columns that are blank together, or zero together.

What it prints is a lead. Open the rows, and ask of each rule whether it must hold: two causes of death that are zero in the same weeks need not be. `--all` prints the rules that hold in every row, which is a quick way to learn how a table was built. `--most 0.05` lets more rows break a rule (default 0.02; twice and a half that for formulas and copies).

`DW rules FILE --schema schema.json` adds the rules to that schema; delete those that need not hold, then `check` tests the next pull with them. You can write them by hand too:

- `start <= end`, `total = price * qty within 0.01`, `rate = 100 * a / b within 1%`. Signs: `+ - * / ( )`, `< <= = != >= >`.
- A condition: `revenue = 0 when orders = 0`, `closed != blank when status = 'done' and year >= 2025`.
- `sum(q1, q2, q3)` counts a blank part as 0. Elsewhere a blank cell or a zero divisor means that the rule says nothing about the row, so add a rule for it: `rate = blank when visits = 0`.
- A name with blanks or signs stands in backticks: `` `Date Received` <= `Full Response Date` ``.

Not seen: a table under 30 rows, a rule that more rows break than `--most` allows, a formula of more than two columns that are not neighbours, and a fault that breaks no rule (an end date ten years too late). Hours are read as they are written: an offset such as `+02:00` is not applied, so do not compare two time zones. On 45 wrong cells planted in unseen public tables it named all 45 rows that broke a rule; `check` with the drafted schema of the single columns named 21.

## schema-diff

Treat a schema others rely on as a versioned contract: give it a header (`id`, `version`, `status`, `owner`, `description`; check then warns on columns without a `description`), keep each superseded file beside the new one (`schema-1.2.0.json`) rather than overwriting it, and run `DW schema-diff OLD.json NEW.json` before publishing: it labels each change major, minor or patch, suggests the bump and exits 1 on a major one. Scheduled jobs name the exact schema version they check against, so a new version is adopted on purpose.

A change has two directions, and two lines under the list name the columns for each:

- `files that kept to OLD can fail NEW`: pulls you keep, or a source that still sends the old form. Check an old pull against the schema of its day, and let a new column be absent (`required: false`) until every source sends it.
- `programs written for OLD can meet something it ruled out`: an empty cell in a column that never had one, a fourth status, a key that is no longer unique. Loosening a rule is harmless for the files and breaks the program that leaned on it.

Without `--for` a loosened rule counts as minor. Choose the side by who depends on the table, not by what changed. People, reports or programs read it: `--for readers`. You load files of several ages into it: `--for files`. Both, or you cannot tell: `--for both`. To rename a column, or to change what it means, add the new one beside the old one, move the programs over, and drop the old one in the next major version.

A program that knows only the old columns and writes a whole row back wipes the new ones. `upsert` keeps a column that the file does not have.

## series

For a time column: `DW series FILE --time COL [--key id]` lists empty, unparsed, duplicate and out-of-order stamps, the median interval, gaps over twice it, mixed UTC offsets, the integer epoch unit, and long runs of one value (stuck sensor or filled gap); exit 1 on duplicates, unparsed or out-of-order rows.

Localize source times, then store UTC; resample deliberately and fill a gap only for a stated reason.

## late

Before you read anything into the newest days, weeks or months: `DW late FILE --event COL --arrived COL [--by month] [--count COL]`. Rows keep coming in after a period ends, so its count starts low.

`late` prints the share that is in, the count to expect with a range, each period at the age the newest one has now, and how long to wait. Thirty days after a month ended, the bare counts of New York City deeds gave 27 of 95 month-to-month changes the wrong direction, counts at the same age 3.

The estimate takes for granted that rows come in as fast as before: when recording slowed down in 2020, nine months in a row ended above the range.

The arrival column is the day a row first came in, not the day of the export. Without one, build an index of your dated pulls ([index](snapshots.md#index)), pass that file and leave `--arrived` out. Exit 1 while a finished period is under `--enough` (0.95).

## dedupe

A fix for what profile flags, with a stated policy instead of a silent default. Duplicate keys: `DW dedupe FILE --key a,b [--keep first|last|merge] --out OUT` separates exact repeats (dropped) from conflicting rows (same key, different values) and lists the differing columns per key; `merge` fills the kept row's blanks from later rows and prints every filled cell. Keeping the first row is a choice, so say which one you used; when most keys conflict, the key is wrong, not the data.

## normalize

Spelling variants: `DW normalize FILE --cols a,b --out OUT --map-out map.csv` folds values that differ only by case or whitespace onto the most common spelling (ties never depend on row order) and saves `column,from,to,code`, codes by sorted label. Read the folded list before trusting it: one column can hold two real names that differ only by case (two albums 'Fade' and 'fade'). Edit the map by hand if needed, then rerun with `--map map.csv` on every later pull so codes stay stable; new spellings are folded and named.

## near

One name spelled differently (`Meridian Holdings Ltd`, `MERIDIAN HOLDINGS, Limited`, `Meridain Holdings Ltd`): `DW near FILE --cols name[,address] --out pairs.csv` lists pairs of spellings that may be one thing, closest first, and changes nothing. Read them, write `yes` under `ok` where both are the same thing, then `DW normalize FILE --cols name --map pairs.csv --out OUT --map-out map.csv` applies the yes rows only; spellings joined by yes rows all end on one.

Compare name and address together when the file has both. Names count by how rare their letters are in the column, so under about 30 names add `--min 0.3`: the default lists nothing for the three names above.

How far to trust it, from eight public files and one of invented names, all with known answers: the list held 55 to 94% of the joins still missing once case and spaces are folded, so an empty list is not proof that a column is clean. A listed pair is a hint: 65 to 98% right for company names, 92% or more for names with an address, 61 to 67% for site names and paper titles, 14 to 54% for bare restaurant, product, film and person names. Never fill in `yes` without reading the pair.

It cannot see names that share no letters (`IBM`, `International Business Machines`) and is weak on Chinese names (`北京大學` and `北京大学` score 0.2), and codes and ids do not belong in it: neighbours differ by one digit.

## fd

Facts stored once per row in a flat export (a product name on every order line, a customer's city on every order) drift apart. `DW fd FILE --given a[,b] --determines c` lists each key with more than one value of `c` (exit 1 when any).

`DW fd FILE --scan` lists single-column dependencies that hold with repeated keys: on a few hundred rows some are coincidence, so read them as candidates and confirm each with `--given/--determines` on a larger file.

For a history table (one open row per key, no overlapping periods) run `DW versions check` ([versions](snapshots.md#versions)).

## duck

DuckDB guesses the delimiter, the header and the types of a CSV file, and a wrong guess often gives no error. `DW duck FILE` reads the whole file with Python's csv module, prints the `read_csv` call it needs with the reason for each option, and, when the `duckdb` package is there, runs that call and compares every row and value. Exit 0: DuckDB needs no options. 1: use the printed call. 2: no call was proven (the line says which value or row differs), or the file cannot be read. `--header yes|no` overrules its reading of the first row.

What went wrong without a word, on DuckDB 2.0.1:

- Rows with more or fewer fields than the header: a file of three rows came back as one, and the header was gone. One long row among 52 turned the whole file into a single column.
- Rows that begin with `#` are dropped as comments.
- The first row is taken for data when its names are years, or when every column is text.
- Types come from the first 20,480 rows. `00501` after them becomes 501, and `none` after them stops the load.
- `01/02/2026` is read day first when no value has a part over 12. Three public files with one US date a month came out as days in January. `duck` keeps such a column as text until you know; then give `dateformat`.
- A column with nothing but Yes and No, or T and F, becomes true and false: 5 of 55 public files. That goes wrong when `NO` is Norway, so `duck` names those columns; it does not count them as changed.
- `0x1F` becomes 31, and part numbers such as `12E4` become 120000 when the whole column looks like that. DuckDB 1.5.6, the newest for Python 3.10, also rounds whole numbers of 20 digits; the 76 files below that need options gave the same results on it.

Do not take the way out that the error message offers. `ignore_errors=true` lost rows in 49 of 56 public files that DuckDB had refused, half of them more than a quarter of their rows. Nearly all of those files were only not UTF-8: `encoding='CP1252'` reads them whole. `latin-1` fails on curly quotes and dashes. If you do need to skip bad rows, `store_rejects=true` keeps them in the table `reject_errors`: count them.

Measured on 530 different CSV files from the open data portals of California, Virginia, the UK and Canada: 454 read right without options, 62 refused, 14 changed without an error. The printed call was proven for 74 of those 76; both others have broken quotes. The last 86 files were fetched after the code was final: 78, 6 and 2, all 8 proven.

Limits: broken quotes (`"5" pipe"`) are read in more than one way, so there only quote marks and spaces may differ. Values that DuckDB changes to the same number or date (1.50 to 1.5) do not count as a change. A title row as wide as the table is taken for the header. A single column of names such as `Smith, John` without quotes looks like a title over two columns; the reason for `skip=1` shows that line, so read it.

Several files in one `read_csv(['a.csv', 'b.csv'])` are joined by column name, whatever the order. A column that only a later file has is dropped without a word; `union_by_name=true` keeps it. Run `duck` on each file first, then write the types out with `columns={...}` for a load that repeats.

For a sample use `USING SAMPLE 10 PERCENT (bernoulli)`: the plain form picks whole blocks and gave 0 of 3,000 rows in 8 of 8 tries.

## Before you give a file away

A hash does not hide a phone number, a tax or social security number, a date of birth or an email address: whoever has the file hashes all possible values and looks yours up. 1,000 phone numbers of one area code, hashed with SHA-256, were all found again in 6 seconds on one core; all nine-digit numbers take 12 minutes. A longer hash does not help.

Leave the column out. Rows that must stay linkable get a random number, with the table that ties it to the person kept somewhere else, or a keyed hash (`hmac.new(secret, value, "sha256")`) whose secret never leaves you. The person can still be told apart by what is left (a rare job in a small town), and the US trade commission holds that a stable id still tracks a person ([FTC, 2024](https://www.ftc.gov/policy/advocacy-research/tech-at-ftc/2024/07/no-hashing-still-doesnt-make-your-data-anonymous)).
