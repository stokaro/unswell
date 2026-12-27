# Does Unswell's page index transfer to pull request descriptions?

December 27, 2026. Exploratory study on the engine at
`7202255eadb4bc46c2e836e93192c084fd98ff5e`. Freeze this plan after inspecting
repository activity, templates and example metadata, before measuring the
sample. No model fitting, threshold selection or rule changes.

## Sample

Use the ten projects in [collect.py](collect.py), selected for popularity,
merged PRs in both periods and use of GitHub Copilot's coding agent. Take
the first 200 merged PRs by creation time in each of January–March,
April–June, July–September and October–November in both 2021 and 2026.
Also request up to 100 merged PRs per project and period in 2026 filed
by the Copilot app. Deduplicate by project and number before analysis.
This oversampling precludes estimating how often people use AI.

Compare three groups using GitHub GraphQL metadata.

- **2021**. User account, merged before 2022 and no last edit in or after
  2022. This is a historical proxy. Automated submissions and earlier forms
  of assistance remain possible.
- **2026**. User account, unknown assistance. Keep this group even if some
  descriptions mention AI. A missing disclosure tells us little.
- **Agent**. The author is the Bot account `copilot-swe-agent` and either
  there was no edit or the last editor is the same app. This establishes
  agent participation at the PR level. A person can supply the prompt,
  templates, code and parts of the description.

Exclude missing or other authors, apparent automation accounts, unknown
editors on edited bodies, and edits that cross account types. Count those
exclusions. Use only the body. Never take the title, comments or code diff
as a description. Keep coordinates, digests and derived data without public
copies of contributor text or account names.

## Comparisons

Measure the original Markdown as a sensitivity check. For the primary
comparison strip agent prompts and footers, generated release notes, HTML
comments, task checkboxes and repeated template lines (ten or more distinct
PRs within the project). Preserve code fences. Count absent prose and
identical cleaned descriptions separately, keeping one copy per project in
creation order. The remaining descriptions each count once.

Report length, the share reaching the engine's 150-prose-word minimum,
and the share at `high` (70 or higher) among pages with an index. Show the
separate marks, rhythm and wording readings. A short page has no index.
Report the same high counts on raw descriptions to expose template effects.
Also show the default finding load, including short pages with prose.

Compare agent to historical, agent to contemporary and contemporary to
historical descriptions within repository. Pair indexed pages greedily in
ascending word count to the nearest unused reference within 20% of the
shorter length. Count wins, ties and losses and show results by project.
Check whether the direction survives dropping each project in turn. Treat
sparse or concentrated comparisons as descriptive only. Length matching
cannot equalize tasks, changes in contribution practice or writer mix.

The outcomes describe observable writing and workflow, with no inference
about the quality or authorship of any individual text. No example supplies
a revision label, a verified generation endpoint or an independent test set.

## Supplemental comparison, added before scoring

Inspection of the returned bodies found user-filed PRs with explicit
statements that Copilot generated the description. Sample up to 1,000
merged PRs from January–November 2026 per project using the additional
search in `disclosure_windows`. Pool with the primary search for this
comparison only. Keep the primary sample and its template frequencies
unchanged. An eligible user-filed PR may belong to both analyses.

Require a standalone affirmative disclosure about the description itself
outside a code fence. Separate "by" from "with" or assisted wording. A
signature, a code credit, an AI checkbox, and a bare mention do not
qualify. Strip the disclosure from the input. Review the matching line
forms before measuring. Compare the pooled disclosed group to historical
PRs and to contemporary user submissions without this specific disclosure,
using the same matching rule. Report the two wording groups separately
as well. The statements attest to assistance, with no check of later edits
or of which words came from the tool.
