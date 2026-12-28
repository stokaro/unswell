# Documentation constructions, December 28, 2026

Codex chose the following tests after inspecting 123 length-matched Ptah
and historical database documentation pairs and 38 added pages in Copilot
PRs with the historical matches from the [wording study](https://github.com/stokaro/unswell/pull/685).
The search counted one to four words and sentence openings, once per page.
Discovery informed every choice below. The new PR inventory and controlled
archive metadata were visible. No candidate counts from either check were
available when this plan was written. Earlier work used the controlled
archive for other questions. This is a local plan for an exploratory study.

## Eight fixed tests

For each of the first six expressions count sentences containing the
expression per 1,000 words. Count a sentence only once per expression.
Use the same lowercased prose extraction throughout.

1. Comma followed by `so`.
2. `rather than`.
3. `instead of`.
4. Comma followed by `not`.
5. `no longer`.
6. `which is what`.
7. A page with sentences opening with both `Previously,` and `Starting in`.
   Use this to test for compatibility templates in particular.
8. Two different alternatives from 2, 3 and 4 in separate sentences at
   most two sentence steps apart. Count presence once per page.

Check word boundaries. Use a single normalized space after a comma.
Tests 7 and 8 measure presence, so document length matters. Treat page
presence for the individual expressions and all model breakdowns as
descriptive. Test all eight in the same order, including zeros.

## New PRs

Start from 1,007 distinct merged 2026 PRs by the GitHub Copilot app,
excluding all 208 PRs from the previous study. Of these, 94 had a new
Markdown page meeting the path and minimum eight added line filters.
Select the largest addition by added lines, then sort ties by path.
Use the first 100 changed files. Count at most one document per PR.

Match independently to the end of 2021 and the end of 2025. Restrict
2021 to the three dotnet repositories. Use the same repository and
document family (compatibility, diagnostics or other). Reject the same
path, duplicates and the controls used for the 38 earlier pairs.
Require 100 extracted words and a ratio of at most 1.25 in length.
Take new pages in decreasing length, breaking ties by URL. Choose the
nearest by absolute log word ratio, then by URL, without replacement.
A new page can enter both comparisons.

For each year count pairs with higher, equal and lower rates. Report
page counts and group composition. Apply an exact one-sided sign test
to the non-tied pairs, with Holm correction across the eight tests
within the year. PRs from the same project can share templates. Treat
the tests as descriptive and check the direction outside compatibility
pages. The 2025 comparison can include AI assistance on both sides.

## Controlled comparison

Use the [long prose v3](../../../generation/studies/long-prose-v3/README.md)
tasks. Compare each historical page to its versions generated from a
factual brief by three models under two instructions. Require 100 words
in the source and each of the six versions. Average changes over the
versions for each page, then over pages in each repository. Count the
sign once per repository. Use a one-sided exact sign test on non-ties
and adjust the eight values by Holm at 0.05. Check editing the source
separately as a descriptive comparison using available edits of at
least 100 words from those same tasks.

Use the controlled results to ask which constructions transfer across
repositories. Do not treat repeated outputs as independent source pages.
The PR check asks about ordinary contributions. Separately inspect the
wording in context before suggesting any product change. Technical
alternatives, causal clauses and explicit negation can be necessary.
