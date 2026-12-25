# A small network reads the wording of a page

The [AI-sounding index](../../../docs/ai-sounding-index.md) counted marks and
runs of plain sentences. A page that a model wrote from a list of facts often has
neither, and the index then put it level with the page of a person. This record
fits a small neural network on that difference and measures it. The network is no
language model: it has 33,697 parameters and 135 KB of weights, it writes nothing,
and it runs inside the engine in pure Go.

[RESULTS.md](RESULTS.md) has the numbers. `make check-wording-network` recounts
them from the data. [PROTOCOL.md](PROTOCOL.md) and [AMENDMENT.md](AMENDMENT.md)
were each committed before the pages they speak of were read.
[ADR 0068](../../../docs/adr/0068-wording-reading.md) has the decision.

## What came out

- Against a human blog post on the same facts, the wording separates a page of a
  model with an AUC of 0.943, and of 0.998 when the model followed a style guide.
  The two older readings give 0.774 and 0.879.
- At the point where 5% of the human pages are reported, the wording finds 64% of
  the model's posts written without a style guide. The older readings find 32%.
- On long documents of three writers the AUC is 0.995 or more. No page-size text
  of `gpt-5.6-luna` or of the Qwen model was in the training pages. Short comments
  of both were.
- With the third reading 2.9% of 1,037 new human README texts are `high`; before
  it was 2.6%.

## What did not

- **The first threshold failed its bar.** 5.9% to 7.7% of three human sets were
  `high`. The amendment sets a stricter one, and
  [first-reading.json](first-reading.json) keeps the failed reading. With the
  stricter threshold most of the gain is in the level `elevated`, not in `high`.
- **Edited pages stay hard.** When a model only edits a person's page, the AUC is
  0.63 to 0.83.
- **Cleanup commits.** The wording alone falls after the commit in fewer of the
  pairs than the marks do, and the index with it does no better there: 75.0% of the
  pairs that differ, 75.9% before. A linear model on the same input does better on
  this one measure ([development.json](development.json)).
- **No place in the page.** The evidence of a sentence did not tell the sentences
  that a commit changed from the others (AUC 0.54 in the folds). The reading
  therefore names no place.

## Pitfall: subject and age

A first network was fitted on pages before a cleanup against old README texts. It
reached an AUC of 0.997 in the folds and was worse than the index on the same page
before and after a commit. It had learned what pages of 2026 are about. The network
of this record is fitted mostly on pairs with one subject, and the bars that count
compare pages with the same content. The AUC of the cleanup pages against the
README files still mixes subject and wording.

## Limits

- The human pages are dated before November 2022. That nobody checked who wrote
  them is a limit of every set here.
- The new human set comes from PyPI, as most human training pages do. No other
  new set was read with the final threshold.
- The writers of the blog pages are three assistant models of one family, which
  also wrote training pages.
- The generated pages, the cleanup pairs, and the older human sets were read twice.
- The network was fitted while an em dash kept its own part-of-speech tag. The
  product gives it the tag of a comma, and every number here is of the product.
- 10 of the 189 cleanup pairs of the earlier record can no longer be fetched.
- The index falls after almost any edit. A lower reading does not show that a
  revision is better; see [compare](../../../docs/compare.md).

## Files

| File | Content |
| --- | --- |
| `weights.bin`, `vocabulary.txt`, `model.json` | the network, its word list, and their digests |
| `data/pages.jsonl.gz` | the readings of each measured page, without its text |
| `development.json` | the variants in five folds, with a linear model |
| `calibration.json`, `first-reading.json` | the first threshold and what it gave |
| `scripts/` | the programs that fetched, encoded, fitted, and measured |

The scripts are the ones that ran. They hold absolute paths of the machine and
need PyTorch, so they document the run and `make check` does not start them.
The training pages were fetched from public repositories and from PyPI. Their
texts are not stored here.
