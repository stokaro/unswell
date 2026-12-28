# How to reproduce the paragraph comparison

Want to check the counts without running the models?
Run these commands from this directory. The [recount](recount.py)
and its tests need Python 3.12 and the standard library only.

```sh
python3 -B recount.py
python3 -B -m unittest -q test_paragraphs
```

[The archive](scored.gz) holds gzip-compressed JSON lines, one per
inventory page. Each record identifies its part of the study. For each
available paragraph in the two ranking groups it gives the CLI paragraph
ID `q`, the half-open UTF-8 byte interval `[a,b)`, sentence IDs, disposition
and, if scored, four model values and the short-ending eligibility flag.
[The earlier archive](../2026-12-28-semantic-repetition/pages.jsonl.gz)
holds the corresponding paths, digests, sentence intervals and existing
findings. [The judgments](review.tsv) use the shuffled position, page,
paragraph, final sentence ID and final byte interval. An empty repair
means the recommendation is to keep the sentence.

## Bring the original inputs

Use the [previous setup instructions](../2026-12-28-semantic-repetition/REPRODUCE.md)
for the CLI, pinned model downloads and thread settings. The same
Go sources produced the CLI. Set `PTAH` to the root of the
[Ptah snapshot](https://github.com/stokaro/ptah/tree/a6e583533fb1babae8a15c852d1b9ceded5c3823).
All scores were computed locally on Linux x86-64 using Python 3.12.14,
NumPy 2.3.5, ONNX Runtime 1.22.1 and tokenizers 0.21.4.

```sh
python3 -B recount.py --root "${PTAH:?}"
python3 -B sheet.py --root "$PTAH" --context 160 1 2
```

The first command verifies the pinned sources and checks paragraph
eligibility again using archived boundaries. The second prints the
first two review passages. Omit the numbers to read the whole sheet.
The arrow marks the start of the final sentence. The review used a
short initial context with longer excerpts where needed.

## Rebuild the rankings

Set `OUT` to an existing scratch directory and `MODELS` to the model
directory. Use fresh output filenames.

```sh
python3 -B paragraphs.py --binary /tmp/unswell --root "$PTAH" --out "${OUT:?}/groups.gz"
python3 -B score.py --root "$PTAH" --models "${MODELS:?}" \
  --groups "$OUT/groups.gz" --out "$OUT/scored.gz"
cmp scored.gz "$OUT/scored.gz"
```

[The script](paragraphs.py) checks each file hash. It also checks that
the sentence spans match those from the last study. It requires the first and last
sentence to cover the paragraph boundaries exactly. Only whitespace may
separate consecutive sentence spans. The structural filter rejects
blank lines, block markers, standalone tags, table-like syntax, closing
questions, final prompts ending in a colon and exact token repetitions.
It collapses whitespace and removes Markdown link destinations.

[The scorer](score.py) builds two batches per page. For each eligible
paragraph MiniLM encodes the first, penultimate and last sentences.
DeBERTa receives two ordered pairs with the same closing claim. One
premise is the opening sentence. The other joins every earlier sentence
with a space. The tokenizer limits are 256 tokens for a vector input
and 512 for an inference pair, including special tokens. The script
excludes the whole paragraph if any input is too long.

The previous model wrapper sorts each batch by token count, evaluates
up to 16 inputs at a time and restores the original order. Scores are
rounded to seven decimal places. Quantization can depend on CPU and
batch composition. If the gzip bytes differ, compare decompressed JSON
and then check the ordered paragraph keys before reusing any judgments.

## Inspect a local document

```sh
python3 -B inspect_page.py --binary /tmp/unswell --models "$MODELS" \
  --method prefix --limit 3 "$PTAH/docs/site/src/content/docs/operate/advisory-source.md"
```

The script prints the context, ending, source line and byte range.
Choose `adjacent`, `opening`, `first`, `prefix` or `short` in the
order described in [the plan](DESIGN.md). A local file has no review
history, so the script keeps previously exposed examples too.
Read the surrounding section before deciding on an edit.

## Check the missed endings

```sh
python3 -B audit.py
python3 -B sheet.py --root "$PTAH" --context 180 --audit 23 40
python3 -B audit.py --root "$PTAH" --models "$MODELS" > "$OUT/known.json"
cmp known.json "$OUT/known.json"
```

[The audit](audit.py) joins the reserved decisions from the first review
to the [remaining judgments](audit.tsv) and checks coverage. Passing
both paths reruns the two known cases in [the separate replay](known.json).
Each array gives a one-based rank on the page and the number of eligible
paragraphs for that method. [The proposed edits](edits.tsv) give byte
ranges on the original pages, excluding any surrounding whitespace.
Reflow the paragraph after deletion. The item number is local to the
TSV named in the phase column.
