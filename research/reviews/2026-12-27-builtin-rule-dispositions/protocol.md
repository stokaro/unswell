# Builtin rule disposition protocol

Pin the engine and catalog at `c35f2999b05127854bfaa797e70a478ce6016ff0`. Review
every rule enabled in either builtin technical or strict, including rules with
empty policy inputs. Evaluate rule precision separately from profile and index
gates. The two profiles share source pages and are paired measurements.

## Evidence

Use the historical documentation and README records and the assistant panel as
opened evidence. Preserve the earlier em-dash confirmation and its disposition.
Check rule examples and profile behavior separately from editorial review.

Select fresh repository README pages with GitHub repository search. Take one
page of at most 100 results per language for Go, Python, and TypeScript, ordered
by stars descending, using `created:2026-11-15..2026-12-24 archived:false
fork:false`. Order candidates within each language by SHA-256 of their lowercase
repository name. Exclude Unswell and repositories named by the earlier human
reference, assistant panel, and em-dash confirmation source manifests. Require
public UTF-8 `README.md` at a pinned default-branch commit, with 100 to 1,200
whitespace-separated words and at most 128 KiB. Take up to 16 pages per language
as the comparison set. Inspect up to the next 48 eligible pages per language
for the separate contextual samples below. Keep the candidate order, exclusions,
and source hashes. A repository occurs in just one comparison or contextual pool.

For `filler.wordy-phrase`, take the first 30 contextual pool pages containing a
case-insensitive occurrence of a currently listed phrase in extracted prose.
For `filler.nominal-support`, take the first 24 with a support verb and nominal
construction from its current source contract. A pool page may serve both target
rules. Ordering between languages is by the same repository digest. Select spans
for review without looking at whether either profile reports them. Record the
contextual samples separately from the comparison sample. They are deliberately
enriched, and a sample with too few eligible pages keeps its observed size.

## Mature-repository supplement

The first selection yielded 48 comparison pages and 60 contextual pool pages.
The two predeclared surface screens selected zero contextual references. Before
reviewing or opening any engine finding, add one search per language using
`created:2016-01-01..2021-12-31 stars:300..3000 archived:false fork:false`.
Use the same ranking, exclusions, and pinning, and exclude all repositories
that already enrolled in the first pool. Raise the page ceiling to 2,100 words
for this cohort. Use the first eight eligible pages per language for a separate
mature comparison group and up to the next 48 for the same two contextual
screens. Pool caps and judgment criteria apply across the original and
supplemental contextual source pools.

## Review and disposition

For the comparison pages, review distinct report locations in page context,
including flags present in only one profile. At a shared location, reuse the
same reference judgment. Record `positive` when the report supports an
actionable revision under its rule statement, `negative` when the text already
serves its purpose, and `uncertain` when the evidence is insufficient. Report
observed precision with a descriptive Wilson 95% interval by profile. Report
unreviewed or incomplete inputs explicitly. A no-report rule has no precision
estimate. For document findings, record clean related locations separately from
the verdict on the overall finding when they can be located.

For the two contextual samples, record original source spans and an editorial
rationale before scoring. Count misses where the findings do not overlap the
selected reference span. Collect one independently selected clean paragraph on
each usable comparison page, with a source rationale, and report finding
locations on those blocks separately. A paragraph can be clean for one rule
even if another rule reports there.

Apply the 15-positive and 15-negative reference floors and the 85% soft and 98%
hard precision targets to any stability claim. The scope of a stability claim
also depends on confirmation, uncertainty, source localization, and profile
policy. Retain the experimental or advisory disposition where evidence is
missing or contradictory. A workspace's explicitly configured word list is a
policy assertion. Test that contract separately from the builtin empty list.
