# Qualification protocol for the em-dash frequency warning

Issue #26 calls for a per-rule review of positives, negatives, findings on
clean blocks, and uncertainty. This round covers `format.em-dash-frequency`
at engine revision `8ad731ff45cb0f2a06c5e92df7e3a9e387a13637`, in the
builtin technical profile. Its configured behavior is fixed before sampling.
The development evidence is ADR 0056, ADR 0058, and the Unicode replay for
#675. Confirmation uses different repositories.

## Select confirmation pages

Use two GitHub commit searches, sorted by committer date ascending. Take the
first two pages of up to 100 results per search. Save the returned candidate
IDs before fetching their source.

- `"remove em dashes" committer-date:2026-12-01..2026-12-26 merge:false`
  supplies punctuation edits. Require a single parent, one modified Markdown
  file in the commit, and a drop of at least two literal em dashes across the
  file versions. Use the first 20 eligible pairs in search order.
- `"update readme" committer-date:2026-12-01..2026-12-02 merge:false`
  supplies a comparison sample independent of the em-dash count. Require a
  single parent and one modified README Markdown file in the commit. Use the
  first 20 eligible post-edit pages in search order.

Keep one commit per repository across the two searches. Exclude forks,
Unswell, and repositories in the pinned source manifest behind the #675
replay. Require readable public UTF-8 files of 80 to 1,600 whitespace-separated
words. Apply the range to both sides of a pair. Freeze the available selection
with Git revisions, source hashes and exclusion counts before review. If a
quota is short within the fixed search window, record the shortfall.

## Editorial reference

One named assistant reviews the complete page in shuffled order without
engine findings, the pair side or the commit message. Review the document's
English prose and structural MDX or code boundaries where applicable. A
positive document has a recurrent use of em dashes that warrants an editing
suggestion. Record at least two distinct opportunities to improve punctuation
or sentence flow while preserving meaning. Repeated template labels may
justify one document finding when the repeated separator obscures the layout.
A negative document has no actionable recurrent use, even if it has uses that
should be kept. Preserve meaningful omissions, ranges, separators in
structured references, quotations, and legitimate isolated asides. Mark a
judgment uncertain where the role of the punctuation cannot be determined.

Record a rationale and original UTF-8 byte spans for the positive evidence.
Two distinct spans on one source line can support a positive. On each reviewed
page, select up to one clean prose block by this priority: the first clear
block with a justified em dash, otherwise the first clear substantive prose
paragraph. Skip ambiguous blocks and structural headings. Prefer the
punctuation-bearing block so the sample tests legitimate typography. Freeze
the reference labels before scoring. The pair membership is available after
the review to compare the rule with what the commits changed.

## Score the frozen set

Document recall credits a report on a positive document. Localized recall
requires the report to overlap every selected reference span on that page.
A false positive is a negative document with a report. Report the two cohorts
separately and also summarize the combined study. Publish denominators,
descriptive Wilson 95% intervals, uncertain cases and analysis errors. The
intervals treat pages as units and do not adjust for dependence within pairs.
Treat a failed analysis as incomplete and report it separately. The
clean-block measure is the share of selected clean blocks that contain an
original location of the document finding.
That tests attribution by the report. The rule has no independent block gate.

The soft-default target in #26 is 85% observed precision with at least 15
positive and 15 negative document references. A disposition also considers
the interval, the number of reports, the comparison cohort, and clean-block
errors. A hard-default claim requires its own review under the 98% target.
A small or enriched sample supports only a claim about agreement with the
stated review on these pages. The historical human-edit measurements remain
separate. Keep earlier records frozen. A matcher change after this review
requires a new confirmation sample.

## Supplemental selection

The fixed punctuation search yielded eight eligible pairs. Before reviewing
any page or reading engine outputs, a second search was registered to make
the positive reference floor attainable. It uses
`"remove em dashes" README committer-date:2026-11-15..2026-12-26 merge:false`
with the same ordering and two-page limit. It excludes all repositories in
the primary selection. It admits a commit with one to three files if all are
modified Markdown files and uses the first eligible README in
lexicographic path order. The size and punctuation-edit bounds stay fixed.
Take up to 16 new pairs and report this supplemental cohort separately.
