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

## Article amendment before examining article markers

The maintainer clarified that articles are the primary use case. The first
draft of the detector and discovery counts on replies already exist. Freeze
a new **article** comparison before measuring any article marker.

- Use the XSum news and OpenWebText groups of ARB, with the original
  [300/300 split per domain](../2026-11-08-arb-transfer/README.md).
  Discover expressions on the calibration half only. Compare the same
  human article with four H2L rewrites. Keep all versions of an article on
  one side of the split. Report both the original and rewrite frequency
  and how many paired articles gain or lose a marker.
- Test transfer on Ghostbuster news (human, GPT and Claude), the 151
  historical engineering blog coordinates of the style-guide study and
  the long-prose-v3 historical documents and model versions. No fitting on
  those sources. The older studies used some sources for other purposes.
- Keep reply-only openings and invitations out of article results. Show
  an article breakdown by marker family, including failures and rates per
  reference page. Prefer nearby, distinct pieces of evidence to a single
  term. Never classify a single word, author, publisher or model by itself.
- Select candidate words and phrases by their excess **document frequency**
  in rewrites in both development domains, then check whether the pattern
  generalizes across generators. Position and structural patterns can enter
  the exploratory study independently of lexical discovery. Lock the choices
  before checking the other half. The same 5% review-load target applies.

## Frozen comparison

Reviewed by the Codex assistant. The positive and negative examples in
`style_markers_test.go` check the matcher. No human annotation is implied.

- On the article development set, inspect the output of `discover.py`.
  Retain expressions with minimum smoothed ratio at least three. Choose
  18 reporting phrases and 17 general framing phrases from that list by
  hand. Exclude subject matter, names, figures and generic single
  adjectives. The exact strings are in `article_markers.go`.
- In an exploratory raw text approximation, allowing 16, 32 or 64 words
  between distinct expressions produced progressively more matches on
  rewrites. The widest window still had under 1% in both reference sets.
  Use up to 64 intervening words within one extracted paragraph or heading,
  pairing the nearest successive distinct hits and consuming both.
- Include all nine marker kinds in reply and PR tables. In article tables
  omit `reply-opening` and `follow-up-offer`. Count a page once per kind
  and once for the union. Bands are 0–49, 50–149, 150–299 and 300+ extracted
  words. Use all completed pages. Show incomplete and truncated counts.
- Use the first 1,000 common relative file paths by hash in Ghostbuster's
  news directories. Compare cohorts without assuming paired prompts.
  Use the supplemental 2026 PR reference group without the disclosure rows.
  The two disclosure groups describe involvement in a PR, which may have
  no bearing on the prose.
