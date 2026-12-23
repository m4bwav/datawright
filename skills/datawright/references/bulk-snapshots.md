# Bulk public snapshots: mirror, cut, count, search

For dumps of tens to hundreds of GB of Parquet on S3 or HTTP. OpenAlex (papers, CC0) is the worked example. Numbers were measured on one desktop in December 2026. Back to [SKILL.md](../SKILL.md); the lessons behind this page are L-009 to L-015 and L-018 in [LEARNINGS.md](../LEARNINGS.md).

## Mirror it, do not query it remotely

DuckDB `httpfs` reads remote Parquet at a few MB/s per stream and cannot skip row groups the dump did not sort by your filter; one 678 MB file took minutes.

- Read the manifest first (size and record count per file) and quote the full size before pulling.
- Download each file whole with plain HTTP, about 32 at once: each stream is slow, the sum is not (48 MB/s against 13 MB/s through `httpfs`).
- Convert a few at a time with DuckDB under `SET threads`, `memory_limit` and `temp_directory`. Sixteen uncapped workers used up 61 GB of RAM.
- Drop columns that duplicate others (`select * exclude (...)`) and recompress to zstd: OpenAlex works came out at 53% of source size.
- Write to `.tmp`, rename when done, skip files already there, and log one OK, RETRY or FAIL line per file, so a rerun resumes.
- Check how the dump is partitioned before you call a date filter cheap. OpenAlex is split by update date, so a slice by publication date still reads every file.
- Keep a README beside the data: layout, dropped columns, resume command, release dates.

## Cut it once, then work on the cut

Reading the two newest OpenAlex partitions (79 GB) from a hard drive took 885 s. Cut into one small file per month on an SSD, with only the columns and rows the work needs, every later question over the month's 307,336 papers took seconds.

- On a drive other work shares, read about four files at a time and rest as long as you read. A full-speed scan starved every other process on the drive.
- Cut into a staging folder and move finished files into place. An index built halfway through points at pieces that vanish.
- The move belongs inside the script, after its last step, and a wrapper writes FAILED on a non-zero exit. A shell loop that printed "moved" after every pass hid two passes of three that had died.
- Before anything reads the result, compare its row count with a count made another way.

## Out of memory: two messages, two causes

- A message that ends in how much of the limit is used is DuckDB's own `memory_limit`: `could not allocate block of size 256.0 KiB (381.3 MiB/381.4 MiB used)`, or `failed to allocate data of size 16.0 MiB (272.9 MiB/286.1 MiB used)`. Raise it, lower `threads`, or set a `temp_directory` to spill to.
- `Out of Memory Error: Allocation failure` is the operating system with nothing left to give, mostly because other programs took it. On Linux the process may be `Killed` instead.

Both were reproduced on 2.0.1 by capping the limit, then the process. The second needs a wait, not a setting. A pass of 101 batches died on it at batch 34, and five minutes later 42 GB were free. So a long pass closes the connection, waits three minutes, deletes the batch's half-written files, tries again, and gives up after the fourth failure in a row. A `memory_limit` below what is left, with a `temp_directory`, spilled and got through under the same cap; but on a shared machine what is left changes.

## Know what you are counting

- Count by record type first. Of the 2,196,337 OpenAlex records dated October 2026, 1,842,761 (84%) are datasets; articles, preprints and conference papers together are about 270,000.
- Look at the dates. 45,761 of 282,491 October papers (16%) are dated the 1st, five times a normal day's share, because a date known only to the month is stored that way. `DW profile` warns about this. When the source says how precise a date is, use that. OpenAlex's `publication_date_precision` said `month` for 8 of 12 sampled papers dated the 1st, and `day` for all 12 dated the 15th.
- Zenodo gives a deposit one number for all its versions and another for each version. In 27,164 October 2026 records of OpenAlex with a direct file link, `doi` held the first and the link the second: one higher in 89%, higher by more, so a later version, in 11%. Match a Zenodo paper with another list by title too, never by number alone.
- A name is not a person. Pairs of papers from one month with the same first-author name (names on up to 12 papers), sampled in two months and checked against OpenAlex's own author ids, were one person in 60 of 64 pairs that share an institution, 55 of 62 where neither record names one, 18 of 64 where only one does, 1 of 64 with different institutions. Keep the first two kinds.

## The newest months are not all in

A paper reaches OpenAlex days to months after its publication date, so the newest months look small. Count a paper as in when it came within 180 days. Then in the dump of 2026-10-13 September 2026 was 84% in, August 90%, July 94% and June 96%. A month passed 95% about 80 days after it ended. (Articles, preprints, conference papers, reviews and book chapters. Preprints alone were 97% in after 13 days.) By bare count September was 9.7% above August, at the same age 24.1%.

- Read a month again about three months after it ended, and only what came since: `created_date > '<the dump you used last>'`. A search by publication date that moves on month by month never sees the late ones.
- `created_date` means something from 10 October 2025 on. The day before, OpenAlex put new records in for old works: 83 million works published since 2022 carry that date.

Count per pair of days in DuckDB, then ask `late`:

```sql
copy (select publication_date as event, created_date::date as arrived, count(*) as n
      from read_parquet('works/*/*.parquet')
      where created_date >= '2025-10-10' and type in ('article', 'preprint') and not is_xpac
      group by all) to 'days.csv';
```

```
DW late days.csv --event event --arrived arrived --count n --horizon 180
```

## One bad row aborts a whole COPY

OpenAlex abstracts are stored as an inverted index in JSON text (word to positions). DuckDB can put them back in order. But a few rows hold a word twice (`Map keys must be unique`) or an index cut off at 32,759 bytes (`Malformed JSON`). One such row ends the query; `TRY(expr)` makes that row NULL instead:

```sql
copy (from (
  select id, title, TRY(list_aggregate(list_transform(list_sort(flatten(list_transform(
      map_entries(abstract_inverted_index::JSON::MAP(VARCHAR, INTEGER[])),
      lambda e: list_transform(e.value, lambda p: {'p': p, 'w': e.key})))), lambda x: x.w), 'string_agg', ' ')) as abstract
  from read_parquet('part-*.parquet') where abstract_inverted_index is not null
) where abstract is not null) to 'papers.parquet' (format parquet, compression zstd);
```

It lost 1 of 14,220 and 1 of 2,507 rows on the two batches that had crashed. On a clean file all 5,340 rows came out the same as with the bare cast. The first 185 files had no bad row, so a trial on a few files proves nothing. Count the NULLs: a jump means a new kind of damage.

From Python, DuckDB 2.0 hands out results differently (tested on 2.0.1). `duckdb.sql(q).fetchone()` is gone; use `con.execute(q).fetchall()`. After a `con.execute(q).fetchone()`, `con.sql()` on the same connection fails with `Resource In Use` until that result is read to the end.

Pass a list of names as one parameter: `con.execute("select ... where name in (select unnest(?))", [names])` took 0.07 s for 100,000 names. Give it a list, not a set, and take `None` out before a `not in`: one `None` there returns no rows at all. A tuple pasted into the query text (`f"... in {names}"`) works until a name holds an apostrophe. Python then prints that name in double quotes and SQL reads it as a column: an error, or a wrong count if a column has that name. Filling a table with `executemany` is safe but slow (20,000 names took 4 s).

## Papers newer than the dump

The OpenAlex list endpoint costs $0.0001 per page of 100. One cursor per publication day, six days at once, brought 282,491 papers in 2,802 pages for $0.28 in about six minutes. Drop ids the mirror already has. It refused `group_by=publication_date`, `select=authors_count`, and `from_created_date` without a paid plan (403).

One record costs nothing, by OpenAlex id or by DOI (`/works/doi:10.7717/peerj.4375`); a page of a search costs $0.001 (header `X-RateLimit-Cost-USD`, checked 2026-12-22). Without an API key the free budget is $0.10 a day for everyone on the IP address, and 429 names the time it resets; a key is free and has its own. With `?select=open_access,locations` a record lists every copy OpenAlex knows, and `open_access.any_repository_has_fulltext` says whether a repository holds a free one, even when `oa_status` does not show it. Ask it before you call a paper closed.

## Find rows by meaning

Once a few good papers are found, look at what else their first authors wrote. Read the names of your picks first, filter the month by them (`first_author in (select unnest(?))`), then keep the rows that share an institution with the pick or where neither names one: 0.1 s over 300,000 to 400,000 papers. Never join name to name across the whole month: one depositor with 6,198 papers in it made that 17 s. In one search the authors of the picks turned up four papers that 461 topic queries had missed.

`dw.py` does not read Parquet, so write the text columns out once, then ask:

```sql
copy (select id, title, abstract from 'papers.parquet') to 'papers.jsonl' (format json);
```

```
DW find papers.jsonl --text title,abstract --id id --db papers.sqlite --embed embeddinggemma "We estimate ... from ..."
```

- Word the query like a sentence from the row you hope to find, with the likely terms and synonyms. Pass several wordings in one call; each row is listed once, under the query it fits best.
- A term that another field also uses brings that field in: "idempotent backfill of a data pipeline" returned four mining papers in eight. Ask again in plain words that say what happens. Keep both wordings, since each found good rows the other missed.
- `--db` keeps the index and the vectors, and several searches may use it at once. Indexing 307,336 abstracts took 26 s, and the index is about 1.6 times the size of the input. After that two queries took 0.6 s by words and 5 s with the model. Embedding the whole month first would have taken about an hour.
- `--seen shown.txt` leaves out rows already listed, so the next call goes deeper.

How good it is, nDCG@10 on public sets with relevance labels made by others (BEIR). Settings were chosen on SciFact only:

| Set | Rows | Every word must match | Words (BM25) | Words, then `embeddinggemma` |
|---|---|---|---|---|
| SciFact, 300 claims (tuning) | 5,183 | 0.07 | 0.69 | 0.78 |
| NFCorpus, 323 health questions | 3,633 | 0.21 | 0.33 | 0.37 |
| FiQA, 100 finance questions | 57,638 | 0.06 | 0.26 | 0.40 |
| TREC-COVID, 50 needs, run by someone who did not build it | 171,332 | 0.28 | 0.64 | 0.83 |

How far to trust it:

- Good for: "which rows are about X" and "show me the best 20". Something relevant was in the top ten for 67% (FiQA) to 74% (NFCorpus) of held-out questions.
- A hint only: the order inside the list, and the scores, which rank rows within one query and are not probabilities.
- Cannot do: count. "How many rows are about X" needs labels on a sample. It also misses a row that shares no telling word with the query: a pool of 200 held 62% of FiQA's relevant rows. Ask in several wordings. Languages written without spaces are not split into words.
