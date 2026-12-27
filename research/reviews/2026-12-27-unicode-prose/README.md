# Unicode normalization and hidden-character diagnostics

This record covers [#675](https://github.com/stokaro/unswell/issues/675).
The baseline was `a2d5ae676120787e896cdf6da1d15de1feae16a7`. Both versions
ran with Go 1.26.0 and the builtin technical and strict profiles. The rule uses
Unicode's default-ignorable property, single-letter UTS #39 look-alikes, and the
contexts specified in the issue. The rule uses the specified character
properties and script contexts across the development and test sets.

The [human reference](../2026-11-12-human-reference/README.md) provides the
input IDs and the original repositories, commits, and paths. The documentation
selection comes from `sentences.jsonl.gz`, the README and page-index selections
from `page-index.jsonl.gz`, and the de-slop selections from
`deslop-pairs.jsonl.gz`. The two sides of an edit use the recorded commit and
its first parent. Forks supplied three files at their recorded commits when the
original repositories returned 404. The recovered documentation file matched
the published SHA-256.

## H. Findings on human pages

| Test corpus | Pages | Pages with a hidden-character finding | Share |
| --- | ---: | ---: | ---: |
| Historical documentation | 61 | 1 | 1.64% |
| Historical README files | 566 | 2 | 0.35% |

Two README analyses returned an incomplete result in both builds. Even if both
had an additional finding in the unread prose, at most four README files
would have a finding (0.71%). Both samples meet the 5% bar, so
`format.hidden-character` ships enabled as a warning with zero score weight.
Projects may assign it a gate through their own policy.

## S. Results on pages without the relevant characters

For each readable source, the comparison checked the full findings, word,
block and sentence counts, signal counts, three readings and index in both
profiles. Classification used the extracted prose before normalization,
including decoded entities, and accounted for source BOMs and mixed-script
findings. The three incomplete analyses produced the same error in both
builds. Their available analysis was included in the comparison.

| Record | Source versions compared | Without relevant characters | Changes in that group | With relevant characters |
| --- | ---: | ---: | ---: | ---: |
| Documentation development | 60 | 58 | 0 | 2 |
| Documentation test | 61 | 58 | 0 | 3 |
| Historical README files | 566 | 547 | 0 | 19 |
| Page index, main | 826 | 735 | 0 | 91 |
| Page index, reserve | 246 | 221 | 0 | 25 |
| Page index, web edits | 228 | 190 | 0 | 38 |
| De-slop development | 1,840 | 1,622 | 0 | 218 |
| De-slop test | 1,144 | 990 | 0 | 154 |
| **Total** | **4,971** | **4,421** | **0** | **550** |

Records can refer to the same pinned source. There were 150 distinct source
versions that still returned 404, representing 186 records. S holds for the
sources that could be retrieved. [Unavailable sources](unavailable-pages.jsonl.gz)
lists the identifiers and Git revisions outside the comparison.

[Results for the 550 affected records](affected-pages.jsonl.gz) contains both
builds' counts, readings, index, findings per rule, and a digest of the complete
findings, including locations. The files are gzip-compressed JSON Lines and
contain no copied prose.

## Hidden-character reports on the de-slop test pairs

Twenty-five pairs had unavailable source versions. The following counts are
pages with at least one finding of each kind among the 572 readable pairs.
They carry no pass threshold and add no signal to the page index.

| Kind | Before the edit | After the edit |
| --- | ---: | ---: |
| Default-ignorable character outside a preserved context | 3 | 3 |
| Greek look-alike in a Latin word | 1 | 1 |
| Cyrillic look-alike in a Latin word | 0 | 0 |
| Fullwidth Latin letter | 0 | 0 |
