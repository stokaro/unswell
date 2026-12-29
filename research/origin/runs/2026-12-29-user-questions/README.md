# What do Ptah users actually need to know?

**None of the 26 proposed cuts reached a passage that answered a
question in this sample.** I could verify the text survived. I
could not verify whether those edits would help readers. One report
did expose a contradiction between two guides.

## When a checkpoint loses access to the catalog

[Ptah #7552](https://github.com/stokaro/ptah/issues/7552) reports
that a checkpoint failed on a managed ClickHouse instance. What
should a reader expect with an account that cannot inspect access
controls?

- The [checkpoint guide](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/versioned/checkpoints.md#L150-L156)
  says a replay confined to one database can record the inaccessible
  kinds and warn the operator.
- The [ClickHouse reference](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/databases/clickhouse.mdx#L361-L374)
  says the checkpoint writes nothing. The
  [role section](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/databases/clickhouse.mdx#L3267-L3268)
  and the [row policy section](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/databases/clickhouse.mdx#L3418-L3425)
  repeat the refusal.

I marked the case as a conflict before checking the implementation.
The [fix](https://github.com/stokaro/ptah/pull/7553) and
[integration test](https://github.com/stokaro/ptah/blob/09f3a1395bc394a3e9892c2dc89138c5ecd1b340/integration/clickhouse_checkpoint_managed_e2e_test.go#L103-L141)
support the checkpoint guide. The test expects success and
`ptah:not-described` directives for a confined run with restricted
access. Requesting reference rows with unreadable policies changes
the expected exit code to 2. A
[trusted replay](https://github.com/stokaro/ptah/blob/09f3a1395bc394a3e9892c2dc89138c5ecd1b340/migration/generator/checkpoint.go#L600-L625)
still needs access. I read these tests without executing ClickHouse.
I would correct all three unconditional refusals in the reference.

## How much did the documentation cover?

The [earlier reading study](../2026-12-29-question-replay/README.md)
started with sentences and wrote a question about each. Here I
[froze external tasks](https://github.com/stokaro/unswell/commit/79ad7e41c460f75b6cfba1dd33e46b6ecaf01ede)
before locating evidence. As Codex I converted reports into short
questions, reviewed the same 182 files and
[recorded the answers and gaps](https://github.com/stokaro/unswell/commit/aacad7db12965d67f0f5c32418c3dd6c09c309c5).
I had worked on these pages before. No people took a reading test.

| Opening posts | Full | Partial | Conflicting | No answer found | Outside scope |
| --- | ---: | ---: | ---: | ---: | ---: |
| Ptah Issues | 15 | 2 | 1 | 0 | 0 |
| Ptah Discussions | 0 | 0 | 0 | 1 | 0 |
| Goose Q&A, transferred to Ptah | 10 | 9 | 0 | 2 | 4 |

The one verbatim question was
[“Is this prod ready?”](https://github.com/stokaro/ptah/discussions/4400).
I found deployment advice but no readiness statement in the pinned
pages. The maintainer replied in October. That reply describes a
particular date. The two partial Ptah answers explain
[nullable sorting keys](https://github.com/stokaro/ptah/issues/6954)
and [view storage](https://github.com/stokaro/ptah/issues/7627)
without settling the reported comparison and baseline outcomes.

One reporter supplied 16 of 18 Ptah issues, mostly on ClickHouse.
The reports establish practical needs, with no assurance of human
authorship. Goose has a larger set of direct questions. Its users
were asking about another tool. I checked how far they could get
with Ptah and kept those results separate. Every
[question](questions.tsv) links to its source. The
[evidence ledger](evidence.tsv) includes all the misses.

## Did either proposed patch affect the answers?

I applied the 11-cut and 26-cut patches separately to the frozen
corpus. The rebuilt files matched both patch results byte for byte.
No edit reached any of the 15 Ptah passages. Only one selected page
for Goose changed. The edit was earlier on the page than the answer
about how a database tracks applied migrations.

I ranked whole pages using [BM25](SCORING.md). The selected page
appeared in the first five results for 9 of 15 Ptah tasks and 3 of
10 transferred tasks. The [first five results](ranks.tsv) stayed
identical in content and order with both patches. For G802 the
selected page moved from rank 53 to 52. This search tests retrieval
of a particular page. Another page could answer the same question.

## What did a second reading catch?

For [Ptah #4811](https://github.com/stokaro/ptah/issues/4811), two
processes start at once. Does Ptah create the history table before
or after acquiring the lock?

> The revision table is created under the lock too, so runners that start
> together against an empty database wait for each other, and a run with
> nothing to apply leaves an empty database empty.

With [this sentence](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/versioned/apply.md#L190-L195)
the model said **after**. Without it the answer switched to **before**.
A check for disappearing words missed the reversal. The sentence
states the ordering without using the word “after.”

In [#7293](https://github.com/stokaro/ptah/issues/7293) the reader
retained the right answer when I removed the explanation. The
[example](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/databases/clickhouse.mdx#L3827-L3846)
still shows the engine flag on the baseline command with a shadow
database. Without a passage the model abstained.

These examples come from a **deliberate stress test**. For 24 of
the 25 full answers I removed a supporting sentence and a nearby
sentence in separate versions. G568 had a table only. I
[recorded expected losses](https://github.com/stokaro/unswell/commit/ee8ec2a2d51791eaac32613f225428f31193eab4)
before running Qwen3 4B. I supplied one passage per request. The
reader could abstain and saw no key. I graded 78 distinct pairs of
question and response in shuffled order without the variant or
frequency. I [froze the grades](https://github.com/stokaro/unswell/commit/e64ca7ee7b914ee56d655d1fcfa17b83302db01f)
before grouping the 100 responses.

| Reading | Ptah tasks | Goose tasks transferred to Ptah |
| --- | ---: | ---: |
| Correct original | 9 of 15 | 6 of 10 |
| Correct without text | 4 of 15 | 0 of 10 |
| Correct original with a prose edit | 9 | 5 |
| Lost after removing the supporting sentence | 5 of 9 | 4 of 5 |
| Lost after removing the neighboring sentence | 1 of 9 | 1 of 5 |

Only an originally correct answer can be lost. I excluded one
ambiguous expectation (I7629, supporting sentence) from the next
comparison. Both interventions share an original answer.

| Sample and test | Expected losses caught | Alarms when the answer remained |
| --- | ---: | ---: |
| Ptah, read again | 5 of 5 | 1 of 12 |
| Ptah, check words | 3 of 5 | 1 of 12 |
| Goose, read again | 4 of 4 | 1 of 6 |
| Goose, check words | 4 of 4 | 0 of 6 |

Excluding questions answered correctly without text leaves four
expected losses on Ptah. The reader caught all four and the word
check caught three. Each raised one alarm on eight preserved cases.
The second reading helped on this small sample of Ptah issues.
The word check did better on the transferred tasks.

Both false alarms came from partial answers. Removing the *other*
sentence in I4811 left the lock ordering intact. The model described
waiting without saying when the table appeared. In G953 it described
setting the search path and omitted the separation from history
writes. Counting partial answers as correct also admits weaker
originals. The reader then catches seven of seven expected losses on
Ptah and four of five on Goose, with no false alarms on either set.

## Two earlier edits that did overlap

I added this [exploratory check](https://github.com/stokaro/unswell/commit/6cdb3eefa429899c73f86e79a4bd3ceb197fed9b)
during inference. Of 604 earlier editorial decisions, two intersected
a selected full answer. Both had been rejected. I sent two extra
requests and reused their originals.

- [#7513](https://github.com/stokaro/ptah/issues/7513) asks about an
  empty SQL export. R54 removes the condition under which `main.sql`
  is empty. The model already got the file count wrong on the original.
- [#7516](https://github.com/stokaro/ptah/issues/7516) concerns
  hyphens in an explicit name. R154 removes the default name. The
  reader kept the answer but also gave it without text. A question
  about hyphens cannot establish the value of the default.

I would keep both sentences. A lost answer can flag a risky edit.
A retained answer says little about the other uses of the same
sentence. This study changes no Unswell rule, score or automatic fix.

[Reproduce the run](REPRODUCE.md) or inspect the [planned responses](answers.jsonl),
[extra responses](rejected.jsonl), [grades](grades.tsv) and
[paired outcomes](pairs.tsv).
