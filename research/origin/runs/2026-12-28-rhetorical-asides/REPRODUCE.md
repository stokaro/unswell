# Reproduce the aside review

Want to check the counts without downloading the sources? With
Python 3.12 and the repository, run these
commands in this directory.

```sh
python3 -B recount.py
python3 -B -m unittest -q test_asides
```

[Results](results.gz) contain gzip-compressed JSON lines. Each page
has an ID, URL or task identifier, SHA-256 digest, partition and status.
The page order follows [the inventory builder](material.py). The
`marks` list contains one entry per matching sentence, plus all other
available units on the audit pages. Each entry has sentence ID `sid`,
one-based line, sentence bytes `[a,b)` and overlapping technical
findings as start, end and rule ID. Where a cue exists, `[lo,hi)` gives
its exact range. The first [review](review.tsv) records the disposition
and the actual edit, which can differ from the cue. Row 69 includes
the two closing Markdown emphasis bytes beyond the CLI sentence.
The [dated amendments](amendments.tsv) extend repairs 5 and 69 into
the next sentence. The recount uses the original intervals for overlap
and the corrected decisions for the breakdown by operation.
The last field in the amendment file records any extra overlap with
technical findings in the following sentence as start, end and rule.
The rescan checks those overlaps against the original CLI output.

[Reminder results](prefix.gz) store a compressed JSON object with the
prefilter denominator, all rescanned pages and qualifying suggestions.
IDs here refer to the earlier remaining-page inventory. Each [judgment](prefix.tsv)
shows the proposed range and replacement even for rejected proposals.
The replacement can include the capitalized first letter of the
remaining sentence. A blank proposal deletes the range. All intervals
in both studies use zero-based UTF-8 bytes and exclusive ends.

## Review sequence

1. [Reserve the pages](https://github.com/stokaro/unswell/commit/fbee2a2b4680a9aecd87e4c2da5f7aa5baacaa41).
2. [Fix the patterns and draw](https://github.com/stokaro/unswell/commit/3b16b4ca82e1162efd9c527c3bb0baaa84f2814b).
3. [Record judgments before comparison](https://github.com/stokaro/unswell/commit/2ef4a25283cf6fcfae28bf1c1c2c41163771fc38).
4. [Plan the separate prefix test](https://github.com/stokaro/unswell/commit/1682b0c576059c0e8970ab615d45f6c6e860ee91).
5. [Record the second review](https://github.com/stokaro/unswell/commit/f74ad3c2acbb3e1a93a00b1de9dd6922547e8dc4).

## Rescan the sources

Build the CLI from [the measured revision](https://github.com/stokaro/unswell/commit/431ae937abb0c43a42163061231b78ecafcc5272)
and set `BIN` to its absolute path. Set `PTAH` to a checkout of
[the Ptah revision](https://github.com/stokaro/ptah/tree/a6e583533fb1babae8a15c852d1b9ceded5c3823).
For `CACHE`, follow the [contrast study](../2026-12-28-contextual-contrasts/README.md).
Use the exact raw bytes at the public URLs in its two result archives.
Name each file by its lowercase digest. Only MicrosoftDocs pages are
needed in that cache. The controlled tasks load from the repository's
[writing archive](../../../generation/studies/long-prose-v3/README.md).

```sh
work=$(mktemp -d)
python3 -B collect.py --ptah "$PTAH" --cache "$CACHE" --binary "$BIN" \
  --out "$work/stage.gz"
python3 -B select_rows.py --ptah "$PTAH" --cache "$CACHE" \
  --stage "$work/stage.gz" --show > "$work/first.txt"
python3 -B prefix.py --ptah "$PTAH" --cache "$CACHE" --binary "$BIN" \
  --stage "$work/stage.gz" > "$work/reminders.txt"
```

The collection script checks digests and compares Ptah sentence
coordinates with the [sentence study](../2026-12-28-semantic-repetition/README.md).
It retries incomplete batches in smaller groups to isolate errors.
The next two commands verify the committed results and print context
in review order. Use the complete source when the excerpt cuts across
a link, code block or paragraph. The study leaves the sources intact.
