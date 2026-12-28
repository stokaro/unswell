# Can an editor remove the later sentence?

## Source split, December 28, 2026

Use the 182 `current/` entries in [the Ptah inventory](../2026-12-27-wording-highlights/pages.csv).
The snapshot is [a6e5835](https://github.com/stokaro/ptah/tree/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs).
Verify every digest. Previous studies exposed parts of this corpus.
The maintainer says the guides were generated without manual edits.
This experiment tests editing decisions within one project. It cannot
compare authorship or establish whether a model wrote any sentence.

Keep the 12 pages under `docs/site/src/content/docs/atlas/` for
development and examples. Before scoring, take eight non-Atlas pages
from the inventory with status `available` and 200 through 500 prose
words. Sort by SHA-256 of `meaning1/` plus the lowercase source digest
and take the first eight. Read the complete pages and record any
removable restatements before inspecting model results. Keep these
eight out of the main ranking experiment. Use all other non-Atlas
pages for the ranked review. Preserve exclusions with reasons.

## Judgment

Does the earlier sentence convey every material point in the later
sentence, and could an editor safely drop the later one in context?
Read both source sentences and inspect the surrounding passage. Record
one of four answers for each pair.

- **Cut.** The earlier sentence covers the later claim. The later
  sentence can go without damaging the passage. Record a repair.
- **Useful repeat.** The claim recurs but the second occurrence helps
  the reader at a different step, in an example or as a warning.
- **New.** The later sentence changes or adds an actor, action, result,
  input, number, condition, exception, cause or instruction. A partial
  overlap with extra information belongs here.
- **Uncertain.** The text or the extraction leaves the relation unclear.

A reversal or an inconsistent restatement earns no cut. Preserve code,
names, modality, polarity, numbers and scope. Judge the entire later
sentence. Trimming a clause is a different task covered in the
[contrast study](../2026-12-28-contextual-contrasts/README.md).

The sole reviewer is Codex, an AI assistant under
[ADR 0041](../../../../docs/adr/0041-assistant-review-acceptance.md).
Hide scores, methods and rank when reviewing the pooled selections.
Keep the judgments separate from model output until the decisions
are frozen. They measure agreement with one review. There is no
independent human validation.
