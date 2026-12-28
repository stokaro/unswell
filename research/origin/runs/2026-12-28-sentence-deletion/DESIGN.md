# Can the rest of a paragraph stand without one sentence?

What makes a deletion useful? It must pass two tests. The remaining text must keep
the facts a reader needs. It must also read coherently without any
further edits. Test deletions at the beginning, in the middle and at
the end. Keep every other sentence unchanged. Treat each proposed cut
as an alternative assessed against the original.

## Freeze the inputs

Use the same [Ptah snapshot](../2026-12-27-wording-highlights/pages.csv).
Rescan all 182 files. Verify their hashes and sentence coordinates.
Retain the incomplete FAQ as an exclusion. Partition the other pages
using the [last review](../2026-12-28-rhetorical-asides/review.tsv).

- Keep the 51 earlier development pages and five earlier audit pages
  for development. Examples previously judged removable can illustrate
  a method but cannot earn new credit.
- Of the remaining 125, set aside the 53 with at least one judgment in
  the last study for a separate comparison. Exclude whole paragraphs
  containing any earlier sentence, paragraph or aside review location.
- Use the other 72 pages for confirmation, with the same exclusions.
  Before scoring, take the first eight pages with 10 to 25 eligible
  sentences in SHA-256 order of `omit1/` plus the page digest for an
  audit. Read every eligible paragraph on these pages with no ranking
  and test each sentence in turn. Use the other pages for ranking.

No Ptah page is entirely unseen. The earlier studies used all of them.
Old examples, related passages and writing habits may be familiar.
These are new judgments on held-back passages within a reused corpus.

## Editorial decision

Codex, an AI assistant, will read the paragraph before and after the
cut. A cut must preserve the reader's choices, facts, scope, warning
strength, examples needed for interpretation, referents and logical
connections. A conclusion that helps interpret an example may deserve
to stay even if it follows from the example. If another sentence needs
repair, reject the deletion. Record a concrete reason for every decision
and keep uncertain cases in the denominator. Look beyond the paragraph
for context when a decision depends on a heading, code or adjacent text.

Compare a test of inference from the remaining sentences, a measure of
how much the paragraph changes, a conservative combination and simple
baselines. Fix the exact methods and budgets before inspecting review
outcomes. Hide ranks and technical findings during review. Freeze the
decisions before comparing methods. Count only the exact proposed cut.
Report misses on the separate audit and compare existing findings by
byte location. Follow [ADR 0041](../../../../docs/adr/0041-assistant-review-acceptance.md).
Leave production policy and automatic fixes unchanged in this study.
