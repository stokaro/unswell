# What supports each part of the sentence?

The [deletion study](../2026-12-28-sentence-deletion/README.md)
showed how easily a short instruction can disappear from a paragraph.
Can a search for the specific words that carry each point protect the
reader? Use two tests. Keep editorial judgment separate from scores.

## Revisit known proposals

Reopen all 19 proposed cuts in the previous review. For each, spell
out the separate claims or rhetorical functions and cite the exact
words supporting each one outside the deletion. Check the paragraph
first, then nearby text on the same page. Mark missing evidence,
scope changes and useful signposts. Keep a sentence when the only
support is an assumption. Include the five highest combined false
positives on the main ranking as controls, plus the missed instruction
to stop after failed verification. This retrospective exercise can
revise my advice. It cannot confirm a method.

## Rank other passages

Use the [frozen inventory](../2026-12-28-sentence-deletion/scores.gz)
and exclude entire pages with a judgment on any of the three sheets.
Preserve the earlier exclusions. All these pages have been scored
before. None qualifies as a new document.

- Audit all 196 eligible sentences on the 26 remaining main pages.
  Record judgments before looking at ranks. Count the first ten in
  each list without a page cap. Count all missed edits.
- On 22 remaining pages with earlier aside exposure elsewhere, rank
  562 eligible choices. Take up to 15 per method, one per page per
  method. Deduplicate and shuffle the union for review. Freeze labels
  before comparing rankings.
- Codex, an AI assistant, reads each paragraph with and without the
  sentence and checks nearby context if needed. Keep the [earlier
  rubric](../2026-12-28-sentence-deletion/PROTOCOL.md) and give a
  specific reason or a pointer to supporting words. Reject cuts that
  leave an unclear reference or drop an instruction. Require evidence
  for every claim in an accepted cut. Keep uncertainty in the counts.
  Follow [ADR 0041](../../../../docs/adr/0041-assistant-review-acceptance.md).

For each candidate, ask the pinned DeBERTa model to find the strongest
single remaining sentence for the whole claim. Also test components
split at explicit clause boundaries outside inline code. Retain the
weakest best score across the whole and its components. These are
surface spans. A conjunction can join examples or conditions, and
some clauses need a shared subject. Never count the model's best
match as proof by itself.

Compare the previous whole-paragraph inference and combined rankings
with the strongest single witness, the weakest component test and
a guarded version of that test. Use the same guards alone with fewest
new words as a control. Record the exact splits, guards and tie
breaks in code before reading the new decisions. Freeze scores and
review files. Keep this study outside production.
