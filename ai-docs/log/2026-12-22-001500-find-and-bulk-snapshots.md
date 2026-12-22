# dw.py find, default dates, bulk snapshots

- `find`: sqlite FTS5 (porter, BM25, first column twice) gives a pool of 200; `--embed` reorders it, 0.8 cosine + 0.2 words. Shares 0.7 to 0.9 scored within 0.02 of each other on SciFact, rank fusion lower (0.757 against 0.777), a pool of 500 little better (0.782) at two and a half times the embedding work.
- Against a scikit-learn TF-IDF index (title twice, sublinear, min_df 3, max_df 0.15) the BM25 pool of 200 held more relevant rows: SciFact 0.947 against 0.875, NFCorpus 0.280 against 0.229, FiQA 0.617 against 0.503.
- Four embedding requests at once ran 3 to 5 times as many texts a second as one.
- Date rule: the first version blamed 1 January for Cook County's month defaults, because January alone passed the bar. January now has to hold three times what the other firsts hold. The stand-in list first flagged real births in 1899 and 1900; it now needs no neighbours within ten years, or ten times their count.
- Independent check, same night: TREC-COVID as in the changelog. It found and fixed: a read lock held while the model works (two of three parallel searches on one `--db` died with "database is locked"), row numbers read from an index that another call had rebuilt (a crash, or silently another row), a traceback on a `--pool` past 64 bits, a decode error without the file name, and the clumped dates.
- Rejected: a separate `--exclude` list (`--seen` does both), printing whole rows (the id is enough), word phrases for hyphenated terms.
