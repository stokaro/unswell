# Protocol of the wording network, written before the test sets were read

The network, its calibration, and the bars below were committed before any
page of a test set got a score. `model.json` holds the digest of the weights.

## What the network reads

It reads a page as tokens. A token is one of the 500 words that the most human
training pages use, or else its part-of-speech tag. Code, numbers, emoji, em
dashes, and arrows carry no signal: the marks that the first reading counts are
neutral here. Table cells are left out. Three convolutions of width 1, 3, and 5
give each position a number, and the mean over the page is its score.

## Training pages

- Pages before a cleanup commit and the same pages after it, from the
  development part of the [earlier record](../2026-11-12-human-reference/README.md).
- Human pages from before November 2022: README texts of 7,000 PyPI projects,
  and the 462 historical documents of the EditLens control run.
- Pages that four assistant models wrote from an outline of 180 of those human
  pages, or edited for clarity.
- The short saved generations of `research/generation/runs` and their sources,
  without the repositories of the long-prose study.

No repository of a test set gives a training page.

## Choice

Five folds of repositories in the training part chose the variant. The bars are
read once, on the test sets, with these weights.

## Bars

1. On pages written from the outline of a human blog post, the wording reading
   separates them from that post with an AUC of 0.90 or more, both without and
   under a style guide. The 95% interval of its difference from the index lies
   above zero.
2. On the long documents of three writers, the wording reading separates a
   generated document from its own source with an AUC of 0.85 or more for each
   writer. Two of the writers belong to families that wrote no page-size
   training text.
3. On the 189 held-out cleanup pairs, the index with the third reading is lower
   after the commit in 70% or more of the pairs that differ, and its AUC against
   the 566 README files is not below 0.867.
4. With the third reading, at most 5% of the human pages of each set are `high`:
   README files, historical documents, blog posts, and style-guide pages.

The third reading enters the index only if all four hold. Edited ("polished")
pages have no bar: the folds gave an AUC of about 0.68 there.
