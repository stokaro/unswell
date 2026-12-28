# Do short paragraph endings help?

While reviewing distant pairs 7 and 20, I noticed possible cuts one
sentence after the selected passages. Both are shorter explanations
at the end of a list item. Check that idea in one follow-up. It is
post hoc. Keep the two known cases out of the follow-up counts.

Exclude the 84 ranking pages that supplied **any** of the 180 pairs
reviewed so far. The other 77 complete ranking pages form the test.
They passed through the earlier searches without reaching their top
lists. This selection favors less extreme scores. The pages also come
from the same project. They cannot provide an independent validation.

Compare consecutive sentence IDs only. Use the same sentence filters,
token limits and Jaccard ceiling of 0.30. Require whitespace between
them with at most one line break. Let B end the paragraph or list item,
with only whitespace up to a blank line, end of file or the start of
another Markdown list item. Require fewer word tokens in B than A and
at most 24 in B. Reject B if it adds a number or a backtick operand.
Do not require the presence of a discourse marker.

Score **every** remaining pair by Jaccard, cosine and forward
entailment. Take one per page and up to 15 pages per method with the
original tie breaks. Pool the lists, shuffle with prefix `end1/`,
review as in [the design](DESIGN.md) and freeze before reading the
scores. Separately trace the two motivating cases on pages 168 and 136.
Keep the [nearby](PROTOCOL.md) and [distant](DISTANT.md) results
unchanged even if a later search succeeds.
