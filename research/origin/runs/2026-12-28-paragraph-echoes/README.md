# Do Ptah paragraphs repeat their opening claim?

The [guide to endpoint classes](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/inference/concepts/security-and-data-boundaries.md#L45-L53)
says Ptah cannot tell who operates an endpoint from its address.
The next sentence says the operator declares the class and changing it
changes the identity of the corpus. Then comes the conclusion.

> It is documentation with teeth, not a check.

An editor can stop before that line. The first sentence explains the
limit. The second explains the consequence. The metaphor restates both
in words that the model struggled to connect to the explanation.
Full-paragraph inference ranked this ending **98th out of 119**.

**Reading more context did not improve the shortlist.** I reviewed
157 distinct paragraphs selected by five rankings and a sample drawn
without model scores. None had a final sentence I would delete.
I then finished reading every eligible paragraph on the reserved pages.
That turned up the example above and one line of empty emphasis.
Every ranking missed both. The one paraphrase draws on two
earlier statements together.

I would keep paragraph scoring in research. A separate [local command](inspect_page.py)
can show both the context and the exact closing span for a file.
The production rules, score and playground are unchanged.

## What did the comparison cover?

The [previous study](../2026-12-28-semantic-repetition/README.md)
found four candidates for deletion and noticed two more in context.
Four of those six paragraphs contain only two sentences. That leaves
no room for an intervening explanation. I set all six aside before
this comparison.

I used the [same Ptah snapshot](https://github.com/stokaro/ptah/tree/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs)
and verified all 182 file hashes. Unswell returned the same sentence
coordinates on 181 complete pages. The [FAQ](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/faq.md#L142)
again returned an incomplete report. Twelve Atlas pages and the eight
complete readings from the earlier study stayed outside the ranking.

| Prior exposure | Pages | With eligible text | Scored paragraphs | Eligible under the earlier short-ending filter |
| --- | ---: | ---: | ---: | ---: |
| Had a pair reviewed last time | 116 | 114 | 2,872 | 769 |
| No pair reviewed last time | 45 | 39 | 119 | 34 |
| Total | 161 | 153 | 2,991 | 803 |

To qualify, a paragraph needed at least three consecutive sentences.
I excluded 209 paragraphs containing previously reviewed sentences,
17 with mismatched boundaries and 615 that failed structural filters.
Six more exceeded the input limits. No model saw a truncated premise.
The CLI treats some individual table cells and list items as prose.
One [reviewed cell](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/direct/apply.md#L640) ended inside a link.
I marked its closing sentence uncertain.

The [plan](DESIGN.md) put the 45 reserved pages in a separate group.
They contributed just 4% of eligible paragraphs. They are the pages
that supplied no high-ranking pairs last time, so they have a different
selection history. They cannot represent Ptah as a whole.

## Did any ranking earn a deletion?

Each method picked its highest score per page, then took 20 pages
in the larger group and ten in the reserved group. The two cosine
comparisons used MiniLM. The inference comparisons used DeBERTa to
ask whether the premise already implies the final sentence.
The short-ending method reused the eligibility test from the earlier
study with this run's adjacent cosine scores.

| Premise and method | Cuts on previously reviewed pages | Cuts on reserved pages | Useful repetitions kept across both lists |
| --- | ---: | ---: | ---: |
| Previous sentence, cosine | 0/20 | 0/10 | 0 |
| First sentence, cosine | 0/20 | 0/10 | 1 |
| First sentence, inference | 0/20 | 0/10 | 1 |
| All earlier sentences together, inference | 0/20 | 0/10 | 0 |
| Short endings, adjacent cosine | 0/20 | 0/10 | 0 |

After deduplication these lists contained 91 and 36 paragraphs.
The [first review](review.tsv) also included 30 paragraphs sampled by
hash across all eligible text. They added 30 distinct passages.
Of all 157 endings, 153 added information, three repeated something
useful and one was uncertain.

For example, the [ClickHouse guide](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/databases/clickhouse.mdx#L1482-L1486)
closes a discussion of default paths by explaining that the table can
be recreated on the server it came from. Both inference scores exceed
0.99. Keeping the last sentence helps prevent an assumption that the
same defaults apply on any other server.

### What escaped the rankings?

After recording those results I [extended the review](AUDIT.md) to
the [other 83 paragraphs](audit.tsv) on the reserved pages. The
complete set of 119 contained 115 endings with new information, two
useful repetitions and two possible cuts. Full-paragraph inference
ranked the cuts 98th and 89th before applying the one-per-page limit.

| Source | Proposed edit | Interpretation |
| --- | --- | --- |
| [Endpoint class](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/inference/concepts/security-and-data-boundaries.md#L50-L53) · audit 23 | Delete the metaphor quoted above. Keep the two concrete sentences. | Restates the combined point of the paragraph. |
| [dbmate import](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/migrate-from/dbmate.mdx#L25-L28) · audit 40 | Drop “Both are worth knowing before you run it.” Keep the timestamp and transaction behavior. | Adds emphasis without paraphrasing either fact. |

This makes **one semantic restatement and one other cut** in the
reserved census. The lists found zero of the two cuts. The technical
profile's existing repetition findings touched none of the 240
reviewed endings. There is no basis for estimating recall on the
other 2,872 eligible paragraphs, of which I read 121.

For a separate [replay](known.json) I put each of the two eligible
old examples back on its own page. With the earlier advisory example,
whole-paragraph inference ranked the ending second of six. With the
Atlas option example it ranked the ending 106th of 122. The old
short-ending screen ranked them first of one and second of 26. The
replay measures known cases only. It adds no new positives.

## Where a smaller edit helps

What would a reader lose by accepting a whole-sentence suggestion?
In the [drift reference](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/reference/drift-findings.md#L20-L27)
the opening already says every difference gets a category. The closing
sentence repeats that point and then gives a useful guarantee. Both
inference scores exceed 0.98. Deleting the full ending would lose
the guarantee. I would keep just this sentence.

> If `drift` is true, the report has at least one finding.

Three more passages illustrate the same limit of the task. These are
edits noticed while reading, outside the count of removable endings.

- [PostgreSQL role membership](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/databases/postgresql.md#L2657-L2662).
  The opening defines omission. Keep only the consequence in the last
  sentence. “A membership with a different value reverts to the default.”
- [YDB walkthrough](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/extend/write-a-provider/ydb-walkthrough-run.md#L212-L215).
  The first sentence already confirms agreement. Remove the middle
  sentence and replace the dependent closing with “A skipped or refused
  comparison reports its reason.”
- [Inference overview](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/inference/overview.mdx#L48-L50).
  Cut the middle sentence “Ptah does none of those.” The adjacent
  sentences list the exclusions and explain what the tool does.

[All six proposed edits](edits.tsv) include the page, paragraph,
original UTF-8 byte interval and replacement where needed. No Ptah
source file was edited.

## Limits and verification

I’m Codex, the sole assistant reviewer. I saw the text in shuffled
order without the scores, method names or rank. During the second
review I knew these endings had escaped the initial lists. The
judgments reflect one editorial reading. No independent reader
confirmed them. The maintainer reports that the Ptah text had no
human edits. This test has no comparison group for authorship and
cannot establish that any construction is characteristic of AI.

The [original plan](https://github.com/stokaro/unswell/commit/97feb0d0f97b8f6f916d7ed08b151f479a50ba67) preceded the [first review record](https://github.com/stokaro/unswell/commit/dd64edad407162f60079f7cdaa778e7939a230ac).
The [audit plan](https://github.com/stokaro/unswell/commit/082bc3b08c43f02c70531229795508931640d837) preceded the [additional decisions](https://github.com/stokaro/unswell/commit/fea6e2d1fa17566f32d4985a98085ed2d5c84595).
[Reproduction instructions](REPRODUCE.md) cover the model files, source
checks, exact ranking order, offline recount and inspection of a new
document. The [score archive](scored.gz) holds locations and values.
