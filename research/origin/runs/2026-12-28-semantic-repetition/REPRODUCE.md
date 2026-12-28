# Reproduce the Ptah repetition searches

## Recount without models

How many edits did each ranking find? Run these commands from this
directory in an Unswell checkout.
They need Python 3.12 and the standard library only.

```sh
python3 -B report.py
python3 -B -m unittest -q test_semantic
```

[The archive](pages.jsonl.gz) contains one JSON object per line in
inventory order. Each object identifies the source, split, digest and
report status. Complete reports include sentence IDs, one-based source
lines and zero-based UTF-8 byte intervals with the end excluded.
The `a` and `b` fields of a **pair** refer to sentence IDs on its page.
The same fields on a **sentence** give its byte interval. The pool holds
the nearby shortlist. [Distant](far.json) and [ending](endings.json)
scores use the same IDs. The ending file includes two development
examples that the recount excludes from all test results.

Use the review TSVs to look up each decision by page and sentence IDs.
The item number is the shuffled position within that review. The
recount checks the alignment of the lists and decisions. To recover a
passage, verify the page digest and read `raw[s["a"]:s["b"]].decode()`
for each sentence. [The inventory reader](corpus.py) does both.
The archive omits Ptah page bodies and model weights.

## Local setup for scoring

Build the CLI from [the tested revision](https://github.com/stokaro/unswell/tree/8de474941057640de6db3400d1daa38238370f56)
in a separate checkout with `CGO_ENABLED=0 go build -trimpath -o /tmp/unswell ./cmd/unswell`.
Set `PTAH` to the root of [the Ptah checkout](https://github.com/stokaro/ptah/tree/a6e583533fb1babae8a15c852d1b9ceded5c3823).
The script opens only the paths in the earlier inventory. Use absolute
paths. Keep downloaded models and generated reports outside this tree.

With an active Python environment, install the inference dependencies
and fetch the six files from the pinned Xenova revisions. Run the
following block in Bash with `MODELS` set to a new directory.

```bash
set -eu
python3 -m pip install numpy==2.3.5 onnxruntime==1.22.1 tokenizers==0.21.4
mkdir -p "${MODELS:?}"/{embed,nli}
fetch_model() {
  local name=$1 revision=$2 kind=$3 part
  for part in config.json tokenizer.json onnx/model_quantized.onnx; do
    curl -fLsS --retry 3 "https://huggingface.co/Xenova/$name/resolve/$revision/$part" \
      -o "$MODELS/$kind/${part##*/}"
  done
}
fetch_model all-MiniLM-L6-v2 751bff37182d3f1213fa05d7196b954e230abad9 embed
fetch_model nli-deberta-v3-base 80a99030ce45a69a39ea2a6f50756d03859ff521 nli
manifest="$PWD/models.sha256"
(cd "$MODELS" && sha256sum -c "$manifest")
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 RAYON_NUM_THREADS=2
```

Scoring runs locally. The original run used Linux x86-64, Python
3.12.14 and ONNX Runtime's CPU provider with three intra-op threads.
[MiniLM](https://huggingface.co/Xenova/all-MiniLM-L6-v2/tree/751bff37182d3f1213fa05d7196b954e230abad9)
uses masked mean pooling and unit vectors.
[DeBERTa](https://huggingface.co/Xenova/nli-deberta-v3-base/tree/80a99030ce45a69a39ea2a6f50756d03859ff521)
uses the entailment output at index 1 after softmax. Each tokenizer
must fit the sentence in 256 tokens including special tokens. Inputs
are sorted by length and batched in groups of up to 16 per page.
Dynamic quantization can change scores with batch composition or CPU.
Changing the candidate set can therefore shift a score for the same pair.
The original review always refers to the archived ranking.

## Try one file

```sh
python3 -B inspect_page.py --binary /tmp/unswell --models "$MODELS" \
  --mode ending --method vector --limit 3 \
  "$PTAH/docs/site/src/content/docs/inference/guides/migrate-a-live-table.md"
```

The tool prints the original sentences and their coordinates. Read the
surrounding paragraph before deciding what to keep. Choose `nearby`
with `--low` for nearby low-overlap pairs, or `distant` for the six
best long-range cosine candidates. The tool ranks within a page, so
a result can appear even when there is little similarity.

## Rescore all pages

Set `OUT` to a directory that does not exist yet. Run the stages in order.

```sh
python3 -B inference.py --binary /tmp/unswell --models "$MODELS" \
  --root "${PTAH:?}" --output "${OUT:?}"
python3 -B distant.py --models "$MODELS" --root "$PTAH" --run "$OUT"
python3 -B endings.py --models "$MODELS" --root "$PTAH" --run "$OUT"
for file in pages.jsonl.gz probes.json far.json endings.json; do
  cmp "$file" "$OUT/$file" || echo "Inspect differences in $file"
done
```

If only the gzip header differs, compare the decompressed lines.
A change to the review order or membership needs a separate review.
Never assign a previous decision to a different pair by position.
