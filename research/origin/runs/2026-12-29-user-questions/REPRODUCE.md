# Check the external task study

From this directory in a full Unswell checkout, Python 3.12 with its
standard library can recount the archived results.

```sh
python3 -B task_results.py
python3 -B task_results.py --sheet
python3 -B -m unittest -q test_tasks
```

The [source list](questions.tsv) identifies each public post by its
URL and opening text digest. [Selection rules](DESIGN.md) describe
the searches. To check a digest, join the API title and body with a
single newline, normalize CRLF to LF and take SHA-256 of the UTF-8
bytes without trimming. Use REST issue fields or GraphQL Discussion
fields. Goose used the Q&A category `DIC_kwDOAyHt9s4B-wdA`. No
comments or author names are needed to run the experiment.

## Check the evidence against Ptah

Point `PTAH` to an absolute path at
[the frozen Ptah revision](https://github.com/stokaro/ptah/tree/a6e583533fb1babae8a15c852d1b9ceded5c3823).
The [page inventory](../2026-12-27-wording-highlights/pages.csv)
pins the SHA-256 of every file with the prefix `current/`.

```sh
python3 -B trial.py --root "$PTAH"
python3 -B task_results.py --root "$PTAH"
```

The first command prints prompt digests. The second reconstructs
every request, recomputes [lexical retrieval](ranks.tsv) and the
[word and reading comparisons](pairs.tsv), and checks them against
the archive. Without the source it reuses the saved word differences
and ranks. To regenerate both tables in a scratch checkout, add
`--write-tables` to the second command.

- [Evidence](evidence.tsv) uses inclusive line numbers starting at one
  under `docs/site/src/content/docs/`. A partial answer has a relevant
  passage with a missing requirement. A missing answer means I found no
  adequate passage. Neither establishes that the feature is absent.
- [Edits](edits.tsv) use half-open UTF-8 byte intervals in the original
  page. I selected spans from the earlier
  [sentence inventory](../2026-12-28-semantic-repetition/pages.jsonl.gz).
  For G988 I marked the two sentences by hand because that page had
  an incomplete scan. G568 has only a table. Each omission changes the
  reader's excerpt, leaving other words and their order intact.
  Whitespace collapses to single spaces for the reader.
- The two previous patches come from the earlier
  [locations](../2026-12-29-question-replay/locations.tsv) and
  [grades](../2026-12-29-question-replay/grades.tsv). Each applies to
  the original corpus independently. Search indexes raw Markdown,
  including code and front matter. The reader always gets the chosen
  passage directly. Identical versions share one response.
- [The supplementary lookup](rejected_edits.py) checks five review
  files and selects the two rejections that intersect those passages.
  [Scoring](SCORING.md) separates this analysis from the initial test.

## Run the reader again

Start the [same offline server](../2026-12-29-question-replay/REPRODUCE.md#regenerate-answers).
Use the pinned Qwen3 4B Q4_K_M weights, llama.cpp b7010 and the same
four CPU threads. The Python client imports the earlier greedy decoder,
prompt template and 48-token budget. No grades, keys or prior conversation
go into a request. Run these commands from this study directory.

```sh
OUT=$(mktemp -d)
python3 -B trial.py --root "$PTAH" --out "$OUT/answers.jsonl"
python3 -B rejected_edits.py --root "$PTAH" --out "$OUT/rejected.jsonl"
cmp "$OUT/answers.jsonl" answers.jsonl
cmp "$OUT/rejected.jsonl" rejected.jsonl
```

A different runtime or CPU can change the replies. Grade any new
answers separately. The [grade sheet](grades.tsv) joins a question ID
and exact response through the earlier
[grading key](../2026-12-29-question-replay/audit.py). This deduplicates
answers within a task. The first 16 hex characters of the digest order
the grading sheet without showing the arm or frequency.

`full` is the original reading. `empty` explicitly allows prior knowledge.
`focus` and `near` remove the chosen evidence sentence and a neighboring
one in separate readings. For the reported matrices the four counts
are true positives, false negatives, false positives and true negatives
for a lost answer. Only a correct original and a definite expectation
qualify. The word check flags any distinctive word in the correct
original response that vanishes from the text, using the
[earlier definition](../2026-12-29-question-replay/CONTROL.md).
