# Reproduce the claim review

## Recount from the repository

Which lists found each edit? From this directory in a full Unswell
checkout, run the following with Python 3.12. This step uses the
standard library and repository files only.

```sh
python3 -B report.py
python3 -B -m unittest -q test_evidence
```

[The archive](evidence.gz) has one gzip-compressed JSON record per
candidate in the order of the filtered [deletion inventory](../2026-12-28-sentence-deletion/scores.gz).
The pair `page` and `id` identifies the original sentence. A nonempty
`veto` excludes a candidate from the two filtered comparisons. The
first entry in `clauses` covers the whole sentence. Any following
entries are its parts. Each stores the original byte offsets `a` and
`b`, then pairs of remaining sentence ID and entailment score in
reading order. Ties use a [fixed hash order](evidence.py).

[Audit](audit.tsv) and [review](review.tsv) use the
[earlier labels](../2026-12-28-sentence-deletion/PROTOCOL.md).
Rows count from one per file. In [claims](claims.tsv), N and S
identify those two sheets. R, A and P refer to the earlier
[review](../2026-12-28-sentence-deletion/review.tsv),
[audit](../2026-12-28-sentence-deletion/audit.tsv) and
[opening pairs](../2026-12-28-sentence-deletion/openings.tsv).
The original labels stay frozen. A proposed cut with any gap or
rhetorical reservation falls outside the stricter set.

## Check the supporting words

Set `PTAH` to an absolute path to the
[pinned Ptah checkout](https://github.com/stokaro/ptah/tree/a6e583533fb1babae8a15c852d1b9ceded5c3823).
The reader checks source hashes. The report rebuilds the filters
and clause boundaries and prints each point with its source excerpts.
The last two commands display the review sheets without scores.

```sh
python3 -B report.py --root "$PTAH"
python3 -B evidence.py --root "$PTAH" --sheet audit
python3 -B evidence.py --root "$PTAH" --sheet review
```

All ranges use zero-based UTF-8 bytes with the end excluded. The
deletion includes one separator. The space-separated ranges under
`anchors` must lie entirely outside that removal. Each citation must
still yield the same bytes after shifting its coordinates. The
report folds whitespace for display. It calls a citation external
if any cited byte lies outside the paragraph's sentence range.
A range check alone cannot establish semantic support.

## Replay the edits and scores

Build the [tested Unswell revision](https://github.com/stokaro/unswell/tree/431ae937abb0c43a42163061231b78ecafcc5272)
in a separate checkout with Go 1.27.5. Run
`CGO_ENABLED=0 go build -trimpath -o /tmp/unswell ./cmd/unswell`
at its root. Back here, rescan each of the 242 shortened pages
individually in a temporary directory.

```sh
python3 -B report.py --root "$PTAH" --binary /tmp/unswell
```

Follow the [model setup](../2026-12-28-semantic-repetition/REPRODUCE.md)
from that directory with `MODELS` pointing outside the checkout.
The new scoring pass uses the pinned quantized DeBERTa model.
The paragraph and combined baselines come from the
[previous scoring run](../2026-12-28-sentence-deletion/REPRODUCE.md).
Return here to recompute the new scores.

```sh
OUT=$(mktemp -d)
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 RAYON_NUM_THREADS=2
python3 -B evidence.py --root "$PTAH" --models "$MODELS" --out "$OUT/evidence.gz"
cmp "$OUT/evidence.gz" evidence.gz
```

The original run used Linux x86-64, Python 3.12.14, NumPy 2.3.5,
ONNX Runtime 1.22.1 and tokenizers 0.21.4. The CPU session uses
three intra-op threads and one inter-op thread. The model receives
pairs in length order in batches of up to 16 per page, with no
truncation. Scores round to seven decimal places. Hardware, batch
order and library versions can change the results. Compare the
decompressed records if the binary comparison fails.
