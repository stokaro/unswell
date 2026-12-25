# ADR 0068: A third reading of the page index, the wording

Status: proposed on December 25, 2026. It takes effect when the maintainer merges
it.

## Context

The index of [ADR 0059](0059-page-index-and-fix.md) and
[ADR 0060](0060-rhythm-reading.md) reads marks and the rhythm of sentences. Model
judges tell a model's page from a person's without either. On posts that a model
wrote from the facts of a human post, the index separates the two with an AUC of
0.774. When a model edits a human page, it is close to chance.

[ADR 0047](0047-qualified-defaults-and-assistant-review.md) stopped a fitted model
that selected sentences to revise. Its labels were unstable, and it did not carry
over to real pages. This decision keeps that one. It concerns a page, and its label
is a fact: which of two pages with the same content a model wrote.

## Decision

1. **The index gets a third reading, `wording`.** A convolutional network with
   33,697 parameters reads the page and gives one number. The index is the highest
   of the three readings.

2. **It reads frequent words and parts of speech.** A word outside a list of 500 is
   read as its part of speech. Code, numbers, and emoji are neutral, and an em dash
   reads as a comma, so the reading does not count the marks again.

3. **The weights are part of the binary.** `internal/wording` embeds 135 KB and runs
   in pure Go. No scan loads a file or calls a service. Products are not fused with
   sums, so each platform computes the same number.

4. **The reading names no place.** It has no marks and no fix. The report says so.

5. **It is an index.** It is no probability and no statement about who wrote a page,
   it has no gate, and it changes no exit code, as before
   ([ADR 0037](0037-diagnostics-not-authorship.md)).

6. **The reading does not depend on the enabled rules.** When no rule asked for
   part-of-speech tags, the engine tags the page for the network alone, and rules
   still see no tag that they did not ask for. A language provider without tags
   gives no such reading, and the field is absent.

## Evidence

The [record](../../research/reviews/2026-12-25-wording-network/README.md) has the
protocol, the failed first threshold, and the numbers. The bars were committed
before the pages were read. In the final reading all four hold: an AUC of 0.943 and
0.998 on posts, at least 0.995 on the documents of three writers, 75.0% of the
cleanup pairs that differ, and 2.9% of 1,037 new human pages at `high`.

## Consequences

- More pages of models are above `low`: 62 of 77 posts written without a style
  guide, where it was 53. The threshold for `high` is strict, so that level gains
  less: 27 posts, where it was 24.
- Editing by a model stays mostly unheard, with an AUC of 0.63 to 0.83.
- `unswell fix` cannot lower this reading. A page can stay `high` after it.
- A page without a mark can now be `high`, and its report can then only say that the
  whole page needs another reading.
- Training needs PyTorch and stays outside the product and `make check`. This
  departs from [ADR 0015](0015-research-methodology.md), which wants the primary
  training in Go. The inference is Go and matches the fitted network.
