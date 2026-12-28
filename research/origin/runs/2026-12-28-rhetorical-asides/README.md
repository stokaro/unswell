# Which rhetorical asides can an editor cut?

The [guide to switching models](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/inference/guides/migrate-to-another-model.md#L90-L98)
has a section called “Compare before switching.” It opens with these lines.

> This is the step worth not skipping. The new model is not automatically
> better for your data.

I would delete the first sentence. The heading gives the instruction.
The second sentence tells the reader why and the command shows how.
Unswell's technical profile left this passage alone.

Across 125 Ptah pages, the new search found **18 edits on 16 pages**
starting in sentences that had no technical finding. One edit extends
two bytes into a highlight on the next sentence. To get those edits an editor
would have to read **50 suggestions**. I would keep 31 and could not
decide on one. On five pages I read separately from start to finish,
the same search missed all five edits.

**Decision.** Leave the rules, scores and automatic fixes unchanged.
The search can help collect examples for editorial review. The extra
work and the missed edits make it a poor default warning. The evidence
also gives no reliable way to infer who wrote a passage.

## What should the highlight cover?

* **A few words.** In [the verification guide](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/inference/concepts/verification-and-cutover.md#L56-L61),
  cut “and worth stating in full” from the sentence about a passing run.
  Keep all four checks and the restriction to the recorded generation.
  This would be a new finding.
* **An existing highlight.** The [layout guide](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/inference/strategies/choose-a-target-layout.md#L210-L211)
  warns that a mismatched metric can return incorrect rows in a plausible
  order. The reader needs that warning. The tail about knowing the failure
  mode before encountering it adds nothing. Unswell already locates it.
* **A useful contrast.** The [migration profiler](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/testing/profile-migrations.md#L230-L236)
  explains that sampled lock times give bounds. The second half of the
  contrast rules out exact timing. Removing it could lead a reader to
  overstate the precision of the measurements.
* **An unresolved qualifier.** The [production guide](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/inference/strategies/production-rollout.md#L167-L171)
  advises using a digest “where it matters.” Deleting those words would
  extend the recommendation to every case. The author should specify
  which cases require it.

## How much work does the search add?

The [plan](DESIGN.md) and [patterns](asides.py) separate a broad
search from a [focused subset](PROTOCOL.md). Both operate on the
original English prose. The subset keeps reminders and a few explicit
lead-ins. It otherwise favors short statements without code, numbers
or common qualifications. An editor still has to check
whether the previous paragraph already explained a point.

The broad search identified 743 sentences. The subset selected 62 on
43 pages. I reviewed **all 62**. A hit requires the selected words to
intersect the proposed edit, including when a sentence has several
possible cuts. Each row counts one sentence.

| Selected form | Reviewed | Edits | Already marked at the edit | Additional edits |
| --- | ---: | ---: | ---: | ---: |
| Summary or short conclusion | 26 | 13 | 4 | 9 |
| Emphasis | 18 | 10 | 4 | 6 |
| Contrast | 16 | 4 | 1 | 3 |
| Image or idiom | 2 | 0 | 0 | 0 |
| Total | 62 | 27 | 9 | 18 |

Of the 27 edits on 22 pages, 15 remove a sentence and 12 shorten the passage.
Omitting one page at a time gives agreement from 41.7% to 45.8%.
The two image examples tell us very little about metaphors in general.

I compared the proposed edits to primary and related byte spans from
the technical profile. Eight intersected `filler.evaluative-closure`
and one intersected `syntax.closing-denial-density`. Three more
sentences had an existing finding and no proposed edit. Removing all
12 previously marked sentences leaves **ten deletions and eight trims**.
Agreement on those 50 suggestions ranges from 33.3% to 38.3% when
omitting one page. This comparison measures location coverage. An
overlap does not imply the same explanation or repair.

On December 28 I [corrected two repairs](amendments.tsv) after reading
the edited paragraphs. The [original decisions](review.tsv) deleted
the antecedents of two pronouns. In the [registry guide](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/operate/oci-registry.md#L42-L45)
keep “The native Ptah workflow” as the subject of the next sentence.
In the [lease example](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/inference/reference/run-status-and-findings.md#L189-L192)
start the next sentence with `When a lease is live,`. Both changes
still cover the cues. Neither sentence had a finding. In the revision for
item 5, the two letters of “It” touch a closing-denial finding in
the following sentence. That leaves **17 edits entirely outside
existing highlights**, or 16 if we discard both revised proposals.
The table counts intersections in the original review sentences.

What did the tighter filter lose? I sampled 12 of 590 other contrasts,
12 of 78 other summaries and 12 of 13 other images. One cut survived,
a [closing clause about promising an impossible check](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/versioned/reference-data.md#L333-L337).
The unequal sampling fractions prevent treating 1/36 as the rate for
the 681 remaining sentences.

## Reading without a shortlist

I read all 154 available sentence units on five separate pages, including
headings and table entries. I found three deletions and two trims.
I kept 146 units and left three unresolved. A claim about what can
break and two claims about speed or cost need factual review.

| Page | Proposed change | Search outcome |
| --- | --- | --- |
| [First generation](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/inference/guides/create-first-generation.md#L18-L29) | State the prerequisites directly. Cut the line that repeats the heading before the questions. | Broad search located the first edit only. |
| [Glossary](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/reference/glossary.mdx#L20-L42) | Trim the repeated benefit of a single definition. End the instructions after the linking step. | A contrast points to the wrong clause. Neither edit gets credit. |
| [Working with a source](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/schema/work-with-a-source.mdx#L139-L152) | Cut the sentence saying the format determines neither workflow. The introduction and examples cover both. | Neither search located it. |
| [Schema overview](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/schema/overview.mdx) and [first migration](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/start/quick-start-migrations.mdx) | Keep all reviewed units. | Neither search selected a sentence. |

The focused search picked just [a link about provider capacity](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/inference/guides/create-first-generation.md#L109).
I kept it. The broad search picked six units and located one edit.
The technical profile overlapped two edits. Its repeated-claim rule
found the glossary ending. A register warning coincided with the first
sentence of the first guide but asked for a different change.
Five short pages cannot establish recall for the corpus.

## Does the pattern travel?

On the [controlled tasks and matched guides](../2026-12-28-contextual-contrasts/DESIGN.md)
I counted focused sentences per 1,000 prose words. For each task I
averaged the versions first. Then I averaged tasks or pairs within
each repository and gave each repository equal weight.

| Comparison | Reference rate | Comparison rate | Repositories higher / tied / lower |
| --- | ---: | ---: | ---: |
| 38 source guides and 228 model drafts | 0.467 | 0.272 | 9 / 3 / 8 |
| Same sources and 227 model edits | 0.467 | 0.493 | 11 / 5 / 4 |
| 606 pairs of unmarked and AI-disclosed MicrosoftDocs pages | 0.038 | 0.061 | 5 / 4 / 0 |

Two incomplete pages removed two of 608 pairs. An unmarked page has
unknown authorship. Emphasis alone rose in 11 of 20 repositories for
model drafts and just one of nine in the disclosure comparison. These
are descriptive checks on reused datasets.

Excluding earlier contrast reviews left 124 focused suggestions across
97 of 1,193 complete MicrosoftDocs pages. In the 24 sampled sentences
on 23 pages, I would make 12 edits. Nine of those came from 11 emphasis
suggestions. That prompted a more specific test.

### A separate test of removable reminders

I [fixed a short list of openings](PREFIX.md) and tried deleting
only those words, capitalizing the first letter if needed. Among 4,538
additional MicrosoftDocs pages, 73 passed a raw text prefilter. All
73 parsed successfully. After excluding protected text and existing
highlights, 49 suggestions remained on 44 pages. The same test added
**zero suggestions on Ptah**.

I reviewed the first suggestion on each of 40 pages selected by hash.
I would accept **30 of 40**. Five PowerShell versions repeated the
same sentence. Counting each exact sentence once gives **26 of 36**.
Azure contributed 13 accepted edits on 15 pages, Windows developer
docs six on eight, and the remaining six projects 11 on 17.

* In the [gateway guide](https://github.com/MicrosoftDocs/azure-docs/blob/1c70df976690543481b719cf55038106e6eb177b/articles/application-gateway/application-gateway-end-to-end-ssl-powershell.md#L119),
  “Each instance takes one IP address” states the sizing rule directly.
* In the [bulk copy guide](https://github.com/MicrosoftDocs/sql-docs/blob/d681d0ee486bd4ea6ec581e39266a10ae1036da4/docs/connect/python/mssql-python/bulk-copy.md#L396),
  I would keep the reminder. Rolling back the main connection cannot
  undo rows committed independently. The warning sits next to advice
  on handling errors.

The ten rejected deletions include safety reminders and references to
earlier prerequisites. This also limits the value of automated fixes.

## Sources and review limits

The [Ptah snapshot](https://github.com/stokaro/ptah/tree/a6e583533fb1babae8a15c852d1b9ceded5c3823)
has 182 pages. Its maintainer reports that models wrote the guides
without human edits. The FAQ produced an incomplete report. Of the 181
complete pages, 51 supplied development examples, 125 went to the main
comparison and five to the separate reading. I masked 1,015 previously
reviewed units among 23,754 available on the 125 pages. Neighboring
text and recurring language could still be familiar. The two endings
that inspired this study both matched in development.

Codex, an AI assistant, made all judgments under [ADR 0041](../../../../docs/adr/0041-assistant-review-acceptance.md).
The [main review](review.tsv) records 276 decisions. The [reminder
review](prefix.tsv) adds 40. I hid selection and prior findings on the
first sheet, but recognizable expressions can reveal the selection.
The follow-up showed the proposed change. No second reviewer assessed
agreement. The [reproduction guide](REPRODUCE.md) includes the data
format, commands and review sequence.
