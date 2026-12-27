# ADR 0069. Point to patterns in the source independently of the page index

Proposed December 27, 2026. Takes effect on merge.

## Why

Editors need to find the words behind a recurring article style. A page
can have a high [wording reading](0068-wording-reading.md) without a single
localized mark. Its network returns one value for the whole page. It gives
no evidence for an offset. A short message may not qualify for the page
index at all.

## Decision

Add optional [style markers](../style-markers.md) to each document in a
check. Map visible expressions back to original bytes during analysis.
Use a bounded list of separate ranges so the reader can see which words
form a pair. Renderers reuse those ranges even after the file changes.
The checker needs no provider integration, download, model call or key.

The [comparison](../../research/origin/runs/2026-12-27-style-markers/README.md)
supports a narrow claim about frequency. Two nearby expressions in news
rewrites can be informative together even though a reporter uses each one
in ordinary writing. Technical documents provide counterexamples to a
universal interpretation. Report structure and conversation patterns under
separate names. Keep the two conversational bookends out of article statistics.

Following [ADR 0036](0036-llm-pattern-evidence.md), no origin label or
probability follows from the sample. This adds no rule, severity, editorial
score, page weight, gate or proposed edit. In particular, a list may be worth
keeping in full. An existing rule or page mark can still recognize the same
source independently. Results that omit source retain coordinates only.

## Consequences

The explanation costs space in reports. Limit the number and extent of
excerpts and identify truncation. Some constructions will be missed,
especially across paragraphs. English lists and news formulas may highlight
legitimate house style. Before adding a weight or an editorial recommendation,
collect evidence appropriate to that decision on separate pages.
