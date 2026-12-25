# Amendment: a stricter threshold, read on new pages

The test was read once with the calibration of `calibration.json`. Bars 1, 2,
and 3 hold. Bar 4 does not: with the third reading, 33 of 562 README files
(5.9%), 26 of 337 historical documents (7.7%), and 23 of 339 style-guide pages
(6.8%) are `high`. With that calibration the reading does not enter the index.

The network ranks pages well and the threshold was too low: the index alone
already gives about 4% of human pages the level `high`, and the calibration
allowed 1.5% more without counting them together. The opened human sets are
development pages from here on. On them the threshold is chosen again, for the
two together:

- slope 1 and constant -1.68, so the reading is `high` from a logit of 2.50 and
  `elevated` from 1.25. The network itself is unchanged.

Bar for the new threshold, written before any page of the new set got a score:

- On README texts of PyPI projects from before November 2022 that no step has
  used, with 150 prose words or more, at most 5% are `high` with the third
  reading. The set is taken from position 60,000 of the seeded order of
  `scripts/fetch_pypi.py`, up to 1,600 texts.

The reading enters the index if this bar holds and bar 3 still holds with the
new threshold. The generated pages and the cleanup pairs are then read a second
time, and their numbers are second readings.
