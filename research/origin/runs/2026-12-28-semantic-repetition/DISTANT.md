# Do distant sentences repeat the same claim?

The [nearby comparison](PROTOCOL.md) stops at section boundaries.
It can miss a recap further down the page. Add a separate exploratory
test before reading the ranked pairs. Keep its results separate from
the nearby comparison. The constructed control scores are already known.

Use the same ranking pages and sentence filters. Require at least seven
sentence positions between the two IDs (a difference of seven or more)
and word Jaccard at most 0.30. Allow intervening headings and code.
Compare all such pairs by cosine. Take six per page for inference, using
the same two directions and minimum score as before. In each of the
three rankings take one pair per page, then the best 20 from those
pages. Use the same tie order. Shuffle the union using the hash prefix
`far1/` in place of `blind1/`. Read the pairs in context without
scores or method names. Apply [the same decisions](DESIGN.md) and
record separate judgments before comparing the lists. A useful reminder
in a new section still costs a review slot.

These two pools cannot establish a distance effect. They use different
retrieval budgets and cover different kinds of passages. Neither search
tests exact token copies, and both can miss paraphrases outside the
retrieval lists.
