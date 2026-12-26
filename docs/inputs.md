# Input formats

Unswell checks English prose for formulaic AI-style wording before it reaches
code or documentation. Syntax grammars locate the prose; the editorial rules
and English NLP backend analyze that text locally.

| Format | Filename examples | Prose regions |
| --- | --- | --- |
| `text` | `notes.txt` | Paragraphs |
| `markdown` | `README.md`, `guide.markdown` | Headings, paragraphs, list items and GFM table cells |
| `mdx` | `guide.mdx` | Markdown prose between JSX tags; expressions, attributes and ESM declarations are excluded |
| `go` | `client.go` | Comments, interpreted strings and raw strings |
| `javascript` | `app.js`, `view.jsx`, `module.mjs`, `module.cjs` | Comments, quoted strings and static template fragments; JSDoc tag and example lines are excluded |
| `typescript`, `tsx` | `client.ts`, `module.mts`, `view.tsx` | Comments, quoted strings and static template fragments; tag and example lines of `/**` comments are excluded |
| `python` | `app.py`, `types.pyi` | Comments, strings, docstrings and static f-string fragments |
| `rust` | `lib.rs` | Line and block comments, quoted and raw strings |
| `java` | `Client.java` | Comments, strings and text blocks; Javadoc tag lines are excluded |
| `c`, `cpp` | `client.c`, `client.cpp`, `client.hpp` | Comments, strings and C++ raw strings |
| `csharp` | `Client.cs`, `script.csx` | Comments, quoted, verbatim and raw strings, and static interpolation fragments |
| `yaml` | `config.yaml`, `workflow.yml` | Comments, plain and quoted string values, literal and folded block scalars |
| `bash`, `sh` | `check.bash`, `check.sh`, `.bashrc`, `.profile` | Comments, quoted strings and heredoc text; program-shaped literals are excluded |
| `zsh` | `check.zsh`, `.zshrc`, `.zprofile` | Common shell comments and quoted strings through the Bash grammar; program-shaped literals are excluded |
| `fish` | `check.fish` | Comments, single-quoted strings and static double-quoted fragments; program-shaped literals are excluded |
| `powershell` | `check.ps1`, `module.psm1`, `data.psd1` | Comments, quoted strings and here-strings; program-shaped literals are excluded |

GitHub Actions workflow `run` values use the selected shell grammar by default.
Comments and messages retain original YAML coordinates; script syntax stays
outside prose metrics. Unknown shells and unresolved expressions have explicit
exclusion reasons; the [extraction policy](extraction-policy.md#github-actions-scripts)
describes shell selection, context overrides, and ordinary scalar mode.

Use `--format` to select a grammar explicitly. For example, a C++ header named
`client.h` needs `--format cpp`; `.h` defaults to C. Recursive discovery uses the
extension and shell startup-file patterns in the effective configuration.
Extensionless inputs can use a recognized shebang; pass them explicitly or add
their paths to `files.include`. Shebangs are inspected as text: no source,
interpreter, substitution or generator is executed.

Plain text excludes bounded C examples following a colon-ended introduction when
the example is more deeply indented. A C declaration, preprocessor directive, or
complete call list must also pass the C syntax parser. One call alone needs a
semicolon; a bare signature list needs at least two calls. The `plain-code`
exclusion preserves the original byte range and separates surrounding prose.
Recognized examples have limits: 128 lines and 16 KiB, with at most 100 parser
candidates per document. Exceeding the candidate count is an operational error.
Unknown, malformed, mixed prose/code, and oversized regions remain eligible prose.
Indentation alone does not cause exclusion; neither does an annotated API list.
Other embedded languages remain outside this recognition. Conventional omitted C
statements (`...` alone or `{ ... }`) are normalized only in a private parsing buffer.

Markdown uses gotreesitter's block and inline grammars, including GFM tables and
task lists. Inline code, fenced and indented code, HTML, image syntax, link
destinations and front matter are protected; link labels remain prose. Quoted
blocks are excluded unless `analysis.include_quotes` is enabled.

MDX uses the same Markdown grammars after excluding JavaScript/JSX syntax.
The JavaScript grammar validates import/export blocks, expression containers,
and entire tags, including lowercase tags with brace-valued attributes.
Imports and exports start at column one after a blank line (or at the start
of the file) and end at a blank line or EOF once
the JavaScript parses. Multiline declarations can contain blank lines.
Prose between component tags remains checked. Expressions, attributes, and ESM
strings are excluded even when they contain human-readable text; no component
or expression is evaluated. These regions carry `mdx-expression`, `mdx-tag`,
and `mdx-esm` exclusion reasons. Expressions insert protected boundaries.

MDX supports fragments, nested components, and indented headings, lists and
paragraphs. An attribute may carry a name that JavaScript reserves (such as
`class` or `for`). Fenced and inline code remain protected. As in
[MDX syntax](https://mdxjs.com/docs/what-is-mdx/), literal opening braces and
angle brackets must be escaped; comments use `{/* ... */}`. MDX comments
are excluded expression content; they do not activate Unswell suppressions.
Use configured suppressions when needed. This adapter extracts prose; it does
not compile MDX or resolve its components, exports, or rendering behavior.
For Docusaurus compatibility, an ATX heading may end with a classic `{#id}`
anchor using a simple ASCII ID (letters, digits, hyphens, underscores, or dots).
Unswell excludes that anchor as `mdx-heading-id` while retaining the
heading text and its original source coordinates. The exception is narrow:
`{#id}` stays invalid in ordinary MDX expressions and elsewhere in a page.

Malformed expressions, unmatched tags and exhausted parsing limits fail
extraction. The boundary pass permits 128 candidate delimiters per construct,
128 nested components and a total JavaScript parse-input budget of 16 times the
source size plus 64 KiB. Indentation normalization permits 16 passes. Source
bytes stay unchanged; all masking and indentation changes have mapped positions.
The `mdx` context override accepts the same values as `markdown`.

Empty GFM data rows retain the table-cell context of following rows. Blank lines
and other block boundaries still end the table. The adapter uses a mapped block
parser input to work around the pinned scanner's empty-row handling; inline prose
and reported ranges always come from the original source.

Markdown inputs may end without a final newline. The block parser receives
mapped framing to retain the first block's grammar wrapper and finish the last
block. The framing never becomes source text or part of a reported range. Headings
retain their structure at EOF, and leading protected blocks retain their exclusions.

Nested lists preserve their prose and source ranges beyond four levels (including
when several levels end at the same byte). A leading BOM does not change list
indentation. Extraction still rejects syntax nesting beyond 128 grammar nodes.

Original UTF-8 byte coordinates survive CRLF, escaped Unicode, Markdown entities,
emphasis and removed delimiters; a decoded character points to its full original
escape. Interpolation expressions and command substitutions insert protected
boundaries so words on either side cannot form a false phrase. Strings nested
inside an interpolation are checked as separate literals.

C and C++ accept a function-like macro used as a statement with a block and
no semicolon (such as `list_for_each(pos, head) { ... }`). The call is blanked
in a copy, so the block keeps its offsets. That holds only when the call
contains no comment or string; any other incomplete tree stays an error.

TypeScript and TSX accept type-only wildcard re-exports, including
`export type * as names from "./types"`. The pinned grammar rejects the `type`
modifier; Unswell recognizes the token sequence and blanks that token in a copy.
The complete source must parse again without errors, with every changed sequence
confirmed as a re-export. Comments and strings keep their original bytes and
positions; other malformed syntax remains an error.

Go retains its standard parser's comment grouping and metadata (generated-file,
directive and cgo). The syntax tree validates source structure and supplies strings.
Go doc-comment grammar separates comment paragraphs and list items; it protects
indented examples. Explicit `markdown_strings` selectors apply Markdown grammar
to decoded static literals. See [structured source prose](extraction-policy.md#structured-source-prose)
for selection, context precedence, and the `go_comments: plain` override.
Import paths, JavaScript/TypeScript re-export module paths, and Go struct tags are
excluded as technical metadata. Strings in exported declarations remain checked.

Every region that extraction leaves out is recorded on the document with its
byte span and a reason, and saved reports carry that list. The reasons include
the following.

| Reason | Region |
| --- | --- |
| `directive` | A shebang or a [tool directive comment](#directive-comments) |
| `comment-code` | An indented example in a comment |
| `doc-tag`, `doc-example` | A line in a tag or example section of a [documentation comment](#documentation-comments) |
| `embedded-program` | A shell literal that [holds a program](#programs-in-shell-literals) |
| `byte-literal` | A Python byte literal |
| `non-utf8-literal` | A literal whose decoded bytes are not UTF-8 |
| `interpolation` | An expression inside a string |
| `config:<id>: <reason>`, `config:context-disabled:<context>` | A region that a configured exception or context set leaves out |

For a `non-utf8-literal` the full literal range is omitted from prose;
neighboring comments and text strings remain checked. Byte escapes that together
form UTF-8 (such as Go `"\xc3\xa9"`) remain text. Invalid source encoding still
fails before extraction, and an input containing only excluded data still reaches
the empty-scan gate.

Every format applies one language check per prose block: a block with at least
20 letters, more than half of them outside the Latin script, is not English
prose. The engine records it as a `non-latin-prose` exclusion with its source
range and checks the other blocks of the document. The block keeps its position:
block numbering and finding fingerprints in the same document do not move.
When this check excludes every block of a document, the document has no prose
words and reaches the empty-scan gate. The gate judges the checked blocks only:
a file that is mostly non-Latin prose passes or fails on its English remainder.

YAML keys, aliases and resolved non-string values are recorded as exclusions.
Anchored strings are checked where they are defined; aliases are not expanded.
The grammar supplies source spans, and the existing YAML decoder supplies scalar
values (including folding, chomping and explicit tags) without constructing
application objects. A disagreement between the two parsers fails analysis.
YAML embedded scripts remain string values; they are not executed or recursively parsed.
SQL, JSON, identifiers, and fixed protocol strings also remain selected text unless
the project supplies a [reasoned exception](extraction-policy.md#literal-data).

Choose checked contexts globally or per format with the
[extraction policy](extraction-policy.md): omitted settings check every supported
prose context, and language overrides replace that set.

## What the text of a block leaves out

The rules, the word counts, and the [AI-sounding index](ai-sounding-index.md) read
the text of a block as a reader sees it on the page. This holds for every format.

A character that shows nothing takes no part in the text. Those are the code
points with the Unicode property `Default_Ignorable_Code_Point`: the soft hyphen,
the zero-width characters, the word joiner, U+FEFF, the direction marks and
controls, the variation selectors, and the tag characters. So `important` with a
zero-width space in it is the word `important`, for a phrase list and for a gate.
A character reference such as `&#8203;` or `&shy;` and an escape such as `\u200b`
in a string are decoded first, and then the same holds for them.

Two kinds of characters read as the one they look like:

| In the source | In the text |
| --- | --- |
| U+2010 HYPHEN, U+2011 NON-BREAKING HYPHEN | `-` |
| U+2015 HORIZONTAL BAR, U+2E3A TWO-EM DASH, U+2E3B THREE-EM DASH, U+FE58 SMALL EM DASH | U+2014 EM DASH |

An en dash stays an en dash, and a no-break space is a space. Letters are never
folded. A Cyrillic `о` in a Latin word therefore still hides that word from the
other rules, and [`format.hidden-character`](hidden-characters.md) reports it.

The source map keeps every byte. A finding on a word covers the characters hidden
in it and right after it, and `unswell fix` leaves them where they are. A block
that holds nothing else is no prose and gets no finding. The Markdown grammar
skips U+FEFF at the start of a paragraph, so that one is outside every block.

The phrases, terms, and values of a policy or a ruleset are read in the same way.
A regular expression that needs one of these characters could never match, and
loading it is an error.

The property is computed from the tables of Go's `unicode` package, so it follows
the Unicode version of the toolchain that built the binary.

## Documentation comments

In JavaScript, TypeScript, TSX and Java, a `/**` comment follows the JSDoc and
Javadoc tag grammar. The description before the first tag is a prose block. A
line that starts with `@name` opens a tag section that runs to the next tag or
the end of the comment. Tag sections are excluded line by line: the lines of an
`@example` carry the reason `doc-example`, the lines of every other tag carry
`doc-tag`. A `@` that does not start a line, a `/*` comment and a line comment
do not open a tag section. Prose written after a tag (such as under
`@description` or `@remarks`) is not checked.

## Directive comments

A comment that starts with a prefix from the following list is an instruction
for a tool. It is excluded with the reason `directive` and ends the comment
block around it. Matching is exact and case-sensitive; a prefix that ends in a
letter or digit must be followed by a character that is not one, so `nolint`
does not match `nolinting`. A sentence that mentions a tool is prose. The list
is fixed; there is no pattern matching on other words.

| Format | Prefixes |
| --- | --- |
| every format | a shebang; `-*-`, `@generated`, `Code generated`, `SPDX-`, `coding:`, `coding=`, `unswell-`, `vi:`, `vim:` |
| `go` | `#nosec`, `+build`, `go:`, `line `, `lint:`, `nolint` |
| `javascript`, `typescript`, `tsx` | `@flow`, `@jsx`, `@jsxFrag`, `@jsxImportSource`, `@jsxRuntime`, `@ts-check`, `@ts-expect-error`, `@ts-ignore`, `@ts-nocheck`, `biome-ignore`, `c8 ignore`, `deno-fmt-ignore`, `deno-lint-ignore`, `eslint-disable`, `eslint-enable`, `eslint-env`, `istanbul ignore`, `jscs:`, `jshint `, `jslint `, `oxlint-`, `prettier-ignore`, `tslint:`, `v8 ignore` |
| `python` | `flake8:`, `fmt:`, `isort:`, `mypy:`, `noqa`, `nosec`, `pragma:`, `pylint:`, `pyright:`, `pytype:`, `ruff:`, `type: ignore`, `yapf:` |
| `java` | `$NON-NLS`, `@formatter:`, `CHECKSTYLE`, `NOPMD`, `NOSONAR`, `checkstyle:`, `noinspection`, `spotless:` |
| `c`, `cpp` | `GCOVR_EXCL_`, `IWYU pragma:`, `LCOV_EXCL_`, `NOLINT`, `NOLINTBEGIN`, `NOLINTEND`, `NOLINTNEXTLINE`, `clang-format`, `clang-tidy`, `cppcheck-suppress` |
| `csharp` | `<auto-generated`, `ReSharper ` |
| `yaml` | `checkov:`, `prettier-ignore`, `renovate:`, `yaml-language-server:`, `yamllint ` |
| `bash`, `sh`, `zsh`, `fish`, `powershell` | `shellcheck `, `shfmt:` |

Unswell's own `unswell-` comments are [source suppressions](suppressions.md),
recorded with the reason `suppression-directive`.

## Programs in shell literals

In Bash, POSIX shell, Zsh, Fish and PowerShell, a quoted string, heredoc or
here-string often holds a program for another interpreter, such as a jq filter
or a Python heredoc. Such a literal is excluded as a whole (reason
`embedded-program`). Content that starts with a shebang is a program. Other
content is a program when it has at least three nonblank lines and at least
three in five of them look like code.

A line looks like code in these cases:

- The line ends with a brace or a semicolon, or it starts with a pipe.
- An operator such as `==`, `&&`, `->` or `$(` appears in it, or it is an assignment.
- A program keyword such as `import`, `def` or `SELECT` starts it.
- Two or more brackets, pipes, semicolons or equals signs appear in it.

A line that ends with a period, question mark or exclamation mark never counts
as code.

The test reads lines; it does not parse the program. So it can keep a short or
sentence-shaped program, and it can drop a message whose lines look like code.
A configured exception or a disabled string context decides before the test
and keeps its own reason. Other grammars do not run the test; select their
embedded data with an [exception](extraction-policy.md#literal-data). An
excluded literal is left undecoded, so an unsupported escape inside it causes
no error.

## Alpha limits

Each grammar parse has a time bound: five seconds plus half a second per
KiB of source. Under load, a large file therefore does not fail as a parse
timeout, and a runaway parse still stops. The C# grammar is the slowest:
about two seconds for a 19 KB file on an idle machine.

The parser uses a [pinned fork of gotreesitter 0.52.0](../research/parsers/markdown-nested-lists.md)
with a fix for repeated Markdown block closes. For Bash, an owned grammar instance
preserves the grammar's empty-value token before whitespace, allowing commands such
as `! A=x B= command` to parse. This also applies to the shared Bash subset (used for
POSIX shell and Zsh). The adapter retains substitutions, source ranges, and parser
error checks; it does not execute shell code or modify gotreesitter's global
grammar. See the [parser comparison](../research/parsers/bash-empty-values.md).

Grammar errors, partial parses and
unsupported string escapes produce incomplete analysis and CLI exit code 2;
this is not a substitute for a compiler or a language-specific linter.

Markdown and MDX degrade by block. When the inline grammar rejects one block, or
the block grammar rejects a run of lines, that part is excluded with the reason
`unparsed` and the rest of the file is analyzed. A block at which the inline
parser stops before the end of its text, such as `<ins data-ad-format=>`, is
rejected in the same way; a timeout is still an error of the file. At most eight such runs are
excluded per file; a file that needs more fails as a whole. A run that holds half
of a fenced block extends to the closing fence. The run is still incomplete, the
gate cannot pass, and the error names the file, the number of excluded blocks,
and the line of the first one. Findings from the rest of the file are reported.
On 2,133 public documentation pages, 15 failed as a whole before this change and
none does after it; pages that parsed before give the same findings.

Five kinds of Markdown that the grammars reject are repaired, and then they
parse completely, with no exclusion and no error. A repair changes only the
bytes that a grammar reads. Reported spans refer to the original source, and a
file that the grammars accept is read from its own bytes as before.

- An HTML block in a list item or a quote that ends at a blank line, with more
  of the item or the quote after it. The block needs four bytes. A lone `<p>`
  is not repaired, and the lines after it are excluded as `unparsed`.
- A code span that holds angle brackets, such as `` `<path to file>` ``.
- An HTML tag that never closes: a `<` with no `>` after it in the same block.
  With an attribute value in quotes, as in `<ins data-ad-slot="1"`, the tag is
  excluded like other inline HTML, up to its last quoted value. Without one,
  the bracket is literal and the text is prose, as in CommonMark. An
  unfinished tag with a later `>` in its block can still be excluded as
  `unparsed`.
- A table row with an empty cell written as two adjacent pipes.
- A list item that starts with a link whose label holds a character reference,
  such as `[Install &amp; use](#install)`.

In MDX the same repairs and exclusions apply to what the Markdown grammars
reject. An unclosed JSX element and a damaged tag or expression are still
errors of the file.

The inline grammar can also accept a block and drop a code span that holds a
`<`, as in ``Pass `<name` and `value` here.`` It gives no error. Then the rules
read the words of the span as prose, and the grammar can take the text between
two such spans for code. The extractor parses such a block again with the
bracket masked for the grammar; it does not parse a block again when the
grammar reads its spans. It uses the new reading only when the grammar returns
a code span at the bytes of each span that CommonMark pairs; otherwise the
first reading stays. The grammar rejects other blocks of this kind, such as
``Use `<total target-rule diagnostics>` here.``; those get the code span repair
of a rejected block.

In a block that the grammar accepts, an unfinished tag has the same reading.
There the grammar reads `<ins data="x"` as text; the extractor therefore applies
the rule above to such a block too. It excludes the tag only when the grammar then
returns an HTML tag at its bytes and reads the rest of the block as before. With
no quoted value, a comparison such as `n <m and k=2` stays prose.

After a Markdown table, a lone `|` ends the table, and following prose retains
its paragraph or list-item context (including inside quoted blocks). The scanner
adapter handles this boundary without changing source bytes. Rows with two or
more pipes still support empty cells. A table that the grammar still builds
with an orphaned delimiter is excluded as an `unparsed` run; see the [boundary investigation](../research/parsers/markdown-lone-pipe.md).

A tilde with no tilde beside it is text, as in `~90 rows` or `~/config`. Two
tildes on each side mark strikethrough, and those delimiters stay out of the
prose. The pinned inline scanner opens a strikethrough at a single tilde. When
nothing closes it, the grammar drops the strong emphasis that follows in the
same block without an error, so `**all**` would reach the rules with its
asterisks. A scanner adapter gives a lone tilde no delimiter token and changes
no source bytes.

There is no dedicated Zsh grammar in this backend. Zsh uses the Bash grammar;
extended Zsh syntax can fail explicitly. Bash also has upstream parsing limits
(including some inline regular expressions and mixed quoted patterns). Our shell
scripts use named regex variables and explicit version comparisons to avoid those
forms. Fish receives a synthetic final newline when one is absent; this contributes
no prose and leaves reported coordinates unchanged.

C# raw strings support delimiter widths and closing-delimiter indentation.
In ordinary and verbatim interpolated strings a doubled brace is one literal
brace: `$"Read {{literal}}."` gives the prose `Read {literal}.` The pinned grammar
does not read an interpolation that directly follows a doubled brace (such as
`$"{{{name}}}"`). That input fails explicitly, as does any other single brace
outside an interpolation. Regular interpolations and raw interpolations use
protected expression boundaries.

Extraction reads individual literal syntax: it does not evaluate concatenation,
formatting calls, runtime values or unquoted shell arguments. JSX text nodes are
not yet a prose context; quoted JSX attributes are supported. Standard escapes,
Unicode scalar escapes and supported surrogate pairs are decoded. Python named
Unicode escapes and some uncommon language extensions fail explicitly.

The public format list is intentionally smaller than the backend's grammar catalog.
The default Go dependency embeds that catalog; no grammar is downloaded at runtime.
Upstream `GOT_*` parser debugging variables are outside Unswell's configuration
contract and should be unset for reproducible runs.
