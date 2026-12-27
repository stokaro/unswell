# Which expressions recur when models rewrite articles?

How often do two phrases that report what someone said appear close
together? We found such pairs on 336 of 1,200 rewrites of XSum news
articles and on none of the 300 originals in the confirmation set.
The gap varied across news collections. We rarely saw these pairs in
edits of technical writing.

Read the [plan and amendments](PROTOCOL.md), [complete tables](RESULTS.md)
and [product decision](../../../../docs/adr/0069-local-style-markers.md).
Codex conducted the study and checked the examples. The group names come
from source metadata. No reader labeled prose or judged whether a change
would improve it.

## Articles first

We used 300 news articles and 300 web articles for discovery, then the
same counts of different articles for confirmation. Each had four rewrites
in the H2L regime of ARB. The split holds the source fixed across versions
and keeps all versions on the same side. Earlier Unswell work used these
collections for other measurements.

| Confirmation group | Original pages marked | Model versions marked |
| --- | ---: | ---: |
| XSum news | 1/300 (0.33%) | 482/1,200 (40.17%) |
| OpenWebText | 2/300 (0.67%) | 219/1,200 (18.25%) |
| Ghostbuster Reuters | 8/1,000 (0.80%) | 34/1,000 Claude (3.40%), 284/1,000 GPT (28.40%) |

These totals omit conversational openings and offers. The four versions
per source share facts. They are dependent observations. In ARB, each of
the four generators increased prevalence in both domains. See the counts
of articles that gained and lost marks for each generator. The Ghostbuster
rows use independent cohort counts. A shared path alone cannot establish
a paired rewrite. Differences in paragraph breaks, instructions, length,
topic and generation date can all change the figures.

Three of 146 historical engineering posts had a mark. Five more did not
parse completely as Markdown. Two of 38 historical technical documents
(5.26%) had a mark, exceeding the planned 5% review-load target. Both
were lists. They illustrate a useful convention in documentation.
Technical edits frequently inherited the structure. In the 455 completed
technical outputs we found few clusters of article phrases. Readers should
expect low sensitivity to light edits. None of these rates measures the
fraction of text written by a model or the fraction needing an edit.

## How we chose the patterns

The [article search](discover.py) ranks sequences of one to three words
within runs of letters, apostrophes and spaces. Count each expression at most
once per document. Require ten rewrite hits pooled and an increase over
the original count in at least three generators **in each domain**.
For each domain divide the mean rewrite count plus one by the source
count plus one. Take the smaller ratio. Among candidates at or above
three, we selected 18 reporting expressions and 17 about purpose, change,
consequence and emphasis. We omitted topic words such as “expenses” and
terms that reflect a spelling convention. Selection was exploratory.

The [selection table](selection.tsv) gives the underlying counts. For
example, “stated that” occurs in one XSum development source and 53 to
105 versions per generator. The checker still requires a second, distinct
expression nearby. “The plan aims to enhance access” cannot supply two
nonoverlapping expressions. Paragraph and code boundaries limit the window.
The [examples](../../../../style_markers_test.go) cover markup, repetition,
numbers, negative controls and mapped byte ranges.

A separate search on 4,344 Arena replies and 4,683 Dolly answers looked at
word frequency, the first and last phrases, unusual spacing, dashes,
transitions, questions and lists. Remove backtick code and count runs of
ASCII letters. We chose 17 modifiers with at least ten hits and at least
three times the token frequency in Arena, adding one to each word count
before dividing by total tokens. We require two different modifiers in a
sentence. Several conventional transitions were more frequent in Dolly.
Typography already has separate checks, including `format.hidden-character`.
The positional and list patterns are hand-written hypotheses. A generic
count alone also appears in human answers.

We froze the matcher and controls in Git before computing confirmation
counts. All scans use the public engine with identical Markdown input
settings. There is no generator, date or source identifier available to the
matcher. A document can have several kinds, and a single observation is
weak evidence. These descriptive comparisons involve many candidates and
lack independent editorial labels. The plan's 5% target is a check on
reading load, with no claim of statistical significance.

## Transfer beyond articles

- On the second reply sample, an invitation to continue occurred in 142
  of 1,230 Claude answers, 111 of 720 completed OpenAI answers and one
  of 4,648 Dolly answers. Neither that invitation nor a rare adjective
  identifies a provider. The specific counted promises produced no hits
  in this confirmation sample. Lists account for much of the difference
  between reply groups. Dolly and Arena differ in prompts and format.
- On the same 1,187 HC3 questions, 11 ChatGPT answers and no first human
  answers had a mark. The large Arena contrast transfers poorly.
- Among 5,955 cleaned PRs from 2021 there were no marks. Among the 5,040
  recent comparison PRs, 94 of 95 marked pages had a list run. All 52
  hits in 734 agent PRs came from lists. The two disclosure samples
  yielded 0 of 114 and 10 of 506. Work on a change and authorship of the
  description can differ. The year alone supplies no label.

## What other projects measure

| Project inspected | Method | Implication for Unswell |
| --- | --- | --- |
| [SynthID Text](https://github.com/google-deepmind/synthid-text/tree/e674f6dbfebb5a08a117c4be83207ed598a80528) | Participating generation with a statistical or learned detector | No basis for verifying that scheme in arbitrary prose |
| [MarkLLM](https://github.com/THU-BPM/MarkLLM/tree/55218a9f9783ad71b64d0c6a0006201b1fcf9d7d) | Scheme-specific detectors and visualizations of token evidence | Separate visible evidence from any decision about origin |
| [GLTR](https://github.com/HendrikStrobelt/detecting-fake-text/tree/fdf7de9396d12156e52d751c36d35ca48d1c1b9a) | Colors words by rank under a reference model | Local highlights are useful, reference predictions require a model |
| [GPT-2 output baseline](https://github.com/openai/gpt-2-output-dataset/tree/b76f67c651fea691b37abe01a6de762bc43330e7) | TF-IDF word and bigram features with logistic regression | Look for repeated sequences, test transfer and keep locations |
| [Ghostbuster](https://github.com/vivek3141/ghostbuster) | Combines model statistics and evaluates across genres | Separate news, replies and technical writing |
| [SlopTrim](https://github.com/seyedehsanhadi/sloptrim/tree/4ad3d386aa6129095dd61214c9ccaef8d21399d6) and [SniffTest](https://github.com/DanRWilloughby/snifftest/tree/3db51a7db644b7cc5a6e9486abf4e6186bd58989) | Local surface patterns, with advisory treatment or optional further review | Keep the local evidence readable without a hosted judgment |

We inspected these approaches and used no external detector code or model in
the product. The term “watermark” can also mean a signal inserted at
generation time. The present study observes habits without inferring intent.

## Recount or reproduce

`make check-style-markers` verifies the digest of the decompressed record,
checks the split and counts, recomputes every table offline and tests corrupt
records. It needs Python 3.10 or later. No raw external text is stored here.
The record has group, source coordinate or opaque ID, text digest, extracted
length, per-kind counts and scan status. It cannot establish that the source
labels are correct.

For a new measurement, use an empty private work directory and install
DuckDB 1.4.4 for Python. Respect the terms of each dataset. The download
script pins the [Arena](https://huggingface.co/datasets/lmarena-ai/arena-human-preference-140k),
[Dolly](https://huggingface.co/datasets/databricks/databricks-dolly-15k) and
[HC3](https://huggingface.co/datasets/Hello-SimpleAI/HC3) snapshots.
Arena uses the final answer on side A, English non-code conversations, one
eligible answer per session, irrespective of winning. Keep 20 to 500
whitespace words in Arena and Dolly and deduplicate exactly. The shard split
does not ensure different prompts. HC3 uses the first answer on each side.

[ARB](https://huggingface.co/datasets/giper45/ARB-Dataset) uses the
[earlier split](../2026-11-08-arb-transfer/README.md).
The [Ghostbuster data repository](https://github.com/vivek3141/ghostbuster-data)
supplies the Reuters groups under its CC BY 3.0 terms. We sampled common paths
by hash and computed counts. [Blog coordinates](../../../reviews/2026-11-15-style-guide-text/)
and [technical inputs and outputs](../../../generation/studies/long-prose-v3/)
are pinned in this repository. We omit one unfinished generation.
The [previous PR study](../2026-12-27-pr-descriptions/README.md) explains how
to obtain its private response cache. Live GitHub retrieval can change. The
offline recount does not require that cache.

Run from the root with `work` and `pr_cache` set to absolute paths.

```sh
study="$PWD/research/origin/runs/2026-12-27-style-markers"
(cd "$work" && bash "$study/fetch.sh" && sha256sum -c "$study/inputs.sha256")
curl -fsSL https://huggingface.co/datasets/giper45/ARB-Dataset/resolve/e03387f3d53efcaec9ca068c8e902e5f55611fe9/data/arb.parquet -o "$work/arb.parquet"
curl -fsSL https://codeload.github.com/vivek3141/ghostbuster-data/tar.gz/86ebd72590556a81622986fab736ab9227a948af -o "$work/ghost.tar.gz"
echo "65312a43a6a07cbaa9346641281cf695afba4918de4eb7a4fb14f4498a87fe0f  $work/ghost.tar.gz" | sha256sum -c -
python3 -B "$study/inputs.py" "$work"
python3 -B "$study/blogs.py" "$work"
python3 -B "$study/articles.py" "$work"
python3 -B "$study/transfer.py" "$work"
python3 -B "$study/transfer.py" "$work" "$pr_cache"
python3 -B "$study/selection.py" "$work" | diff - "$study/selection.tsv"
cp "$study/scan.go.txt" "$work/scan.go"
go build -o "$work/scan" "$work/scan.go"
for set in articles-dev articles-test news dev confirm prs; do
  "$work/scan" < "$work/$set.jsonl" > "$work/$set.out"
done
```

In a disposable checkout, `python3 -B "$study/verify.py" --archive "$work"`
regenerates the record and tables and prints the digest. Compare the digest
with the one in `verify.py`. Incomplete pages stay visible as misses in scan
coverage and leave the prevalence denominators.
