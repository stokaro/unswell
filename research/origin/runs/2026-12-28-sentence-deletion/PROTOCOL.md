# A single cut at a time

Which paragraphs qualify? Read the [source split](DESIGN.md) first. Use the complete technical
report for each page. Accept paragraphs of two to eight contiguous
sentences with aligned boundaries and only whitespace between them.
Require sentence punctuation, two to 60 words per sentence and at most
145 per paragraph. Exclude marked-up blocks, links, lists, tables,
unmatched line boundaries and earlier reviews. The [collector](pages.py)
defines the exact checks. Do not truncate a model input.

For each choice, remove the sentence and the following separator.
At the end remove the preceding separator instead. Keep all other
bytes. Normalize whitespace only for model input and presentation.
Use the [same two pinned models](../2026-12-28-semantic-repetition/REPRODUCE.md)
with the following scores.

- **Support.** Use the remaining paragraph in its original order as
  the premise. Ask DeBERTa whether the omitted sentence follows.
- **Similarity.** Compare MiniLM vectors for the full paragraph and
  the remaining paragraph using cosine similarity.
- **Combined.** Add both scores and divide by one plus the number
  of distinct new words in the omitted sentence. Skip candidates
  with [detail or reference flags](omit.py). These include digits,
  inline code, conditions and a following sentence starting with a
  pronoun. The flags are deliberately incomplete.
- Compare these with the fewest new words alone, shortest sentence by
  Unswell prose word count and a hash sample. Count new words as
  lowercase word tokens absent from the rest after dropping common
  words from a fixed list.

Take 18 from each ranking on the main pages and 12 on the previous
review pages, with one suggestion per page per ranking. Combine
overlaps once for review. In the eight audit pages, consider all
positions in every qualifying paragraph. Compare the first ten of
each method on that pool without a per-page cap. Use [fixed hash
orders](ranking.py) for sampling, ties and the review shuffle.

## Why keep a sentence?

Record one reason per decision. Keep **fact** for a distinct claim,
step or example, **risk** for a condition, scope or warning,
**link** for a broken reference or transition, and **help** for
an explanation worth repeating. Record **uncertain** if the passage
does not settle the question. Use **cut** only when deletion alone
preserves the meaning and flow. No patch to the next sentence is
permitted. Inspect the next paragraph or heading as needed. Review
one change at a time. Two individually acceptable deletions can
conflict when applied together.
