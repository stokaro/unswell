# Reproduce the cross-page review

## Try a different change

Which pieces of an earlier instruction survive on another page?
Use Python 3.12 from this directory. Point the script at the two
directories containing the Markdown files.

```sh
python3 -B drift.py /path/to/old/docs /path/to/new/docs --limit 20 > review.jsonl
```

The first JSON line counts shared, added and removed paths. The
search compares shared paths only. Renames can disappear from the
comparison. Each subsequent row contains the earlier passage, its
likely replacement and a second passage from the later version.
Line numbers start at one. The interval `[lo, hi)` identifies the
original bytes, including any final line ending. The text field
joins lines and strips Markdown link destinations. Keep this output
local if your documents are private. The program sends no requests.

To check examples too, add `--ptah-flags` and use the Ptah content
directories that contain `reference/command-flags.md`. This adds
a JSON line with counts and unlisted options before the prose pairs.
The general search includes every pairing of shared pages. The
historical experiment below excludes the known ClickHouse pairing.

## Check the archived run

The tables need only the Python standard library. Run from here.

```sh
python3 -B report.py
python3 -B -m unittest -q test_conflicts
```

[Locations](locations.tsv) map zero-based passage IDs to one-based
line ranges and digests of normalized text. The recount uses the
[scores](pairs.tsv) to reconstruct all three lists. It verifies
the order and IDs of the decisions. It cannot verify the judgments.

For the full check, use separate Ptah checkouts at
[the earlier revision](https://github.com/stokaro/ptah/tree/a6e583533fb1babae8a15c852d1b9ceded5c3823)
and [the later revision](https://github.com/stokaro/ptah/tree/40e368eebd2cfa4e21360f30c3ba929f6802077b).
Set `OLD` and `NEW` to their absolute repository roots. These commands
verify the [first inventory](../2026-12-27-wording-highlights/pages.csv)
and [second inventory](newer.tsv), including the original file hashes.
The second command prints the passages in review order.

```sh
python3 -B report.py --root "$OLD" --newer "$NEW"
python3 -B screen.py --root "$OLD" --show
```

To repeat inference, use the Python dependencies, environment variables
and pinned DeBERTa files from the
[earlier experiment](../2026-12-28-semantic-repetition/REPRODUCE.md#local-setup-for-scoring).
Only the three `nli` files under `MODELS` are needed. The input loader
checks their [digests](../2026-12-28-semantic-repetition/models.sha256).
Choose a fresh output directory.

```sh
out=$(mktemp -d)
python3 -B compare_pages.py --root "$OLD" --models "$MODELS" --out "$out/pairs.tsv"
cmp pairs.tsv "$out/pairs.tsv"
```

The local repeat gave identical files. Quantized inference can
vary by platform and batch composition. Use the archived scores
to reproduce the review if your scores differ.

## What reached the reviewer?

[Extraction](compare_pages.py) keeps passages of 6 to 125 words
up to 820 characters. It skips front matter, headings, fenced
examples and pipe tables. These are line heuristics. MDX components
and quoted syntax can still interfere. Across 10,674 passages, two
pages qualified for comparison if their passages shared four or more
features and at least two occurred in 2 to 65 passages each. Features
are individual terms and adjacent pairs after removing common words.

1. Rank the 74,164 matches by weighted Dice overlap and separately
   by overlap with a bonus for opposing cues. A shared rare term or
   a long option gets extra weight. Keep at most four matches per
   page pair per list and 500 per list. Reserve the known page pair.
2. Score the 625 distinct candidates and 39 reserved pairs in both
   directions. Use output zero after softmax for contradiction.
   Score 64 pairs at a time, sort the directional inputs by token
   count and run batches of up to 16. The lower directional score
   sets the model rank. It has no probability interpretation here.
3. [Select](screen.py) the first 20 distinct page pairs per method.
   Review the union in digest order. Each [decision](review.tsv)
   records whether the claims agree, apply in different circumstances,
   remain unclear or conflict.
4. Separately [compare flags](examples.py) in literal shell examples
   against generated tables. Review the missing options by command
   and check how the binary registers them.

For the later [exploratory search](drift.py), each changed passage
needs at least seven distinct word triples. Choose a replacement on
the same page that shares a triple and maximizes character similarity
with Python's SequenceMatcher. Require a ratio of at least 0.42.
Find a second page that retains at least two lost triples, including
one found at most 50 times in the new passages. Multiply the fraction
of lost triples retained by Jaccard similarity to the old passage.
Double the result for a shared lost cue such as a flag or number.
Keep the best match per page pair. A section split can mimic a
change in meaning. A paraphrase with little word overlap can escape.
