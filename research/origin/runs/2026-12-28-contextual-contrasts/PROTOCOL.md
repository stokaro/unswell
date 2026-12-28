# Frozen screens and review draw

Read the [source split and rubric](DESIGN.md) first. On 12 Atlas pages
and 1,427 .NET pages we saw 1,157 markers. The normal rule highlighted
272 of them. A shared noun within a single comparison often names a
technical category. We therefore look back one sentence for shared
words. The focused screen selected 28 development markers.

## Measurements

Run Unswell twice on the same complete page. Use the technical policy
with only `syntax.paired-contrast-density` explicitly enabled and its
allowance set first to zero, then one. Compare the returned locations
to verify the groups with multiple events. One note can cover several
markers. Count all locations, primary and related, once each. Keep
the three clause forms and both locations of any paired about formula.

The [screen](contrast.py) masks bytes that the parser excludes before
looking for these properties.

- **Near.** A preceding marker occurs in the same eight-sentence group
  and block, in this sentence or one sentence back.
- **Link.** An explanatory expression such as `because`, `, so` or
  `which means` precedes the marker in the same sentence.
- **Echo.** Two different English words on the right of the marker also
  occur in the previous sentence. Stop at the first comma, semicolon,
  colon, full stop, exclamation point, question mark or em dash. Require
  four or more ASCII letters, excluding the fixed stop list. Allow up
  to eleven bytes of whitespace with at most one LF between sentences.
- **Focus.** An echo or a near marker with a link. Skip a right side
  containing a digit, a masked byte, an at sign or one of the explicit
  condition, obligation or failure words in the script.

The normal allowance is the baseline. Near, link and echo are diagnostic
comparisons. Focus is the primary proposal. No screen rewrites text.

For generation, average the change in markers per 1,000 Unswell prose
words across all six versions of each source, then across sources in a
repository. Require the complete group. Describe editing separately
using available complete edits. For MicrosoftDocs average the paired
difference within each repository using only complete pairs. Use the
one-sided exact sign test on repository changes outside ±1e-10. Adjust
the five screens and all-markers baseline together by Holm within each
comparison. Generation and disclosures must both support a direction
at 0.05 to call it consistent. This test concerns association only.

## Editorial sample

Within each of Ptah, controlled writing and MicrosoftDocs, keep pages
with one to eight markers. Count duplicate text once for review, in
load order. Sample up to ten pages with a focus hit, five more with a
normal note and four more with only singletons. Sort within each cell
by SHA-256 of `contrast1/` plus the lowercase file digest. Shuffle the
combined pages using `sheet1/` with the same method. Do not top up
empty cells. This enriches the review for rare hits. Keep zero-hit
pages and pages over the cap in the volume and association tables.

Show each marker with surrounding text. Use page number and starting
byte as the opaque key. Inspect the source for additional context
when needed. Freeze each decision with a reason and each cut with a
proposed revision. Report cut agreement among selected markers and
coverage of reviewed cuts, with counts of keeps and uncertainties.
Report the selection by cell and the effect of dropping each reviewed
page in turn. These descriptive ranges address sensitivity to a single
page. They do not measure rater variation. A stricter screen must keep
at least as many cuts as the normal rule and reduce non-cuts to warrant
another trial. Fewer than five reviewed cuts leaves that decision open.

## After the review

How much of the result depends on the page limit? The [additional
review](README.md#check-every-focused-hit) covers all the locations
that passed the focused screen outside the initial sample.
