# Does position matter among short sentences?

After the [first review](https://github.com/stokaro/unswell/commit/9668a6d0369f4ffaf13261605cf808410fbcb859)
we saw nine cuts in the ranked lists, all at the start of a paragraph.
One of the two [audit cuts](audit.tsv) was also an opening. Those
numbers prompted this follow-up. The rankings and the original review
did not control for position or length.

Return to the 56 development pages, outside the two rankings and the
audit. Remove the eight earlier full readings and five earlier audit
pages. Keep the existing paragraph exclusions. In addition, on the
other 43 pages discard every paragraph containing a marker location
from the [contrast study](../2026-12-28-contextual-contrasts/README.md).
The Atlas section was development material there and has no archived
marker records. Familiarity remains possible.

Keep all paragraphs where the first and at least one later sentence
each pass the existing detail and reference checks and are at most
twelve words long. Pair the opening with the later candidate closest
in word count, breaking ties in reading order. Read every pair. In
a separate comparison take one opening and one later sentence per
page outside these paragraphs. Apply the same filters, require counts
within two words and unique new word counts within one. Choose the
pair with the fewest total new words, then smallest length difference,
then earliest opening and earliest partner by sentence ID.

Shuffle all positions using SHA-256 of `position1/page/sentence` with
decimal IDs. Apply the [same deletion rubric](PROTOCOL.md) to each
sentence alone. Readers can see position in the text. Codex will
record each decision before counting opening-only, later-only,
both and neither outcomes. Report the two draws separately. These
are exploratory comparisons on previously used pages.
