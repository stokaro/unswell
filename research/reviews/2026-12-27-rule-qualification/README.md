# Qualification review of the em-dash frequency warning

This round of [#26](https://github.com/stokaro/unswell/issues/26) evaluates
`format.em-dash-frequency` at `8ad731ff45cb0f2a06c5e92df7e3a9e387a13637`.
Keep its experimental, advisory disposition. The warning has zero score
weight and no gate in the technical and strict profiles. Its confirmation
precision was 40%, below the 85% soft-default target, and the sample contained
six of the 15 positive references required for a stable rule.

## Confirmation

OpenAI Codex (GPT-6, one assistant) reviewed the source pages under the
[protocol](protocol.md) before the builtin technical profile ran on them.
The protocol fixed the search windows and the scoring rules. The primary
punctuation search yielded eight of its planned 20 pairs. The supplemental
search added 16 pairs before labeling began. The comparison search supplied
20 ordinary README pages. Together they cover 68 source versions from 44
repositories outside the development replay.

| Cohort | Pages | Positive | Negative | Uncertain | Reports accepted | Negative documents reported | Clean blocks touched |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Primary punctuation edits | 16 | 1 | 15 | 0 | 1/6 | 5/15 | 5/16 |
| Supplemental punctuation edits | 32 | 5 | 27 | 0 | 5/9 | 4/27 | 9/32 |
| Comparison README pages | 20 | 0 | 11 | 9 | — | 0/11 | 0/11 |
| Combined | 68 | 6 | 53 | 9 | 6/15 | 9/53 | 14/59 |

All 68 analyses completed. Two of the 17 reports were on pages marked
uncertain and are omitted from precision. Nine comparison pages were
uncertain because the prose was outside the English review or too limited
for a reference judgment.

| Measure | Observed | Descriptive Wilson 95% interval |
| --- | ---: | ---: |
| Precision on reviewed reports | 6/15 (40.0%) | 19.8%–64.3% |
| Document recall | 6/6 (100%) | 61.0%–100% |
| Recall of documents with all selected spans matched | 6/6 (100%) | 61.0%–100% |
| Negative documents with a report | 9/53 (17.0%) | 9.2%–29.2% |
| Selected clean blocks with at least one reported location | 14/59 (23.7%) | 14.7%–36.0% |

Each page labeled positive or negative supplied one clean block. A clean
block is an acceptable part of its source document, including a document
that also has actionable dashes elsewhere. The rule emits a document-level
finding, so this measure counts the clean blocks that contain an associated
source location.

The reports on the 24 edit pairs occurred on 15 before versions and zero
after versions. The other nine pairs had no report on either side. Nine
of the 15 reports that disappeared were on pages where the reviewer judged
the dash uses acceptable, often because they consistently separated labels
from descriptions. A commit that drops punctuation shows what changed.
The editorial labels add context about whether revision was warranted.

- `cebc66b381dc` is a positive. The marks on lines 21 and 94 introduce
  complete clauses in separate invitations. Splitting the clauses preserves
  both invitations and removes the repeated construction.
- `0687b4cc973b` is a negative. The finding touches the clean block on line
  51, which uses a consistent separator for a feature label and its details.
- `7cdfbfc6fc31` is a negative. The finding covers a bounded aside on line 3
  and separators in a parallel file inventory later in the document.

The intervals describe this review. The punctuation cohorts overrepresent
edits that remove dashes, the page-level intervals ignore pairing, and the
comparison cohort has few eligible English pages. The estimates describe
agreement with one named assistant on this sample under
[ADR 0041](../../../docs/adr/0041-assistant-review-acceptance.md) and
[ADR 0052](../../../docs/adr/0052-claims-follow-human-references.md).

## Historical report frequency

[Historical load](historical-load.csv) records the current catalog state,
builtin profile dispositions, and pages with an unsuppressed finding for all
63 rules. `off` means disabled. The two profiles analyzed 121 frozen
documentation pages and 566 historical README pages from the
[human-reference corpus](../2026-11-12-human-reference/README.md). Two README
analyses were incomplete and are excluded from the per-rule counts. The
em-dash warning reported on 2 of 121 documentation pages and 1 of 564
complete README pages in each profile. These are counts of reports on
historical pages whose individual findings were left unadjudicated in this
round. They provide context on how often a reader sees the warning.

For the historical tally, use the base versions of `set: prs` in
`sentences.jsonl.gz` and the `group: human` entries in `page-index.jsonl.gz`
from the human-reference corpus. Run the builtin technical and strict
profiles at the pinned revision without project configuration. For each
catalog rule, count each complete page with at least one unsuppressed
finding once per profile.

[ADR 0058](../../../docs/adr/0058-default-rules-quiet-on-human-pages.md) records the
earlier edit-direction evidence behind the advisory warning. The
[Unicode replay](../2026-12-27-unicode-prose/README.md) records the source
version recovery used for the historical inventory. This round qualifies no
stable default and leaves the broader per-rule work in #26 open.

## Replay

[Search candidates](candidates.json), [pinned sources](sources.json),
[frozen editorial labels](review.json), [engine locations](findings.json),
and [cohort metrics](summary.json) are available for inspection. Source
locations use original UTF-8 byte offsets and one-based line numbers.

Run `python3 recount.py` in this directory to check the frozen files and
recompute the published metrics. To verify the engine measurements, build
the CLI at the pinned revision with Go 1.26.0 and set the build commit using
`-ldflags '-X github.com/stokaro/unswell.BuildCommit=8ad731ff45cb0f2a06c5e92df7e3a9e387a13637'`.
Download each pinned `repository`, `commit`, and `path` from `sources.json`
as `<id>.md` into a separate directory with no project configuration. Then
run `python3 recount.py --cli /path/to/unswell --sources /path/to/sources`.
The replay verifies the source hashes, build revision, analysis completion,
and all recorded locations.
