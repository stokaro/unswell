# ADR 0070. Locate evidence for the wording reading

Proposed December 27, 2026. Updates the presentation decision in [ADR 0068](0068-wording-reading.md).

## Decision

Keep the fitted weights, the token stream, the 20,000 position limit, and the
mean of all positions, including sentence boundaries. Preserve the output
at each position in that same pass. The widest filter reads two neighbors
on each side. Values can depend on context outside a highlight.

For wording readings of 40 or more, consider groups of 4–18 consecutive
words, separated by punctuation, coordinating conjunctions, code or skipped
tokens. Require a single mapped source segment of at most 256 bytes. For
each group subtract the page mean from each position's output. Rank positive
sums divided by the square root of the group length. This normalization
limits the advantage of length. It has no role in the page index.

Give priority to groups with a review question. A repeated word stem, a
sentence of at least 30 words or a possible pronoun reference can supply one.
These are heuristics, separate from the network. Keep the best group in each
sentence, break ties in source order and skip duplicate phrases. Return at
most three prompts. In the absence of a question, return at most one example.
With no qualifying group, omit the field.

In JSON, `ai_sounding.wording_highlights` holds a `phrase` location, a
`sentence` span and a `message`. Both ranges refer to original UTF-8 bytes.
HTML and text show context only with source included. For sentences over
2,048 bytes the reports show a shorter excerpt. Neither range authorizes
automatic edits. Code and markup may occur in the surrounding context.

## Evidence and limits

The score was fitted to pages. Local evidence does not measure the effect of
deleting a phrase or the probability that a sentence needs revision. The
questions and selection method are experimental.

A development check reused seven Ptah pages at `a6e583533fb1`. An assistant
had marked 17 possible style edits before seeing the earlier engine results.
The pages and labels were visible during this change. Four of 14 prompts
pointed to the same issue as a prior edit. Selecting the 14 longest sentences
also located four length problems under a length-only diagnosis. On the
[12 earlier Ptah pages](../../research/reviews/2026-09-17-full-page-recall/README.md)
none of the 28 selected sentence spans overlapped a frozen defect. Keep
these prompts separate from editorial findings. This check gives no evidence
of time saved or an advantage over a length baseline.
