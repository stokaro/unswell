# Style markers in articles and messages

Run `unswell check` on an English article. To see the words in context, ask
the HTML report to include the source.

```sh
unswell check article.md --include-source --report html:article.html
```

Open **Style markers** in the report. For example, in the sentence below the
report highlights the two bold phrases separately.

> The council **stated that** the bridge would reopen on Friday. The engineer
> **emphasized** the need for a second inspection.

The two phrases give a reason to check whom the story quotes and what they
said. A reporter might need both. Keeping both has no cost in Unswell.
These marks cannot tell who wrote an article, identify a model, verify a
provider watermark or tell you that a sentence is wrong.

## What the checker looks for

| Marker | What gets highlighted |
| --- | --- |
| `attribution-cluster` | Two different reporting expressions, such as the ones above |
| `article-framing` | A pair containing a phrase about scope, purpose, consequence or importance, such as “aims to” near “resulting in” |
| `modifier-cluster` | Two distinct modifiers from a set frequent in reference replies, within 16 words of one another in a sentence |
| `rhetorical-turn` | A short staged question such as “The catch?” |
| `answer-preview` | A phrase that announces an overview, breakdown or set of points |
| `counted-preview` | A numbered promise or set of open questions, such as “Two things you should know” |
| `label-run` | Bold labels and colons opening the first three items in a simple Markdown list |
| `reply-opening` | A stock acknowledgment followed by the start of an answer in the opening block |
| `follow-up-offer` | An invitation to continue in either of the last two sentences of the final paragraph |

The first two use [35 expressions](../style_vocabulary.tsv) selected from news
and web articles. Up to 64 words can separate them in one paragraph or
heading. Pairs cannot share a word, cross protected code or reuse an earlier
match. A single unusual adjective or count is insufficient. The other
[patterns](../style_markers.go) also cover short messages. Openings and
offers have their own names so a reader can set them aside in an article.

The [study](../research/origin/runs/2026-12-27-style-markers/README.md)
compares originals with four rewrites per article and checks other collections.
The difference is large for some news rewrites and small for technical edits.
Lists in particular are common editorial devices. An empty section gives no
assurance about origin.

## Reading a saved result

The checker runs offline on Markdown, MDX and plain text, including pages
below 150 words. It uses extracted English prose. No index threshold is
required. It leaves the [page index](ai-sounding-index.md), findings, gate,
baseline and `fix` unchanged. The page network cannot locate phrases. These
coordinates come from independent matches in the source.

In JSON, `documents[].style_markers[]` holds `kind`, `message` and `location`.
For an editor, highlight each half-open byte range in `location.segments`.
The outer `location.span` includes the intervening text. The checker skips
matches spanning more than 2,048 source bytes. It retains up to 32 per
document and sets `style_markers_truncated` if it encounters another. The
readable reports show up to 60 across files and say when they omit marks.
SARIF lists rule findings only.

Without `--include-source` the report gives positions and explanations.
Enabling it stores the original documents in JSON and shows excerpts in
HTML, text and Markdown. Check the contents before sharing those files.
