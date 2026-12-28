# Ranking and review plan

What happens if we show a reader only the highest-ranked pair on a page?
Use the [reserved split](DESIGN.md) and [full-page reading](reading.tsv).
Freeze this plan and the [constructed controls](controls.tsv) before
running either model on the ranking set.

## Candidates

Use Unswell's technical profile on the complete Markdown and MDX files.
Skip incomplete reports. Keep available sentence assessments with 5–65
prose words, dropping Markdown headings, table rows, standalone markup
and prompts ending in a colon or question mark. Compare each to the next
six original sentence positions, in the same file, across at most 1,800
intervening bytes. Break the window at headings and fenced code. Collapse
whitespace and remove Markdown link destinations. Retain the displayed
link text, code operands, punctuation, numbers and negation. Omit token
sequences that are already identical. Keep original UTF-8 byte ranges.

## Four rankings

1. **Words.** Jaccard similarity between sets of lowercase alphanumeric
   tokens, including underscores. Include function words.
2. **Vectors.** Cosine similarity of attention-masked mean token vectors
   from the quantized ONNX version of all-MiniLM-L6-v2.
3. **Forward.** Can a reader infer sentence B from the earlier sentence A?
   Score the ordered pair using the entailment output of the quantized
   ONNX version of cross-encoder/nli-deberta-v3-base.
4. **Both ways.** Use the smaller of the two entailment scores. This
   stricter comparison asks whether the sentences express the same claim.

The scores order candidates. They have no calibrated editorial meaning.
Use two tracks. The broad track includes all eligible pairs. The low
overlap track requires word Jaccard at most 0.30. In each track retain
the top 12 pairs per page from each of the first two methods. Take the
union of these lists across both tracks as the common pool for inference.
Rank that pool within each track, taking the best pair per page, then
the first 20 pages per method. Break ties by inventory order, then by
the sentence IDs. Reuse judgments across selections. Record any length
exclusions before applying the rankings. No tuning on these outcomes.

Pool all distinct pairs in the eight lists. Order by SHA-256 of
`blind1/` plus the zero-based inventory ID and two sentence IDs joined
by slashes. Review the sentences in reading order with local context.
A cut must be useful even after accounting for a section change or
the restart of a procedure. Count uncertain decisions against yield.
Report selections, useful repeats, cuts and misses within this pool.
Give the overlap with the lexical selections and describe any cuts
the lexical comparison missed. Compare the exact two locations against
the technical profile's repetition findings. Never use a document-wide
note as a hit on an arbitrary pair.

For the eight complete readings report any known misses separately.
This is the only attempt to assess recall beyond the pool. Without a
positive reference, recall there is undefined. A study with one reviewer
on one project's previously exposed texts cannot qualify a default rule.

## Constructed controls

For one real sentence from each development page, Codex wrote a second
version with the same intended claim and one with a changed detail.
Compare the two scores for each method, counting ties separately. This
is a stress test of ranking under a vocabulary change. These 24 variants
are artificial and excluded from every natural-text measure.
