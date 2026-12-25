# ADR 0001: own source maps and adapt the English backend

Status: accepted for the experimental alpha.

Unswell needs original UTF-8 byte ranges after removing Markdown syntax, comment
markers and string delimiters. The public document model must also work with another NLP
provider without exposing vendor types.

## Extraction decision

Use gotreesitter's block and inline grammars for Markdown/GFM and its source
grammars for comments and strings. This replaces the initial Goldmark adapter.
Own the normalized-text to original-byte map in Unswell. Each byte maps to a rune or
escaped entity; a finding may therefore contain several discontiguous segments.
Inline code, URLs and other protected atoms insert a boundary marker with spacing.
They do not join surrounding words or count as prose in density denominators.

Use Go's parser and AST for comment selection. Read the selected comment bytes
from the original source. `ast.CommentGroup.Text()` is unsuitable because it
normalizes comment markers, directives and whitespace. Even `ast.Comment.End()`
can undercount CRLF bytes because the AST comment text omits carriage returns;
the extractor finds the original terminator from the AST's starting offset.

Use grammar DFAs with their attached scanners. The registry's C-family token
factory misclassifies C++ raw strings; the DFA regression retains the literal's
content and exact range. Strict parsing, error-node checks and a Python orphaned
string-delimiter check reject known partial-tree cases. The adapter bounds parse
time and nesting and propagates context cancellation.

Select the compact full-parse route explicitly for each C++ parser. The
gotreesitter update from 0.53.0 to 0.55.0 changes the implicit route to production,
which marks valid empty raw-string content as a missing token. The defect also
reproduces on 0.55.1. The compact route preserves the previously selected behavior
without relaxing missing-node checks or changing the process-wide default for
other library users. Blackbox tests cover empty tagged and untagged literals,
encoding prefixes, surrounding prose, source ranges, reuse, and malformed input.

Select the production route explicitly for each C parser. From gotreesitter
0.58.0 the C grammar runs by default on a parser core that follows the reference
C runtime. There the escape of a line continuation ends after the carriage
return, so a string literal continued across CRLF loses its closing quote and
the file is rejected. The production route keeps the engine used through 0.57.0,
which reads that literal. In 0.58.0 the C++ grammar does not run on the new
core. A blackbox test holds the continuation for both formats.

The pinned Markdown scanner accepts pipe-only lines as delimiter rows, which can
interrupt a table before an empty data row. Prepare its block input with one
synthetic marker per empty cell on those lines. A sorted insertion map translates
every node span back to original bytes; inline parsing never sees the markers.
This also lets the grammar recognize adjacent pipes as empty cells. The adapter
does not identify table boundaries: the block grammar still decides whether the
line belongs to a table, paragraph, quote or protected block. A lone pipe remains
unchanged because GitHub's GFM renderer does not accept it as an empty table row.
The pinned grammar can leave orphaned delimiter tokens for this boundary; reject
that incomplete tree rather than silently omitting the following prose.

Decode an owned inline grammar instance and keep a tilde that has no tilde
beside it out of the strikethrough delimiters. From gotreesitter 0.58.0 the
inline scanner follows the reference scanner and opens a strikethrough at a
single tilde. When nothing closes it, as in `~90 rows in **all** tables`, the
grammar drops the strong emphasis after it without an error and its delimiters
reach the prose. The adapter returns no delimiter token for such a tilde, as
the scanner did through 0.57.0, and leaves the shared grammar unchanged.
Blackbox tests cover approximations, paths, both strong delimiters, paired
single tildes, and double-tilde strikethrough.

The block scanner can flatten the first block's wrapper and needs a line ending
to finish some nodes at EOF. Frame nonempty block input with a synthetic paragraph
and blank line, and append one LF when missing. Record every framing byte in the
same insertion map. The leading paragraph maps to an empty original range and
is never extracted. The grammar retains actual quote, code, HTML, and reference
wrappers; the adapter does not infer those kinds from source lines. Heading
structure and original ranges remain intact at EOF. Original bytes, hashes,
inline text, and reported spans exclude the framing. Strict tree validation and
orphaned-delimiter checks still apply; this is not a fallback for arbitrary
parser errors.

An alternative of stripping Markdown markers or using normalized Go comment text
would be smaller but loses entity, emphasis and CRLF coordinates. The extraction
tests retain exact expected original ranges rather than searching the normalized
text back into the source. This also handles repeated words without ambiguous
reverse lookup.

## NLP decision and comparison

Use Prose v3.2.1's separate `tokenize`, `segment` and `tag` packages. The root
Prose package would load an unnecessary entity model. Add an explicitly shallow
NP/VP/PP tag-run chunker. Do not advertise lemmas or dependency parsing.

`TestSegmentationBackendComparison` runs both Prose's segmenter and the generic
neurosnap Punkt tokenizer with the same bundled English training data. On the
four retained abbreviation, version, quotation and Unicode cases, both returned
the expected two sentences. Prose also passed exact byte-slice assertions. This
small comparison establishes adapter compatibility, not superior accuracy.

Choose Prose for the integrated offset-aware token and POS interfaces, immutable
shared model loading and its sentence-specific customizations. A direct neurosnap
adapter remains viable if the Prose boundary contract changes. The provider
interface keeps that replacement separate from rules and reports.

Punkt's abbreviation rule deletes the break after a dotted identifier or version
such as `chi.Router.` and cannot restore it before a protected code span. The
provider repairs that one boundary after segmentation, in `nlp/english/boundaries.go`,
and records the change in its identity version (`boundaries-v1`) so feature and
preparation hashes change visibly. Upstream Prose is not patched.
`TestRepairedSentenceBoundaries` holds the positive and negative cases.

Reproduce with:

```sh
go test ./nlp/english -run TestSegmentationBackendComparison -v
go test ./nlp/english -run '^$' -bench BenchmarkProseSegmentation -benchmem
go test ./extract
```

One development measurement on an Apple M3 Pro, macOS arm64, Go 1.27.0 measured
5,298 ns/op, 1,595 B/op and 56 allocations for the retained short segmentation
benchmark. This is a component measurement, not the full-document performance
acceptance test or a cross-platform guarantee.

## Limits

POS tags and chunks are statistical or shallow features. They do not establish
grammatical correctness. Domain terms, abbreviations, markup edge cases and long
technical documents need broader evaluation. Model identities and upstream
distribution notices are recorded in `THIRD_PARTY_NOTICES.md` and the result
manifest. Editorial probability remains unavailable without an independently
validated revision model.
