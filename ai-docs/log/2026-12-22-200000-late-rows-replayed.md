# 2026-12-22 checking dw.py late on data whose end is known (0.25.0)

How `late` was measured, for the next change to it. All data is public and needs no key.

1. Data: rows per pair of days (event, arrival), summed by the server or by DuckDB, as a CSV with `event,arrived,n`.
   - San Francisco police reports, `https://data.sf.gov/resource/wg3w-h783.json`, `incident_date` against `report_datetime`, 2018 to 2026: 1,093,117 rows. Used to choose the method.
   - OpenAlex articles, `publication_date` against `created_date`, works created from 2025-10-10 to 2026-10-13. Used to choose the method.
   - New York City deeds, `https://data.cityofnewyork.us/resource/bnx9-e6tj.json`, `document_date` against `recorded_datetime`, `doc_type='DEED'`, 2016 to 2026: 628,395 rows. Held out, run once with the finished code.
   The query for the first and the third, one year of arrivals at a time: `$select=date_trunc_ymd(EVENT) as e, date_trunc_ymd(ARRIVED) as a, count(*) as n`, `$group=e, a`, `$limit=50000` with `$offset`.
2. Replay: for every month from two years after the first arrival, and 0, 10, 30 and 60 days after it ended, call `late(pairs, "month", day)`. It sees only what had arrived by that day.
3. Judge: the final count is the rows of that month that came within the horizon `late` chose, counted in the whole file. Score the bare count and the expected count against it, and whether the range holds it. Then the change from the month before: does it have the right sign, once by the bare counts and once at the same age?

| Set, months, days after the month ended | Bare count short by | Expected off by (one in ten: more than) | Range held | Wrong direction: bare, same age |
|---|---|---|---|---|
| San Francisco, 71, 0 | 9.3% | 0.8% (1.9%) | 92% | 23, 1 |
| San Francisco, 71, 10 | 5.3% | 0.5% (1.4%) | 87% | 13, 1 |
| San Francisco, 71, 30 | 3.1% | 0.4% (1.0%) | 86% | 7, 1 |
| San Francisco, 71, 60 | 2.0% | 0.3% (0.9%) | 86% | 3, 1 |
| OpenAlex, 5, 0 (horizon 90) | 20.3% | 4.4% (9.7%) | too few | 2, 0 |
| OpenAlex, 5, 10 (horizon 90) | 10.7% | 2.4% (2.9%) | too few | 1, 0 |
| New York deeds, 95, 0 | 54.5% | 9.5% (27.7%) | 82% | 51, 20 |
| New York deeds, 95, 10 | 30.6% | 6.5% (14.3%) | 92% | 50, 18 |
| New York deeds, 95, 30 | 12.2% | 1.7% (4.2%) | 88% | 27, 3 |
| New York deeds, 95, 60 | 5.8% | 0.7% (2.4%) | 91% | 8, 2 |

Where it fails: when the source slows down. In New York 60 days after a month ended, 5.1% of the deeds of 2019 were still to come and 9.3% of those of 2020 (medians). The range missed 20 times at 30 and 60 days (11 and 9 of 95). In 18 of them the month is one of 2020 and ended above the range; at 30 days that is every month from March to November. `late` learns from the last six months at each age, so it follows a change only after some months. Its own check ("tried on earlier months") uses months that are final, about a year old, and shows nothing of it. An idea not built: say so when the last few months all came in above what was expected.

Tried and left out:

- Daily delay rates pooled over all events: level in San Francisco, 9 to 13% off on OpenAlex.
- One growth factor from an age to the end. In San Francisco one month in ten was off by 2.4, 1.8 and 1.2% or more after 0, 10 and 30 days, against 2.0, 1.4 and 1.0%. It also needs a year more of history.
- 12 or 24 months of history instead of 6.
- Sums with the highest and the lowest month dropped, instead of medians: no better on either set.
