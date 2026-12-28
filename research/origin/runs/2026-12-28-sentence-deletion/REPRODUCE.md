# Reproduce the sentence deletion study

## Verify the archived results

How many edits survive in each list? Run these commands from this
directory in the Unswell repository with Python 3.12. This step uses
only the standard library and the tracked files.

```sh
python3 -B outcomes.py
python3 -B openings.py
python3 -B -m unittest -q test_deletion
```

[Scores](scores.gz) contain one gzip-compressed JSON record per page,
in the order of the [reference inventory](../2026-12-28-semantic-repetition/pages.jsonl.gz).
Each page has an ID, a group assignment, paragraphs and technical
findings. Findings store byte start, byte end and rule ID for primary
and related locations. Each paragraph has a paragraph ID `q`, sentence
IDs in order and an eligibility status. Scored rows identify the
omitted sentence, its word count, distinct new word count, optional
filter reason, cosine similarity and entailment score. Development
pages have no model scores. [Pairs](pairs.json) store the separate
selection of openings and later sentences.

The three TSVs have independent item numbers starting at one. Their
zero-based half-open UTF-8 byte ranges cover the sentence plus one
separator. The overlap check uses the sentence alone. The tests
include invalid intervals and decisions, CRLF boundaries and a
multi-byte character before a cut.

## Read the original and the shortened paragraph

Set `PTAH` to an absolute path to the [pinned Ptah checkout](https://github.com/stokaro/ptah/tree/a6e583533fb1babae8a15c852d1b9ceded5c3823).
The source reader checks page hashes. Omit item numbers to display a
whole sheet. The last command also redraws the pairs and checks them
against the archive.

```sh
python3 -B ranking.py --root "$PTAH" --sheet review 66 107 156
python3 -B ranking.py --root "$PTAH" --sheet audit 42 133
python3 -B openings.py --root "$PTAH"
```

## Rescan the edits

Build the [tested Unswell revision](https://github.com/stokaro/unswell/tree/431ae937abb0c43a42163061231b78ecafcc5272)
in a separate checkout with Go 1.27.5. Run
`CGO_ENABLED=0 go build -trimpath -o /tmp/unswell ./cmd/unswell`
at its root. Return here and run the following commands. Each edit
uses a new temporary directory. The script checks the remaining
sentence sequence against the original and prints diffs for cuts.

```sh
BIN=/tmp/unswell
for sheet in review audit openings
do
  python3 -B replay.py --root "$PTAH" --binary "$BIN" --sheet "$sheet" --show
done
```

## Recompute the rankings

Follow the Python setup and six-file download in the
[previous inference study](../2026-12-28-semantic-repetition/REPRODUCE.md)
from that directory to use its model manifest. Keep the same `BIN`
as above. Return here with `MODELS` pointing to the model directory
and `PTAH` set as above. Leave generated reports outside the checkout.

```sh
OUT=$(mktemp -d)
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 RAYON_NUM_THREADS=2
python3 -B pages.py --root "$PTAH" --binary "$BIN" --out "$OUT/groups.gz"
python3 -B omit.py --root "$PTAH" --models "$MODELS" \
  --groups "$OUT/groups.gz" --out "$OUT/scores.gz"
cmp "$OUT/scores.gz" scores.gz
```

The run used Linux x86-64, Python 3.12.14, NumPy 2.3.5, ONNX Runtime
1.22.1 and tokenizers 0.21.4. The archived batch order matters for
quantized inference. Inputs run in length order in batches of up to
16 per page. The limits are 256 tokens for each MiniLM input and
512 for each DeBERTa pair, including special tokens. Scores are
rounded to seven decimal places. CPU and library differences can
change results. Compare the decompressed records if the binary
comparison fails. The review order refers to the original archive.
