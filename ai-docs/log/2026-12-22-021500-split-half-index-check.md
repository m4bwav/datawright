# 2026-12-22 a check for price indexes on real sales: split the homes in half (0.22.0)

Synthetic markets passed while `repeat --weighted` was broken on real sales, so test an index change on real ones too.

1. Data: Cook County IL Assessor parcel sales, public, no key: `https://datacatalog.cookcountyil.gov/resource/wvhk-k5uv.csv` with `$select=pin,sale_date,sale_price` and `$where=sale_price>10000 and class like '2%' and is_multisale=false and sale_filter_same_sale_within_365=false and sale_filter_deed_type=false and township_code='38'`, plus a `$limit`. Leave out the name columns.
2. Keep homes sold in two or more different months, 2001 to 2025. Draw two groups of the same size at random, with no home in both.
3. Run `repeat_index` on each. For every period take the gap between the two log changes. Its root mean square is the real error of the difference, and `hypot` of the two printed errors is what the tool claims.
4. Repeat for several seeds and for groups of 400, 1,500 and 4,000. A better weighting makes the halves agree more. An honest error matches the gap.

Townships used so far: 22 and 31 to choose the floor, 38 and 77 held out.
