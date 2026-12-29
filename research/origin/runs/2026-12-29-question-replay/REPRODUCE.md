# Replay the Ptah reading test

## Recount offline

How often did a correct answer disappear? From this directory in a
full Unswell checkout, use Python 3.12 and the standard library.

```sh
python3 -B audit.py
python3 -B audit.py --sheet
python3 -B -m unittest -q test_reading
```

[Questions](questions.tsv) include the minimum answer, the expected
effect on that answer after each cut, and a reason. The ID joins
[locations](locations.tsv) to the [answers](answers.jsonl). The first
37 IDs come from the [previous study](../2026-12-29-claim-evidence/README.md).
The other IDs pair the first and second sentences of a selected
paragraph, with suffixes `a` and `b`.

Each JSON line records a question ID, intervention, SHA-256 of the
exact UTF-8 prompt, raw answer, number of generated tokens and stop
type. The intervention is one of the following.

- `full` supplies the original passage.
- `target` omits the sentence that prompted the question.
- `other` omits its paired neighbor, only on the 33 reserved pages.
- `empty` asks the model to use its existing knowledge without a
  passage. This instruction allows guesses that the reading prompt
  discourages. It tests prior knowledge and cues in the question
  together.

The sheet replaces each unique question ID and raw response pair
with a short hash and shows only that hash, question, key and answer.
[Grades](grades.tsv) use that order. An identical answer to the same
question receives the same grade in every version. A right answer
satisfies the key. A partial answer leaves out a required point.
A wrong answer gives incorrect or conflicting information. An unknown
answer abstains. Only right counts as correct.

The output uses R for correct and X for all other responses. The first
letter is the original reading. RX is an observed loss. XR is a gain.
A cut can affect two questions. The per-deletion count gives priority
to any RX and marks a deletion unavailable when neither question had
a correct starting answer.

## Verify the source and edits

Use an absolute path for `PTAH` at
[the original snapshot](https://github.com/stokaro/ptah/tree/a6e583533fb1babae8a15c852d1b9ceded5c3823).
To rescan, build [the reference Unswell revision](https://github.com/stokaro/unswell/tree/431ae937abb0c43a42163061231b78ecafcc5272)
in a separate checkout with Go 1.27.5. Run
`CGO_ENABLED=0 go build -trimpath -o /tmp/unswell ./cmd/unswell`
at its root. Back here, run the following.

```sh
python3 -B passages.py --root "$PTAH"
python3 -B audit.py --root "$PTAH" --binary /tmp/unswell
python3 -B control.py --root "$PTAH"
```

`page` and `sentence` are IDs from the
[existing inventory](../2026-12-28-semantic-repetition/pages.jsonl.gz).
`line` counts from one. The context interval `[lo, hi)` and the
removal `[start, end)` refer to original UTF-8 bytes. The removal
includes one separator. For earlier examples the context spans the
paragraph and every cited fragment, extended to complete source
lines. The other pages supply only the selected paragraph. Whitespace
folds to a single space after removal for display and inference.
Rescans operate on full temporary files with the remaining bytes
untouched. Each deletion is rescanned once, including deletions
used for both questions.

Omit `--binary` to check the source and all prompt hashes without
running Unswell. The [word check](CONTROL.md) also needs the source.

## Regenerate answers

Use the official [Qwen3 4B GGUF revision](https://huggingface.co/Qwen/Qwen3-4B-GGUF/tree/bc640142c66e1fdd12af0bd68f40445458f3869b)
and [llama.cpp b7010](https://github.com/ggml-org/llama.cpp/releases/tag/b7010).
The run used the Ubuntu x64 archive on Linux x86-64, CPU backend
`icelake`, Python 3.12.14 and four CPU threads. Download the weights
and runtime into a new directory outside the checkout. Run this
block there in Bash.

```bash
set -eu
curl -fLsS https://github.com/ggml-org/llama.cpp/releases/download/b7010/llama-b7010-bin-ubuntu-x64.zip -o llama.zip
echo "d787e3926fde2451362b9d20786b7d13ed1a7f3dd63be0ef52e4e506814e18fb  llama.zip" | sha256sum -c -
unzip -q llama.zip
curl -fLsS https://huggingface.co/Qwen/Qwen3-4B-GGUF/resolve/bc640142c66e1fdd12af0bd68f40445458f3869b/Qwen3-4B-Q4_K_M.gguf -o model.gguf
echo "7485fe6f11af29433bc51cab58009521f205840f5b4ae3a32fa7f92e8534fdf5  model.gguf" | sha256sum -c -
export LD_LIBRARY_PATH="$PWD/build/bin"
build/bin/llama-server --offline -m model.gguf -ngl 0 -c 2048 -t 4 -tb 4 -np 1 --host 127.0.0.1 --port 18429
```

In another shell run the following from the study directory. Stop the
server when the run finishes.

```sh
OUT=$(mktemp -d)
python3 -B reader.py --root "$PTAH" --out "$OUT/answers.jsonl"
cmp "$OUT/answers.jsonl" answers.jsonl
```

[The client](reader.py) sends raw Qwen chat prompts with the empty
thinking block, a greedy decoder, a 48-token generation budget and
one request at a time. No previous exchange or answer key goes into
the prompt. The model weights and Ptah checkout stay local.
Hardware or runtime changes can change greedy outputs. Compare
prompts first and grade any new answers separately. The saved
grades apply only to the archived answers.
