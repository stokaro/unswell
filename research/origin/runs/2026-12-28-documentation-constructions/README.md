# When does “rather than” stand out in technical documentation?

The phrase appeared more often when models wrote a guide from a factual
brief. Its frequency rose in 15 of 20 repositories. The effect varied
across models. It was harder to reproduce on real pages from different
documentation teams.

Two published examples explain why this distinction matters to editors.

- [Aspire's guide to tools](https://github.com/microsoft/aspire.dev/blob/4bb5d199ab429d5698ebfc70e2d441785084347b/src/frontend/src/content/docs/app-host/dotnet-tool-resources.mdx#L119)
  uses “warnings rather than errors” to describe a switch. Both outcomes
  matter to someone deciding whether to enable it.
- [Microsoft Entra's provisioning guide](https://github.com/MicrosoftDocs/entra-docs/blob/5b3ca46fb2802487785c9b34b25b6c37a13bcaba/docs/identity/app-provisioning/use-scim-to-provision-users-and-groups.md#L1017)
  describes starting from scratch twice before naming an alternative.
  An editor could write “You can build your endpoint with an open source
  SCIM library from the community.”

**Decision.** Leave the detector, scores and fixes unchanged. A useful
test would have to distinguish an unnecessary restatement from a contrast
that explains what the software does. The phrase alone cannot do that.

## How we chose the constructions

This follows the [Ptah and Copilot study](https://github.com/stokaro/unswell/pull/685).
Codex explored 123 pairs of Ptah and historical database guides, plus
38 pairs of new pages in Copilot PRs and older pages. The search counted
short sequences of words and sentence openings once per page.

For example, `, so` occurred on 105 Ptah pages and 31 historical matches.
The phrase `which is what` appeared on 36 Ptah pages and none of their
matches. In the 38 PR pairs, 31 new pages began a sentence with
`Previously,` and 31 used `Starting in`. None of their controls did.
These are discovery counts. They motivated the tests below.

We [fixed eight tests](https://github.com/stokaro/unswell/commit/ac58f43530f0c3aca1176b23e46bbd9acb76186a)
before counting them on the next datasets. The [plan](PROTOCOL.md) gives
the sampling and matching rules. The two later comparisons each have
their own dated plan. Codex selected the tests, ran the analysis and
reviewed the examples. We have no independent editorial labels here.

## Controlled writing tasks

The [archived experiment](../../../generation/studies/long-prose-v3/README.md)
has 38 source documents from 20 repositories. Three models each wrote
two versions from facts and separately edited the original under two
sets of instructions. We have 228 generated documents and 227 complete
edits. The same 38 originals serve as references for both tasks.

The page counts show how often a reader would encounter the construction.
For the first six tests, we compared matching sentences per 1,000 words.
The last two tests measure presence on a page. An opening pair requires
both `Previously,` and `Starting in`. Nearby alternatives require two
different expressions from the three contrast rows in separate sentences
within two sentence steps.

| Construction | Original pages / 38 | Generated / 228 | Edited / 227 | Repositories higher / tied / lower for generation | Adjusted p |
| --- | ---: | ---: | ---: | ---: | ---: |
| `, so` | 12 | 36 | 72 | 8 / 3 / 9 | 1 |
| `rather than` | 7 | 64 | 53 | 15 / 2 / 3 | 0.0302 |
| `instead of` | 15 | 36 | 86 | 3 / 7 / 10 | 1 |
| `, not` | 6 | 26 | 28 | 7 / 7 / 6 | 1 |
| `no longer` | 13 | 52 | 73 | 5 / 9 / 6 | 1 |
| `which is what` | 1 | 0 | 4 | 0 / 19 / 1 | 1 |
| Opening pair | 1 | 0 | 6 | 0 / 19 / 1 | 1 |
| Nearby alternatives | 3 | 4 | 13 | 2 / 15 / 3 | 1 |

For each source we averaged the change across versions. We then averaged
over sources in each repository. Each repository supplied one sign to
a one-sided exact test, excluding ties. Holm correction covered all eight
tests. The mean increase for `rather than` was 0.25 matching sentences
per 1,000 words when each repository had the same weight. In the editing
task, nine repositories rose, eight tied and three fell.

| Model in the generation task | Pages with `rather than` / 76 | Repositories higher / tied / lower |
| --- | ---: | ---: |
| Claude Haiku 4.5 | 33 | 13 / 5 / 2 |
| GPT-5.6 Luna | 22 | 12 / 6 / 2 |
| Qwen3.6-35B-A3B | 9 | 5 / 10 / 5 |

Each row uses the same source pages. These are descriptive breakdowns.
Different model versions, instructions or source genres may give different
results.

## Merged Copilot pull requests

We checked 1,007 other PRs by the GitHub Copilot app across seven
repositories. We found 94 with an eligible addition. Of those, 88 had
at least 100 words under the research extractor. We paired each with an
older file of the same family in the same project, within a factor of
1.25 in length. We matched each year separately. A page may occur in
both comparisons. Copilot opened the PR, and the final text can include
material written or edited by someone else.

| Construction | 2021 → PR, pages out of 44 | 2025 → PR, pages out of 85 |
| --- | ---: | ---: |
| `, so` | 2 → 5 | 8 → 15 |
| `rather than` | 1 → 3 | 5 → 10 |
| `instead of` | 5 → 14 | 13 → 23 |
| `, not` | 1 → 1 | 7 → 5 |
| `no longer` | 7 → 12 | 8 → 13 |
| `which is what` | 0 → 0 | 0 → 0 |
| Opening pair | 1 → 25 | 8 → 25 |
| Nearby alternatives | 0 → 0 | 2 → 2 |

Only the opening pair cleared the eight-test adjustment within either
year. The adjusted p-values were below 0.000001 against 2021 and 0.00089
against 2025. All 25 new pages with that pair came from `dotnet/docs`.
Of the 26 compatibility pages, 24 had both openings. Removing that family
left one occurrence among 59 additions in the 2025 comparison. That
[remaining page](https://github.com/dotnet/docs/blob/25f5a3042c127d3cf4a201ebe30c43f46b4c6194/docs/core/whats-new/dotnet-11/libraries.md)
also describes version changes.

The project's [writing instructions](https://github.com/dotnet/docs/blob/25862682b8bbf636580ab70f6b28eb39bac8b08a/.github/prompts/breaking-change.md#L25-L53)
ask for sections on previous and new behavior. Writers can choose the
opening words. Shared instructions make the assumption of independent
PRs questionable. The pair tells us about a recurring document format.

Neither PR comparison confirmed the controlled result for `rather than`
after correction. Its rate rose in nine pairs and fell in four against
2025, with 72 ties. The adjusted p-value was 0.667.

## Disclosures on individual pages

Some Microsoft documentation carries an `ai-usage` field. We
[set a follow-up test](https://github.com/stokaro/unswell/commit/bbb61af0ec7e3d6a19907a006d42471787e88b61)
after finding the field and the controlled result. A disclosure gives
evidence of assistance on the page. A missing field leaves authorship
unknown. Even an explicit label cannot locate the assisted sentences.

### Two .NET repositories

We screened 13,814 paths in [dotnet/docs](https://github.com/dotnet/docs/tree/25862682b8bbf636580ab70f6b28eb39bac8b08a)
and [dotnet/AspNetCore.Docs](https://github.com/dotnet/AspNetCore.Docs/tree/be068c888c12f585a7b81f6ad3d84093f84f4876).
After removing 1,268 previously used paths, 10,930 files lacked a
qualifying 2026 `ms.date` and 189 were too short. Of 1,427 eligible
pages, 729 said `ai-assisted`, 58 said `ai-generated` and 640 lacked
the field. The [matching plan](DISCLOSURES.md) required the same
repository, section and document family.

| Comparison | Pairs | Unmarked pages with `rather than` | Disclosed pages with `rather than` | Rate higher / tied / lower on disclosed page |
| --- | ---: | ---: | ---: | ---: |
| All matches | 253 | 31 | 55 | 52 / 174 / 27 |
| Assisted subset | 236 | 29 | 51 | 48 / 162 / 26 |
| Generated subset | 17 | 2 | 4 | 4 / 12 / 1 |
| Rematched within a factor of 1.10 | 221 | 25 | 44 | 42 / 159 / 20 |

The one-sided paired test gave p = 0.0033. C# and Core accounted for
most of the difference. Giving each section one sign yielded seven
increases, six ties and two decreases (p = 0.090). No compatibility
page found a match. Only ten pairs came from ASP.NET Core.

### Twenty other MicrosoftDocs repositories

We then [fixed one test](https://github.com/stokaro/unswell/commit/8599d1ffbde4736c84585c9f9e4db3f648167f85)
for `rather than` across [20 other repositories](TRANSFER.md). We sampled
33,126 paths. Of the 5,800 eligible pages, 1,239 carried a disclosure.
Nine repositories supplied 608 pairs in matching directories. The other
11 had no eligible pair.

| Repository | Pairs | Unmarked pages with phrase | Disclosed pages with phrase | Mean rate change per 1,000 words |
| --- | ---: | ---: | ---: | ---: |
| entra-docs | 261 | 11 | 37 | +0.142 |
| SupportArticles-docs | 134 | 10 | 20 | +0.081 |
| azure-docs | 113 | 12 | 14 | +0.034 |
| sql-docs | 66 | 3 | 2 | −0.005 |
| m365copilot-docs | 13 | 3 | 1 | −0.162 |
| windowsserverdocs | 12 | 3 | 1 | −0.077 |
| azure-docs-cli | 6 | 0 | 0 | 0 |
| minecraft-creator | 2 | 0 | 1 | +1.667 |
| Virtualization-Documentation | 1 | 0 | 0 | 0 |
| Total | 608 | 42 | 76 | |

Pooling pages hides the concentration of the result. Take out Entra
and Support and the remaining 213 pairs have 19 disclosed pages with
the phrase and 21 unmarked pages. The planned repository test gave
**four increases, two ties and three decreases (p = 0.50)**. Restricting
the analysis to seven repositories with at least five pairs yielded
three increases, one tie and three decreases (p = 0.656).

The frequency difference depends on which teams contribute the most
pages. The evidence supports studying the context of a comparison.
It gives little reason to highlight every occurrence.

<details>
<summary>Which repositories and PRs were in the search?</summary>

| Repository | PRs checked | Selected files | Files with 100+ words |
| --- | ---: | ---: | ---: |
| github/gh-aw | 434 | 23 | 21 |
| dotnet/docs | 217 | 42 | 41 |
| microsoft/aspire.dev | 106 | 22 | 19 |
| microsoft/typespec | 100 | 0 | 0 |
| dotnet/AspNetCore.Docs | 70 | 1 | 1 |
| dotnet/EntityFramework.Docs | 63 | 2 | 2 |
| wpbakery/wpb-docs | 17 | 4 | 4 |

We searched GitHub for merged PRs by `app/copilot-swe-agent` in 2026,
ordered by creation date descending, omitting the previous 208 PRs.
For TypeSpec we used the first 100 results. For gh-aw we took 300 with
`docs` in the title, then up to 100 each with `guide`, `tutorial` or
`documentation`, keeping distinct PRs. Nine PRs reached the API limit
of 100 files in the first response. The inventory describes this sample
and gives no estimate of the prevalence of assistance.

The seven roots were `docs/src/content/docs/`, `docs/`,
`src/frontend/src/content/docs/`, `website/docs/`, `aspnetcore/`,
`entity-framework/` and `docs/` in table order. We looked for Markdown
and MDX outside snippets, includes, samples, media, release notes, blogs
and translation directories. Path components for compatibility or
breaking changes defined that family. The diagnostic family covered
diagnostics, code analysis, compiler messages and selected warning paths.

For each historical snapshot, order paths by SHA-256 of `construct-1/`
and the path. Take up to 150 pages in each of the two named families
and 300 other pages per repository. Discard files above 300,000 bytes.
That gave 1,193 candidates in 2021 and 1,599 in 2025 before length and
duplicate checks. The 2025 snapshot can include generated writing.

</details>

## Reproduce the counts

From this directory, run the following commands with Python 3.10 or
later. Both work offline with the standard library.

```sh
python3 -B report.py
python3 -B -m unittest -q test_study
```

The [report](report.py) remeasures the archived sources and outputs.
It also recomputes the public matches from four compressed JSON Lines
files. [PR records](pulls.jsonl.gz) include screened PRs with no eligible
addition. [Document records](pages.jsonl.gz) cover PR additions and
earlier candidates. The [disclosure records](disclosures.jsonl.gz) and
[transfer inventory](transfer.jsonl.gz) include all eligible pages
before matching. Public records carry source URLs and SHA-256 digests.
They omit the bodies. To remeasure those pages, place their exact bytes
in a directory with each file named by digest, then pass `--cache DIR`
to `report.py`.

This [research extractor](prose.py) uses a simple English word count
and splits sentences at punctuation followed by whitespace. It skips
headings, fenced code, front matter and many table rows. It replaces
inline code with a placeholder. It can miss unusual markup and split
abbreviations. The product uses a different parser and a 150-word
minimum for the page index. These tests concern constructions in the
text, independent of the product's scoring rules.
