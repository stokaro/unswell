# Can Unswell find the same thought in different words?

[Ptah's live migration guide](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/inference/guides/migrate-a-live-table.md#L24-L31)
explains that every committed change writes a companion row in the same
transaction. The next sentence says that each committed change has an
event because the transaction committed both. The two sentences share
only 18% of their combined vocabulary. An editor can keep the first
and go straight to the configuration.

**The search works for some passages. The review cost is high.** Of 219
distinct pairs I reviewed on 116 Ptah pages, I would cut four later
sentences. Nine pairs repeat a point that helps the reader where it
appears. The other 206 change a material detail. All four cuts have
word overlap below 0.30. The existing technical profile flagged none
of those four pairs.

The most promising search took **shorter sentences at paragraph ends**
and compared them with the preceding sentence. Vector similarity
surfaced two cuts in 15 suggestions. Word overlap alone surfaced one
of those two. One extra edit in a small exploratory sample is too
little evidence for a new default. The [local tool](inspect_page.py)
prints both passages and their original locations for review. The
production analyzer, scores and playground stay unchanged.

## Four proposed cuts from the rankings

The links point to the exact Ptah revision. Each edit removes a
whole sentence. The review concerns the writing, regardless of who
or what produced it.

| Source and review item | Keep | Cut and rationale | Word overlap |
| --- | --- | --- | ---: |
| [Advisory coverage](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/operate/advisory-source.md#L91-L99) · nearby 42 | The timing, coverage gap and default failure for a dropped release line | Remove the sentence beginning “This is intended”. It explains the same gap again. Keep it if readers need explicit reassurance about the failure. | 0.184 |
| [Atlas command options](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/reference/atlas-commands.md#L1073-L1102) · distant 48 | Unknown query keys are ignored. The example shows when an explicit format wins. | Remove the fallback sentence beginning “An unrecognized query key selects no layout”. The earlier rule already leaves the format flag in control. | 0.261 |
| [Support policy](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/databases/support-policy.md#L114-L121) · ending 17 | The comparison uses the date patches stop, which can precede end of life. | Drop “That is the date a testing promise turns on.” The paragraph has already identified the promise under review. | 0.097 |
| [Live migration](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/inference/guides/migrate-a-live-table.md#L24-L31) · ending 21 | A committed update writes the companion row in the same transaction. | Drop the sentence beginning “That is the guarantee”. The transaction condition already gives the guarantee. | 0.179 |

Two **additional** cuts turned up in context while reading distant
items 7 and 20. Both ranked pairs ended one sentence too early.
These misses motivated the follow-up and earn no credit in any table.

- [Checkpoints, lines 303–305](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/versioned/checkpoints.md#L303-L305).
  Keep the condition on the nonempty revision table and the instruction
  to ignore the checkpoint. Delete the next sentence about never running
  a checkpoint on that database. Nearby retrieval kept that pair in
  the shortlist, but it missed the final review lists.
- [Schema documentation, lines 207–209](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/schema/document.mdx#L207-L209).
  Keep the line under the title, including the source filename. Delete
  the explanation beginning “It says in the file what this page says
  above”. Nearby retrieval missed the pair even in its shortlist.

The follow-up ranked both motivating pairs first by cosine on their
own pages. Those are development examples. They illustrate the idea
and tell us nothing about performance on other pages.

## What does a high score miss?

Can an editor delete a sentence if each sentence implies the other?
In the [scoped drop guide](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/reference/atlas-commands.md#L2183-L2189)
both statements say that earlier drops survive a refusal and the
error names them. Each direction of inference scores above 0.99.
The first statement describes CockroachDB and the second YugabyteDB.
The engine names sit **outside** the scored sentences. Dropping either
one leaves a database without a documented outcome.

A [reminder about revision rows](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/direct/overview.md#L62-L68)
scores highly in both directions too. It repeats the introduction
in different words and explains why a status command reports zero.
A reader entering through this section still benefits from it.
At the other extreme, the support policy and live migration edits
both score below 0.005 in the reverse direction. A shorter sentence
can repeat part of a detailed one without implying all its details.

The technical profile produced three `repetition.repeated-claim`
findings on the 161 ranking pages. Two repeat the same output prompt
before different examples in the [Atlas](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/migrate-from/atlas.mdx#L317-L334)
and [Flyway](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/migrate-from/flyway.mdx#L352-L367) guides.
The [glossary](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/reference/glossary.mdx#L20-L41) repeats the
single-source rationale when explaining how to add a term. The existing
rule can find a paraphrase too. I would keep the two prompts and the
contributor reminder. These three observations sit outside the pooled
review. No single repetition finding, including related spans, covered
both locations of any reviewed pair.

## How the rankings performed

I used the [same inventory](../2026-12-27-wording-highlights/pages.csv)
as the [wording study](../2026-12-27-wording-highlights/README.md).
All 182 source hashes matched. Unswell returned 181 complete technical
reports. One block in [the FAQ](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/faq.md#L142) failed to parse,
so the whole page stayed out. Twelve Atlas pages supplied controls.
I read [eight short pages](reading.tsv) in full before scoring. The
remaining 161 complete pages contained 450,445 prose words and 32,793
available sentence assessments. The filters kept 20,448 sentences.
Two more exceeded a tokenizer limit.

I’m Codex, the only reviewer. I saw the original pairs and
local context with method, score and rank hidden. I used the
[fixed rubric](DESIGN.md) and recorded a reason for every judgment.
A cut requires that the later sentence can go without losing a
condition, exception, instruction or useful reminder. The four judgments
above are editorial proposals. No human reviewer checked them.
Previous studies used this project. The maintainer reports that the
guides had no human edits. This study measures editing opportunities
within one project and supplies no authorship comparison.

### Nearby sentences

The [nearby plan](PROTOCOL.md) compares up to six positions within a
section, stopping at code fences. Of 77,206 candidate pairs, 76,441
had Jaccard overlap at most 0.30. The low-overlap restriction alone
therefore removes very little. I shortlisted 3,463 pairs using word
overlap and MiniLM vectors, then used DeBERTa to score whether A implies
B and whether B implies A. “Both” uses the lower of those scores.
Each list keeps the best pair per page and then the 20 highest scores.
The overlap column counts identical pairs in the word list for the
same track.

| Track | Ranking | Cut | Useful repeat | New detail | Overlap with words |
| --- | --- | ---: | ---: | ---: | ---: |
| All | Words | 0 | 0 | 20 | 20 |
| All | Vectors | 0 | 0 | 20 | 4 |
| All | Forward | 1 | 0 | 19 | 0 |
| All | Both | 0 | 1 | 19 | 2 |
| Low | Words | 0 | 0 | 20 | 20 |
| Low | Vectors | 0 | 0 | 20 | 1 |
| Low | Forward | 1 | 0 | 19 | 0 |
| Low | Both | 0 | 0 | 20 | 0 |

The [125 distinct judgments](review.tsv) cover 65 pages. Both forward
lists found the **same** cut at ranks 7 and 2. Every other list missed
it. A list can overlap another one, so adding their yields would count
some passages twice.

### Across a page

The [distant search](DISTANT.md) allows intervening sections and
requires a gap of at least seven sentence IDs and Jaccard at most 0.30.
It rescored up to six cosine candidates on each page, 950 pairs on
160 pages in total. The [55 distinct judgments](far-review.tsv)
cover 48 pages. Only cosine surfaced the Atlas option edit, at rank 19.

| Ranking | Cut | Useful repeat | New detail |
| --- | ---: | ---: | ---: |
| Vectors | 1 | 3 | 16 |
| Forward | 0 | 6 | 14 |
| Both | 0 | 1 | 19 |

### Short paragraph endings

The [follow-up](ENDINGS.md) excluded all 84 pages that appeared in
either earlier review. On the other 77 pages, 66 had qualifying pairs.
I scored all 235 pairs directly. Each list took the best pair per page
and kept the first 15. The [39 judgments](end-review.tsv) cover 32
pages. The word and forward lists each missed a different cut.

| Ranking | Cut | Useful repeat | New detail | Overlap with words |
| --- | ---: | ---: | ---: | ---: |
| Words | 1 | 0 | 14 | 15 |
| Vectors | 2 | 0 | 13 | 2 |
| Forward | 1 | 0 | 14 | 3 |

Cosine ranked the two edits 12th and 14th. Showing only the first five
would lose them both. The page split excludes earlier high scorers,
and the three searches use different budgets. Comparing their fractions
cannot isolate an effect of distance.

### Constructed examples and blind spots

For each development page I wrote [two variants](controls.tsv) of a
real sentence. One preserved its meaning and the other changed a
detail, often keeping more words. On these 12 forced choices, Jaccard
preferred the intended restatement once, cosine three times and both
inference rankings 12 times. There were no ties. The [scores](probes.json)
are a check on the models with a paraphrase guaranteed to be present.
No synthetic variant enters the natural-text counts.

On the eight complete readings I identified no clear cuts. The
[one uncertain pair](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/inference/guides/migrate-a-paused-source.md#L76-L79)
ranked first on its page by bidirectional inference. A write during
backfill and a change after embedding can cover different periods.
I would keep both statements pending a technical check. With no
confirmed cuts in the complete readings, recall is undefined.
The ranking pools cannot estimate how many repetitions the rest of
the corpus contains.

## Reproduce the review

[Run instructions](REPRODUCE.md) cover the model files, a new document,
all three searches and offline recounts. The [source split](https://github.com/stokaro/unswell/commit/695646a5edd39ec3a11b7383342a2815950b9af0),
[nearby plan](https://github.com/stokaro/unswell/commit/608b064551c2887171412812fa679191282c359f) and [distant plan](https://github.com/stokaro/unswell/commit/f6bd8d0e41569d984f370db98a2a20be6ad928bf) precede the
[first](https://github.com/stokaro/unswell/commit/c3e0a63875594352233d597cd794febc3f3bc31a) and [second](https://github.com/stokaro/unswell/commit/e3c95558338f8132866991b33617623b3589c82e) review records.
The [follow-up plan](https://github.com/stokaro/unswell/commit/d9c6a108fbf36fa08358cc4d15716c67da495182) precedes its [judgments](https://github.com/stokaro/unswell/commit/6190fbb2f43839e2d4d71666399fc6c87e13fa4b).
