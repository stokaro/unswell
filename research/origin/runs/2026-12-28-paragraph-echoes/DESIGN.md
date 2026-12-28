# Does a paragraph return to its opening claim?

Freeze this protocol before scoring any closing sentences. The previous
[sentence study](../2026-12-28-semantic-repetition/README.md) suggested
looking for an opening claim, an explanation and a closing paraphrase.
Would the paragraph lose anything if the closing sentence went away?
A structural resemblance is only a reason to read the passage.

## Material

Use the [same inventory](../2026-12-27-wording-highlights/pages.csv)
and verify all 182 current Ptah digests. Recheck the technical profile
on those files. Require agreement with the previous sentence coordinates
and report status. Keep the 12 Atlas pages for development and the eight
complete readings out of the comparison. Omit the incomplete FAQ.

Of the remaining 161 pages, reserve the 45 that contributed no reviewed
pairs in the previous study. Score and review these separately. On the
other 116 exclude paragraphs containing either sentence of any previous
review, including the two incidental examples. Preserve the excluded
locations for a retrospective check of the six earlier proposals. Earlier
searches saw all these pages. Neither group is an independent corpus.

## Comparison

Consider whole CLI prose paragraphs with at least three consecutive
sentences, including a complete list item. Require aligned boundaries,
no intervening blank lines, headings, tables, code fences or list breaks,
and full model inputs without truncation. Preserve the source byte
intervals. Exclude exact token copies of earlier sentences as endings.

Apply five rankings to the same eligible paragraphs. Use the same
local quantized models as in the earlier study.

1. Adjacent cosine compares the penultimate and final sentences.
2. Opening cosine compares the first and final sentences.
3. Opening entailment asks whether the first sentence implies the last.
4. Paragraph entailment uses everything before the final sentence as
   the premise, in the original order.
5. The previous short-ending screen applies its published eligibility
   test to the final two sentences, then ranks by adjacent cosine.
   This narrower baseline can abstain. Reuse the common cosine values.

Keep the highest score per page, breaking ties by the earlier paragraph,
then take 20 per method on the 116 pages and ten per method on the 45.
Break page ties in inventory order. Also sample 30 eligible paragraphs
across the two groups by sorting the SHA-256 digest of `sample1/P/Q`
for zero-based page and CLI paragraph IDs P and Q. This sample gets
no ranking preference. Review the union in digest order with the prefix
`read1/`. Review each paragraph once. Hide scores, method, selection
group and rank. Freeze the decisions before comparing methods.

## Decision

Codex, an AI assistant, reads each paragraph and its local context
under [ADR 0041](../../../../docs/adr/0041-assistant-review-acceptance.md).
A **cut** means the reader can remove the entire last sentence without
losing a material point or breaking the passage. Record the source of
the repeated thought for each cut, giving priority to the opening,
then the preceding sentence, then the remaining context. Record a
specific reason and repair. Keep a **useful** restatement if it anchors
an example, explains an outcome or protects a reader from a mistake.
Mark any added condition, exception, consequence, operand or instruction
**new**, even if some language repeats. Use **uncertain** for ambiguous
cases. Count all non-cuts against editorial yield.

Report the cost per list, overlap, cuts each method misses in the union
and whether any require the middle of the paragraph. Compare against
existing repetition findings at the actual closing span. Distinguish
repeating the opening from summarizing other sentences. Do not tune
after review. No authorship inference, production threshold or estimate
of recall outside reviewed passages follows from these lists.
