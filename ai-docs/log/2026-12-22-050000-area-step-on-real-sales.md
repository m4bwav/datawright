# 2026-12-22 checking a price model on real sales: unseen homes and later resale (0.24.0)

How `hedonic --area` was measured, for the next change to it. All data is public and needs no key.

1. Data: Cook County IL Assessor, one township at a time (`township_code`), classes 202 to 210, 234, 278 and 295. Sales `wvhk-k5uv`, building facts `x54s-btds` (years 2014, 2017, 2020, 2023), coordinates and neighbourhood codes `pabr-t5kh`, each as `https://datacatalog.cookcountyil.gov/resource/<id>.csv`. Leave out the name columns.
2. Drop sales with several parcels, the three `sale_filter_` flags, prices under $20,000, parcels with more than one card, and blank facts. Give each sale the facts of the latest year not after it.
3. Columns: log of floor and land area, age, beds, baths, half baths, fireplaces; categories quarter, basement, air, wall, garage, and the neighbourhood code for the runs with codes.
4. First judge: `area.unseen` in the JSON, by township and year. Second judge, independent of the model: the rank correlation of the pricing error with the gain at the home's next sale 1 to 8 years later, less the township index and the neighbourhood's drift, warranty deeds only, gains within a factor of two.
5. Standard errors: draw whole neighbourhoods with replacement 300 times and compare the spread of each coefficient with the printed error.

Townships used so far: 21 and 31 to choose the recipe, 71 held out, 17 and 39 for the second session's check. That session also ran the California housing file (block groups of the 1990 census, rows at the 500,001 cap dropped): log income, age, rooms per person, bedrooms per room and people per household, 19,448 rows, 31 seconds.
