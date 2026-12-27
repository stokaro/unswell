# ADR 0069. Point to patterns in the source independently of the page index

Accepted on December 27, 2026 in [PR #680](https://github.com/stokaro/unswell/pull/680).

## Why

Suppose a news editor sees a high [wording reading](0068-wording-reading.md).
Which words should the editor look at? The network gives one value for the
whole page, so it can't point to a passage. Short messages can fall below
the 150 words needed for the index.

## Decision

Add optional [style markers](../style-markers.md) to each document in a
check. When a pair of phrases matches, save the original byte ranges of
both phrases. That lets a report highlight just those words, even if the
file has changed since the scan. The checker works offline with no model
call, download or provider key.

In the [study](../../research/origin/runs/2026-12-27-style-markers/README.md),
news rewrites often paired phrases that reporters use on their own.
We rarely saw those pairs in light edits of technical prose. We report
list structure and reply patterns separately. The article counts exclude
reply openings and offers to continue a conversation.

Following [ADR 0036](0036-llm-pattern-evidence.md), we draw no conclusion
about who wrote a passage. A marker adds no rule, severity, editorial
score, page weight, gate or proposed edit. An existing rule or page mark
can still match the same words on its own. Reports that omit the source
keep the locations and explanations.

## Consequences

To keep reports readable, we limit the number and length of excerpts and
tell readers when we omit matches. We miss pairs across paragraphs, and
some marks may reflect a publication's house style. Before giving a pattern
a weight or recommending an edit, test that decision on separate pages.
