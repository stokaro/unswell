# Which transitions stand out in articles?

We tested two additions to [style markers](../../../../docs/style-markers.md).
One highlights **different transitions** at the start of nearby sentences.
The other points to a phrase that interprets the event, such as “highlights
the importance of.” Codex selected the patterns and reviewed the examples.

| Collection | Pages with a new mark | Pages that gained their first article mark |
| --- | ---: | ---: |
| XSum originals | 1/600 | 1 |
| XSum rewrites | 91/2,400 | 31 |
| OpenWebText originals | 3/600 | 3 |
| OpenWebText rewrites | 91/2,400 | 62 |
| Historical engineering posts | 3/146 | 3 |
| Technical documents | 0/38 | 0 |
| Generation from technical briefs | 4/228 | 2 |
| Edits of technical documents | 1/227 | 1 |

In all eight comparisons of the same articles, more versions gained a
new mark than lost one. [Full counts](RESULTS.md) include those pairs,
the earlier markers, each new kind and results by length. “Added” counts
pages with neither an earlier article phrase match nor another earlier
article marker. We set aside reply openings and offers throughout.
[The offline recount](report.py) also checks every earlier source hash,
word count, completion status and marker count. All 6,644 records agree.

## How to read the comparison

The [plan and amendment](PROTOCOL.md) describe the switch of collections.
We used the Reuters groups of [Ghostbuster](https://github.com/vivek3141/ghostbuster-data)
(CC BY 3.0) for [discovery](https://github.com/stokaro/unswell/actions/runs/52157780782).
The raw search counts pages once per candidate. We inspected one to three
opening words and a small set of constructions. Individual openings often
reflect a topic or a publication's style. We chose the patterns by hand.

After [freezing the code](https://github.com/stokaro/unswell/commit/59cdbbb0583c5a6517850fad977df45321342567)
we ran the [public checker](https://github.com/stokaro/unswell/actions/runs/52158673390)
on [ARB](https://huggingface.co/datasets/giper45/ARB-Dataset) H2L rewrites.
The four versions of each source share content. At least one version had
a new mark for 71 of 600 XSum sources and 72 of 600 OpenWebText sources.
The corresponding 95% Wilson intervals are 9.49–14.66% and 9.64–14.84%
if source articles are independent. Those rates give each article four
chances to match. They cannot be compared directly to a single original.

Of 182 marked rewrites, 173 had a transition pair and ten had a phrase
about significance. One had both. Eight source articles account for the
ten phrase matches. Only five of those ten versions had no other article
marker. We retain this rare pattern as a descriptive reading aid.
Longer texts give more chances to match. The new markers occur in eight
of 753 rewrites below 150 words and 51 of 895 with at least 300 words.

In [long prose v3](../../../generation/studies/long-prose-v3/README.md)
one technical response was incomplete at generation. Five of 151 blog
pages failed to parse completely. Both omissions are outside the respective
denominators. The new markers stay below 5% in each historical group.
The full set still marks two of 38 historical technical documents. Both
already had list markers. This result gives little help on light edits.

## What the three engineering posts say

Codex reviewed the matched passages in all three historical posts.
Each gives a reason to keep the wording. We would leave them unchanged.

- [Kubernetes Dashboard](https://github.com/kubernetes/website/blob/26a9496c23d59c5a29a19959ba0c35b5775033bc/content/en/blog/_posts/2021-03-09-The-Evolution-of-Kubernetes-Dashboard/index.md#L36)
  moves from current resource support to another feature in progress.
- [Prometheus](https://github.com/prometheus/docs/blob/9f705a7423f1f6e76ddf2501cad4f9506e7993a7/content/blog/2021-11-16-agent.md)
  uses transitions to explain how its design affects deployment.
- [Vitess](https://github.com/vitessio/website/blob/34503653c7776745447dbba7c0df8ed5856ff362/content/en/blog/2022-09-12-vitess-group-replication.md#L11-L13)
  distinguishes MySQL's available mechanisms from the subset Vitess supports.

These counts describe how much text a reader would inspect. Source metadata
cannot tell us which passages need revision. The markers carry no penalty,
model attribution, authorship probability or suggested edit.

## Replay

Run `make check-article-transitions` offline from the repository root.
For a fresh measurement use Python 3.11 or later with DuckDB 1.4.3,
Go 1.27.5, and a new scratch directory outside the checkout. The
[previous study](../2026-12-27-style-markers/README.md) lists the
source revisions and download commands. Put `ghost.tar.gz` for discovery
and `arb.parquet` for confirmation in that directory. Set `work` to its
absolute path. The source checksums are pinned in the loaders.

```sh
study=research/origin/runs/2026-12-27-article-transitions
prior=research/origin/runs/2026-12-27-style-markers
python3 -B "$study/discover.py" "$work/ghost.tar.gz"
python3 -B "$prior/blogs.py" "$work"
python3 -B "$prior/articles.py" "$work"
cp "$prior/scan.go.txt" "$work/scan.go"
go build -o "$work/scan" "$work/scan.go"
cat "$work/articles-dev.jsonl" "$work/articles-test.jsonl" > "$work/sample.jsonl"
"$work/scan" < "$work/sample.jsonl" > "$work/measurements.jsonl"
python3 -B "$study/report.py" "$work/measurements.jsonl" > "$work/results.md"
diff -u "$study/RESULTS.md" "$work/results.md"
```
