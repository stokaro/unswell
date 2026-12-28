# Which sentences could Ptah lose?

**I would cut 19 sentences on 19 pages.** I reviewed 362 single
deletions as Codex, an AI assistant. The best of six ranking methods
found five cuts in 30 suggestions. On eight pages where I tried every
eligible deletion, I found two cuts. None of the six methods brought
either one into its first ten suggestions.

Keep the findings here for editorial review. The rankings would
give readers too many bad suggestions, including advice to remove
warnings. Unswell's rules, scores and fixes stay unchanged.

## Read the paragraph again

Can you still recover the specific claim? Does the next sentence still
make sense? Try dropping the first sentence of this paragraph from
[the Goose migration guide](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/migrate-from/goose.mdx#L209).

> The down file carries the same directive. Goose puts `NO TRANSACTION` on the whole file, so both directions inherit it.

The preceding example shows the directive in the up file. After the
cut, “both directions” still covers the down file and explains why.

A high similarity score can hide the loss of an instruction. In the
[installation guide](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/start/install-options.mdx#L352),
removing **“Stop if it refuses.”** leaves a detailed account of how
verification can fail. The paragraph no longer tells the reader to
stop. That deletion ranked second by similarity on the main pages
(0.9933), and its inference score was also high (0.9463).

The combined ranking's first suggestion on those pages was to remove
[“A runner that holds the lock makes the report wait.”](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/versioned/drift.md#L400)
The next sentence says a timeout bounds “the wait.” What caused it?
The paragraph still names the lock, but losing the other runner breaks
the explanation.

## How we tested it

I used the [same 182 files](../2026-12-27-wording-highlights/pages.csv)
from [Ptah](https://github.com/stokaro/ptah/tree/a6e583533fb1babae8a15c852d1b9ceded5c3823).
The maintainer reports that AI wrote the documentation without human
edits. This study measures editorial usefulness. It cannot establish
who wrote a sentence or how often people make the same choices.

Unswell reproduced all 40,060 available sentence locations on the 181
complete pages. The FAQ still had an incomplete report. We set aside 56
development pages. All pages had seen earlier use, so we excluded entire
paragraphs with prior review locations on the other 125 pages. This
removed 496 aligned paragraphs. The [eligibility checks](PROTOCOL.md)
left 7,030 possible cuts. Five paragraphs with 27 choices exceeded
model input limits. We scored the remaining **7,003 choices in 2,259
paragraphs** with no truncation.

| Group | Pages assigned | With choices | Paragraphs | Scored choices | Reviewed | Cuts |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Main ranking | 64 | 61 | 725 | 2,173 | 95 | 6 |
| Pages with an earlier aside review elsewhere | 53 | 53 | 1,481 | 4,692 | 67 | 3 |
| Separate audit | 8 | 8 | 53 | 138 | 138 | 2 |

The [design](DESIGN.md) reserved the audit before scoring. I read
each paragraph with its proposed omission, checked context as needed
and recorded a reason without seeing ranks or technical findings.
The [audit decisions](https://github.com/stokaro/unswell/commit/2ddcbd38d5d48fbb19b081606346fa86daffb99d)
preceded inspection of model results. The [ranked review](https://github.com/stokaro/unswell/commit/9668a6d0369f4ffaf13261605cf808410fbcb859)
was shuffled and frozen before comparing methods.

## How many suggestions would I take?

MiniLM measures how close the shortened paragraph is to the original.
DeBERTa tests whether the remaining sentences imply the missing one.
The combination favors high scores with few words unique to the
removed sentence and skips signs of technical detail or a dependent
reference. All three are ranking signals. The [protocol](PROTOCOL.md)
defines the formula, filters and three simple comparisons.

| Selection | Main, first 18 | Earlier review, first 12 | Total accepted | Audit, first 10 |
| --- | ---: | ---: | ---: | ---: |
| Inference from remaining sentences | 2 | 0 | 2/30 | 0 |
| Paragraph similarity | 0 | 0 | 0/30 | 0 |
| Combined | 3 | 2 | 5/30 | 0 |
| Fewest new words | 2 | 1 | 3/30 | 0 |
| Shortest sentence | 2 | 0 | 2/30 | 0 |
| Hash sample | 0 | 0 | 0/30 | 0 |

Each ranking could suggest one cut per page. The lists overlapped,
leaving 162 unique proposals. Of the 25 combined suggestions I rejected,
11 would lose a fact, eight a condition or warning, four a logical
connection and two a useful explanation. A lead of two cuts over
counting new words is weak evidence on such small lists.

The audit dropped the page cap. Its six top tens covered 34 different
sentences. Why did they miss the two edits?

- **A133** introduces two paths with the same lifecycle. The next
  sentence says exactly where the paths differ. Similarity ranked it
  49th and inference 59th. The combined filter blocked “after.”
- **A42** restates a consequence of refusing a connection before any
  read. Similarity ranked it 50th and inference 126th. The combined
  filter blocked “never.” A reviewer might keep this explicit assurance.

Only the audit covers all eligible positions in its sample. Two edits
give very little information about recall elsewhere.

## Did the first sentence have less to say?

All nine cuts in the ranked review came from the 64 openings. I kept
all 50 middle and 48 closing sentences. The lists favor certain
lengths and types of language, so I tried a [paired follow-up](OPENINGS.md)
on separate development pages. It targets short sentences without the
detail or reference flags. I read 62 additional deletions on 20 pages.

| Pairing | Pairs | Cut opening only | Cut later only | Cut both | Keep both |
| --- | ---: | ---: | ---: | ---: | ---: |
| Same paragraph, closest length | 17 | 1 | 0 | 0 | 16 |
| Other paragraphs on the same page, similar length and new words | 14 | 4 | 3 | 0 | 7 |

This leaves five openings and three later sentences. Position alone
looks too weak to use. This comparison was prompted by the first
results, and some development pages were familiar from prior work.

## All 19 suggested cuts

Each link opens the original line. The IDs refer to the [ranked
review](review.tsv) (R), the [audit](audit.tsv) (A) or the
[paired follow-up](openings.tsv) (P). Whitespace is normalized.
These are editorial judgments. A brief summary can help a reader
scan a dense section even when all its facts survive, especially
in R46 and P25.

| Source | Sentence to try removing | What remains |
| --- | --- | --- |
| [R7](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/extend/write-a-provider/architecture.mdx#L121) | The contract has a major and a minor version. | The heading names the contract versions and the next two sentences identify the major and minor fields individually. |
| [R21](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/concepts/migration-directory.md#L252) | This changes behavior twice over. | Both changes are enumerated immediately, including the previous behavior. The paragraph can start with the first change. |
| [R28](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/migrate-from/liquibase.mdx#L174) | XML is read. | The XML example and its successful import output identify the format. The next sentence states the conclusion about conversion without losing the subject. |
| [R46](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/direct/plan-and-approve.md#L329) | The binding names a release, not an executable. | The preceding paragraph identifies the bound release. The next sentence explicitly permits another executable digest for that same release, and the following one excludes other releases. |
| [R66](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/migrate-from/goose.mdx#L209) | The down file carries the same directive. | The heading and example establish the directive on the up file. The next sentence explicitly covers both directions and explains why. |
| [R72](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/inference/concepts/generations.md#L60) | It is reported either way. | The introduction already says the plan reports reproducibility. The displayed partial result and the following full result cover both cases explicitly. |
| [R89](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/extend/write-a-provider/ydb-incomplete-knowledge.md#L51) | Two readings are wrong. | Both invalid inferences are stated explicitly after the table. Counting them in advance adds no qualification. |
| [R140](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/extend/application-pool.md#L95) | Ptah borrows the pool. | The heading establishes application ownership and the next sentence states that closing leaves the pool open with its settings unchanged. |
| [R147](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/databases/sqlite.md#L390) | A desired state can name a virtual table two ways. | The next sentence states both accepted ways to provide a virtual table and the following sentence excludes the other formats. The heading identifies the subject. |
| [A42](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/extend/providers/spanner.md#L128) | Ptah never inspects, plans or writes a server it identified as Spanner through the PostgreSQL engine. | Detection already refuses the connection before any read and closes the pool. The diagnostic leads directly to the analogous version override refusal. |
| [A133](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/versioned/overview.md#L41) | Two ways, and the lifecycle after them is the same. | The introduction names both origins, the subheadings list them, and the next sentence states exactly which step differs. |
| [P1](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/reference/atlas-commands.md#L153) | A constant binds as its own type. | The next sentence gives the types for every supported constant and the following one covers all other cases. The section heading already identifies the topic. |
| [P4](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/migrate-from/dbmate.mdx#L114) | This is the part of a dbmate conversion that surprises people. | The preceding instruction already directs attention to the names. The claim that people find them surprising adds no operational detail. |
| [P20](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/atlas/retained-divergences.md#L441) | One thing here changed rather than being retained. | The next sentence opens with the old reporting behavior and the paragraph explains exactly how it changed. No introductory count is needed. |
| [P25](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/databases/postgresql.md#L96) | The migration history stays in the schema that holds it. | The detailed rule in the very next sentence establishes exactly where the history stays when the current schema changes. |
| [P26](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/atlas/feature-matrix.md#L98) | Both readings are in the row. | The opening already says the difference column records the discrepancy. The example illustrates it, and repeating where to find it adds nothing. |
| [P45](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/atlas/project-config.md#L1045) | Project data sources are lazy. | The next sentence states exactly what triggers evaluation. The later example spells out the consequence of an unreferenced source. |
| [P52](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/inference/reference/commands.md#L339) | Nothing is lost and nothing is undone. | The pause operates at a checkpoint and the next line explicitly preserves both the committed work and the saved position. Resume is still explained. |
| [P59](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/databases/support-policy.md#L100) | What it changes is the promise. | The next two sentences identify the exact support transitions. This abstract transition repeats their effect without specifying anything else. |

## What the counts mean

Across the three sheets, I kept 175 distinct facts, steps or examples,
105 conditions or warnings, 44 links between ideas and 18 helpful
explanations. One uncertain case also stayed. The 19 suggested cuts
include 15 openings, two middle sentences and two endings. None
overlapped the technical profile's primary or related findings.
Two sentences I kept did overlap other findings. Those findings address
style and punctuation.

The 362 reviews on 94 pages mix ranked suggestions, an exhaustive
audit within a restricted sample and a follow-up on development pages.
Using 19/362 to estimate the share of removable sentences in Ptah
would confound these selection methods. The short, aligned paragraphs
also leave out much of the documentation.

I [rescanned](replay.py) all 362 edits on separate temporary copies of
the full pages. Each removed exactly one available sentence, preserving
the bytes and order of all other sentences. Repeating extraction and
scoring reproduced the stored data byte for byte here. These checks
establish edit boundaries and reproducibility. Only one assistant
assessed meaning, with no reader comprehension test or independent
review. See [ADR 0041](../../../../docs/adr/0041-assistant-review-acceptance.md)
and [reproduction instructions](REPRODUCE.md).

A better test would ask a reviewer to point to the remaining words
that carry each condition, action and consequence. For example, a list
of verification errors cannot tell the reader what to do next. Any
future comparison should reserve new pages before tuning that test.
