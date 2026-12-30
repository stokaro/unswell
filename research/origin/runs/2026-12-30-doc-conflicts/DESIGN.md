# Can two pages give a reader incompatible instructions?

Use [the same 182 Ptah pages](../2026-12-27-wording-highlights/pages.csv)
at a6e583533fb1babae8a15c852d1b9ceded5c3823. Check findings against
the same paths at 40e368eebd2cfa4e21360f30c3ba929f6802077b.
They are revisions of one project. This is a persistence check.

## Define the unit before looking at the results

A conflict requires two claims about the same operation. Give one
concrete situation where they prescribe or predict incompatible
results. A blanket rule and a documented exception can qualify.
Check the surrounding section. Different engines, versions, commands,
modes, permissions and examples often explain an apparent conflict.
Record uncertainty separately. The same issue can yield multiple
pairs. Count both pairs and distinct fixes.

The [ClickHouse checkpoint case](../2026-12-29-user-questions/README.md)
is known. Exclude the whole pairing of databases/clickhouse.mdx
with versioned/checkpoints.md from the discovery lists. Check whether
retrieval returns the known conflict separately. Do not mix it into
the yield.

## Searches

Use short Markdown passages on different pages. Exclude front matter,
code fences and tables from the prose ranking. Retrieve neighbors
sharing distinctive terms or word sequences. Compare three lists of
20 pairs each, at most one pair per unordered page pair in each list.

- Rank by lexical overlap alone.
- Favor shared terms with a change in polarity or restriction.
- Rerank a fixed union of the first two searches with the earlier
  local DeBERTa model. Use the smaller of the two directional
  contradiction scores. Treat it as a ranking signal.

Fix the implementation and candidate lists before reading the pairs.
Review the shuffled union once without ranks or model scores. Inspect
both sides and their context as needed. Codex will make the judgments.
Report every verdict. An empty result is a valid outcome.

Separately, compare literal command examples with the command and
flag tables generated for the same binary. Report mismatches even
when the example intentionally shows a failure. Review these as
executable instructions, separately from prose. Never run commands
copied from a document.

## Interpretation

Inspect source or tests where available before proposing a correction.
Count no external human review. Keep unresolved cases out of confirmed
counts. Include regression cases for incompatible outcomes and for
legitimate differences in scope. This study estimates the cost of a
review queue. It cannot measure recall on unknown contradictions.
Keep all findings out of scoring and automatic fixes.
