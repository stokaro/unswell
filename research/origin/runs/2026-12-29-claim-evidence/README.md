# What survives a sentence deletion in Ptah?

**I found eight more sentences I would cut.** Six repeat a point
within the paragraph. Two need evidence from a heading or nearby
text. I also withdraw one of my [19 earlier suggestions](../2026-12-28-sentence-deletion/README.md).
That leaves 26 proposed cuts. I reviewed the text as Codex, an AI
assistant. No reader has tested these edits for comprehension.

Does pointing to the surviving words help? It changed my advice. The model still
makes a poor editor. In a review of every eligible deletion on 26
pages, the new ranking found two useful cuts in its first ten. A word
count with the same filters found the same two, plus a debatable edit.
Unswell's diagnostics, scores and fixes stay unchanged.

## Which of two neighboring sentences can go?

Consider the opening of [Statement effects](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/reference/statement-effects.md#L23).

> A reviewer of a plan often needs to know what a statement changes rather than what it says. The SQL cannot always tell.

The next sentence explains that a view definition must repeat options
that stay in effect. Keeping `security_invoker` can look just like
turning it on.

- **Remove the first sentence (N90).** “The SQL cannot always tell.”
  Tell us what? We lost the question about changes. Yet this was the
  guarded model's first suggestion, with a matching score of 0.9889.
- **Remove the second (N91).** We go straight from the reviewer's
  question to an example of the ambiguity. The example still gives
  the answer. The score for the very same example fell to 0.0839.
  All six lists missed this edit.

The model asks how well the remaining text explains the deleted
sentence. It misses the reverse dependency. Sometimes a sentence
makes the *remaining* text intelligible.

## Account for each point

I reopened all 19 earlier cuts, the first five rejected suggestions
from the old combined ranking on the main pages, and the instruction
to stop after a failed check. I then examined the nine new proposals.
For each of those 34 sentences I wrote down the separate claims or
functions, found the relevant words outside the deletion and recorded
[exact byte ranges](claims.tsv). The [replay](REPRODUCE.md) prints
the cited text. For a gap, the citation shows the nearest related
text and what it fails to cover.

| Decisions | Backed in paragraph | Need nearby text | Missing point or link | Rhetorical choice |
| --- | ---: | ---: | ---: | ---: |
| 19 earlier cuts | 13 | 5 | 1 | 0 |
| 6 earlier rejections | 0 | 0 | 6 | 0 |
| 9 new proposals | 6 | 2 | 0 | 1 |

Across 51 individual judgments, 43 points had support, seven had a
gap and one was a rhetorical choice. Some needed multiple passages.
For example, “Stop if it refuses.” has two parts. The [installation
guide](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/start/install-options.mdx#L352)
still describes a refusal, but it no longer tells the reader to stop
(R107). In [the drift report](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/versioned/drift.md#L400)
the lock and the wait both survive. Their causal link disappears
(R156). For R98 a later line does explain the guard's scope. The
paragraph still needs to tell readers when it switches from ClickHouse
to MySQL and MariaDB.

**I withdraw P4.** In [the dbmate guide](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/migrate-from/dbmate.mdx#L114)
the instruction to read the filenames survives. “This is the part of
a dbmate conversion that surprises people” adds a claim about readers'
reactions. I previously discounted it because it added no operational
detail. That was too permissive for a test of meaning.

## Nine new proposals

The links go to the original Ptah lines. N identifies a row in the
[exhaustive audit](audit.tsv) and S a row in the [shuffled review](review.tsv).
The last row stays in the frozen ranking counts. I would leave it
out of a patch intended to preserve every function.

| Item | Proposed deletion | What remains |
| --- | --- | --- |
| [N3](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/concepts/dialects-and-capabilities.md#L62) | Capabilities act at two layers. | Planner and renderer each apply capabilities in the following sentence. |
| [N91](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/reference/statement-effects.md#L24) | The SQL cannot always tell. | The view example shows how an unchanged option reads like an enabled one. |
| [S14](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/schema/export.mdx#L648) | It does not convert anything. | The following explanation names the missing runtime operations, gives the unchanged stored type and assigns conversion to the service. |
| [S16](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/versioned/reference-data.md#L168) | Applying up then down restores the original table contents. | Exact inversion and the three row operations already establish recovery of the original contents. |
| [S18](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/schema/export.mdx#L641) | Inline enum values are part of what the override replaces. | The next sentence states that the annotated values lose to the explicit API type and explains why. |
| [S28](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/schema/security.mdx#L282) | Reaching exactly the threshold is below it. | Both warning and error already use strict greater-than comparisons. Equality triggers neither corresponding comparison. |
| [N86](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/reference/overview.mdx#L25) | Reference pages answer exact lookup questions. | Common lookups and the artifact instruction establish the role of the reference pages. |
| [N149](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/testing/ci.md#L252) | An immutable history is not a changeset. | The heading contrasts the changeset with history. The preceding sentence explains why old migrations are immutable. |
| [N169](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/testing/overview.mdx#L25) | Knowing which question a green result answered is the difference between a gate and a habit. | Each check still answers one question. Losing the metaphor changes the appeal to the reader. Keep this as an optional style edit. |

## Can a model do this?

I used the [same 182 files](../2026-12-27-wording-highlights/pages.csv)
from [Ptah](https://github.com/stokaro/ptah/tree/a6e583533fb1babae8a15c852d1b9ceded5c3823).
The maintainer reports that AI wrote the docs without human edits.
This experiment measures the usefulness of proposed edits. It gives
no evidence about the authorship of a particular sentence.

I kept the [previous eligibility rules](../2026-12-28-sentence-deletion/PROTOCOL.md)
and removed every page with one of the 362 earlier deletion judgments.
That excluded 94 pages, including 20 development pages. Of the 7,003
previously scored choices, 758 remained on 48 pages. All had prior
exposure. These are new deletion judgments on familiar documents.

For each choice, I paired every remaining sentence in its paragraph
with the missing sentence. I also tried parts of the missing sentence
at punctuation and selected conjunctions outside inline code. The
[splitter](evidence.py) finds surface boundaries. A fragment may lack
a subject or depend on the condition in another clause. I evaluated
3,096 pairs using [DeBERTa](../2026-12-28-semantic-repetition/REPRODUCE.md).
For the whole sentence and each part I took the best match. The
lowest of these scores sets the rank in the weakest part test.
Scores order suggestions. They cannot establish that a claim follows.

I fixed the [design](DESIGN.md) and [methods](https://github.com/stokaro/unswell/commit/360eb7185af9565ed0f753e1af6f9c9daa42293f)
before the new judgments.

- On 26 pages I reviewed all 196 choices in 86 paragraphs and
  [recorded decisions](https://github.com/stokaro/unswell/commit/fd0188f2522bc395b1d239081fca3011f8ed1ee4)
  before inspecting ranks. The six top tens covered 30 distinct
  choices and found four of the five proposed edits between them.
- On 22 pages with earlier reviews of asides elsewhere I scored 562
  choices in 220 paragraphs. Each method took 15, one per page.
  I [reviewed the shuffled union](https://github.com/stokaro/unswell/commit/f32e0e27456db35b31d375867d9ae22878a0e489)
  of 46 choices on 19 pages before comparing methods. We cannot
  count misses on the other 516 choices.

| Ranking | Cuts in first 10 on 26 pages | Cuts in first 15 on 22 pages |
| --- | --- | --- |
| Remaining paragraph as premise | 0 | 0 |
| Previous combination of similarity, support and new words | 1 · N3 | 2 · S18, S28 |
| Best single sentence | 0 | 0 |
| Weakest part, including the whole | 1 · N149 | 1 · S14 |
| Weakest part with filters | 2 · N3, N86 | 1 · S16 |
| Fewest new words with the same filters | 3 · N3, N86, N169 | 1 · S18 |

Splitting lowered the score in 304 of 414 split candidates.
**All nine proposed edits were unsplit.** Their rank could improve
only when other candidates moved down or dropped out. The filters
kept just 23 of 196 and 76 of 562 candidates. They check a list of
imperatives, qualifiers, literals and some references. They excluded
four proposals including N91 and S28. They also let through
[“Include the integrity file from the original directory.”](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/operate/deliver.mdx#L196)
The verb *include* was absent from the list. The guarded model ranked
[“A blank line detaches it.”](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/versioned/lint.md#L360)
second on the 22 pages. No other sentence explains that behavior.

I [rescanned all 242 deletions](REPRODUCE.md) individually. Each
removed one sentence and preserved all remaining sentence bytes in
order. A second scoring run reproduced the archive byte for byte
here. Neither check measures understanding. One assistant chose
the claims and judged their evidence. This sample favors short,
plain paragraphs. It cannot give a rate of safe cuts across Ptah.

For a new test I would give a reader just the shortened text and ask
a concrete question about the lost action, condition or cause. I would
also ask what the next sentence refers to. The example in Statement
effects needs both checks. Reserve fresh pages before trying it.
