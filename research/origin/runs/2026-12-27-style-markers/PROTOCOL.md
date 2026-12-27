# Which writing habits can we point to in a short message?

December 27, 2026. Start with Unswell at `8b03915dc81881a403bb26f494b2ced938a23e1d`.
This is an exploratory study of visible patterns. It does not test whether
any provider inserted a signal, or whether the text needs revision.

## Plan before examining frequencies

1. Examine vocabulary and recurring word sequences, openings and endings,
   rhetorical turns, parallel forms, typography, Markdown structure and
   unusual spacing. Existing diagnostics already cover some of these.
   Keep the page model, mechanical fixes and gate unchanged.
2. Use English assistant replies from shard 0 of Arena human preference
   140k for discovery. Compare with human responses in Dolly 15k, split by
   a hash of the instruction. Reserve shard 6 of Arena and the second half
   of Dolly for confirmation. Keep one answer per Arena session and exclude
   repeated sessions and exact answers from confirmation. Do not select on
   the winner. Keep model families separate.
3. Check transfer on the paired human and ChatGPT answers in HC3 open QA
   and on the cleaned 2021, 2026, agent and disclosure samples from
   [the PR study](../2026-12-27-pr-descriptions/README.md). These PRs have
   already been used for the page index. Exclude source text from the record.
4. Freeze the matching code and contrast examples before reading confirmation
   counts. Check the actual product on Markdown, including short texts.
   Report the number of sources and the fraction with any match by family,
   plus the share below 150 words. Count incomplete scans separately. Check
   the effect of length using fixed word bands. Expose null results.
5. Aim for at most 5% of each human reference group with any new marker,
   and more frequent matches in assistant replies than in Dolly at similar
   lengths. Treat these as descriptive checks on the collection. A match
   in a reference text is a review cost. Attribution and editorial error
   rates require other evidence. If a family fails to transfer, record it.
   Do not tune against confirmation and present the same inputs as fresh.

This is an English study. Examples supplied by the maintainer inform
development. No assistant review counts as a human label. Measurements
remain independent of user identity, provider metadata and publication date
at inference. No rewriting or external service belongs in the check.
