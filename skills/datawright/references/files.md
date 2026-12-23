# Look at a file before you trust it

What a file holds, whether it keeps its promises, and two repairs with a stated policy. `DW` is `python "<the skill's folder>/scripts/dw.py"`; `DW about NAME` prints one section of this page.

Contents: [profile](#profile) · [check](#check) · [schema-diff](#schema-diff) · [series](#series) · [late](#late) · [dedupe](#dedupe) · [normalize](#normalize) · [near](#near) · [fd](#fd)

## profile

Run `DW profile FILE [--min-rows 30]` on every input you did not make. It prints rows, nulls, distinct, min/max/median per column and marks columns with fewer non-null values than `--min-rows` as `thin`.

A thin column is reported as thin, never as a pass or a fail: a median of six values is not a finding.

Under a column, `warn` lines are prompts to look, not failures: placeholder values that mean missing (`-`, `..`, `unknown`, -99), numbers stored as text, spellings that differ only by case or spaces, near-zero variance (top value over 19 times the next; expected for rare 0/1 flags), values beyond 1.5 IQR, a pile-up at the exact max or min (capped or clipped), dates that pile up on the 1st of a month or 1 January (known only to the month or year), stand-in dates such as 1900-01-01, and skew too strong for a mean at this row count.

Settle each before trusting the column; outlier counts on skewed columns include real values.

A schema rule `max_null_share` (e.g. 0.05) fails a column whose empty share grows past it.

`profile` warns when three or more column names hold values (2019, 2020, ... or Q1_2024): Wickham's (2014) wide table. Melt to long rows (id, period, value) before groups, diff or modelling.

## check

For a source you will pull again, save its expectations once: `DW profile FILE --schema-out schema.json` writes a draft (type, nullable, unique, min/max, allowed values when 20 or fewer), which you hand-edit (widen ranges, set `min` 0 for prices, set a bound to `null` to drop it).

Then `DW check NEW --schema schema.json [--key id] [--json]` tests every rule at once and lists each failing column and rule with its row count and sample keys; exit 1 on any failure. Profile only describes, so a stray category or a negative price passes it unnoticed; check catches them. Thin columns report `thin`, not pass.

Further rules: `pattern` (full-match regex) with `max_invalid_share`, `required: false` for a column that may be absent, and under `dataset` a `min_rows` and `fresh: {column, max_age_days}`. Patterns run on Python `re` with no timeout: avoid nested quantifiers like `(a+)+`, which can hang on long values.

pandas users who want the heavy version: pandera or great-expectations.

## schema-diff

Treat a schema others rely on as a versioned contract: give it a header (`id`, `version`, `status`, `owner`, `description`; check then warns on columns without a `description`), keep each superseded file beside the new one (`schema-1.2.0.json`) rather than overwriting it, and run `DW schema-diff OLD.json NEW.json` before publishing: it labels each change major, minor or patch, suggests the bump and exits 1 on a major one. Scheduled jobs name the exact schema version they check against, so a new version is adopted on purpose.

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

History tables (type 2) are not checked yet: one open row per key and no overlapping valid-from/valid-to periods are the rules.
