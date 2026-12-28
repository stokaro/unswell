# Do wording highlights help an editor find a passage to revise?

On seven Ptah guides, Unswell's wording highlights pointed to **four of
17** proposed edits. Picking the 14 longest sentences found four too.
Three matches were the same. The highlight that length missed was a short
heading, [“A file Goose refuses is refused”][goose]. One possible edit is
“Files that both Goose and Ptah reject.”

On 12 previously reviewed pages, **none of 28 highlighted sentences**
overlapped the 27 annotated issues. The highlights can help a reader
inspect a page score. This study found no advantage over selecting long
sentences for editing. Measuring time saved would require a timed editing trial.

[goose]: https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/migrate-from/goose.mdx#L216

## What the reader sees

For Markdown and MDX with at least 150 prose words, the
[page index](../../../../docs/ai-sounding-index.md) takes the highest of
three readings. They cover marks, sentence rhythm and wording. An index of
70 or more is high. A wording reading of at least 40 makes the page eligible
for up to three highlights in different sentences.

The [network](../../../reviews/2026-12-25-wording-network/README.md)
learned from whole pages. It assigns a value at each position. Unswell
picks groups of 4 to 18 words with evidence above the page mean. A separate
check favors a repeated stem, a possible unclear reference or a sentence
of at least 30 words. That check supplied the question about repetition
in the Goose heading. The experiment measures the two steps together.

[ADR 0070](../../../../docs/adr/0070-wording-highlights.md) gives the
ranking method. A highlight carries no penalty and supplies no automatic
edit. The score describes the writing and leaves authorship open.

## What changed on Ptah

The maintainer reports that AI wrote these guides without human edits.
That statement describes the origin of the pages.
An editor still needs a reason to change a specific sentence.

| Ptah snapshot | Inputs | Complete with index | High index | Pages with highlights | Highlights |
| --- | ---: | ---: | ---: | ---: | ---: |
| [September corpus](../../../reviews/2026-09-15-contextual/technical.json) | 133 | 126 | 113 | 125 | 322 |
| [December snapshot](https://github.com/stokaro/ptah/tree/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs) | 182 | 167 | 148 | 163 | 437 |
| [Earlier annotation sample](../../../reviews/2026-09-17-full-page-recall/README.md) | 12 | 12 | 10 | 12 | 28 |

These snapshots overlap. Seven September pages and six December pages
were too short. One December page had a parse error and eight had checks
that could not run. We excluded all nine from the comparisons. Of 51 new
paths in December, 48 qualified and 45 received 121 highlights.

On all three sets, the `technical` findings, gate results and existing
index fields matched the [previous engine](https://github.com/stokaro/unswell/commit/cb48485d97f040afa6dfeadac8d1f0e88672443b).
We tested the source tree from [#684](https://github.com/stokaro/unswell/pull/684)
for the new reports.

### A review of seven new paths

The Codex assistant selected seven guides and proposed 19 edits before
reading the earlier scan results. Two edits concerned meaning, leaving
17 about writing. The assistant saw the pages and judgments during
development and also assessed the highlights. This was an exploratory
check with one reviewer. The list can miss useful edits.

| Selection | Items to inspect | Prior edits found |
| --- | ---: | ---: |
| Findings under `technical` | 1 | 0 |
| Findings under `strict` | 2 | 1 |
| Longest sentences across all seven pages | 14 | 4 |
| Wording highlights alone | 14 | 4 |

We counted a match when the recommendation addressed the same problem
in the same place. For example, the DuckDB sentence at line 124 received
a question about length. The earlier edit concerned an indirect opening,
so the question earned no credit. Some of the ten unmatched prompts
may still help readers. The earlier list only lets us check agreement.

For the length comparison, we sorted sentences by prose word count,
breaking ties by path and starting byte. We credited a long sentence only
for a prior complexity concern. That found the
[retry conditions](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/operate/trace-migrations.md#L175-L178)
that wording missed. Combining the two lists would cover five issues.
The one `strict` match already appears in both lists.

<details>
<summary>All 14 prompts and the reasons for scoring them</summary>

The links start at the sentence. The highlighted words may begin on a
later line. The four credited recommendations appear in bold.

| Source | Highlight | Check | Review |
| --- | --- | --- | --- |
| [duckdb 124](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/extend/providers/duckdb.md#L124-L126) | `which statements a plan renders` | Length | The prior edit concerned the opening. |
| [git-sources 75](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/operate/git-sources.md#L75-L77) | `not its advertisement says so` | Length | The condition describes how to obtain a commit. |
| [git-sources 160](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/operate/git-sources.md#L160-L162) | `Ptah reads the bytes in the repository` | Length | The list sets out restrictions on paths. |
| [git-sources 26](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/operate/git-sources.md#L26-L28) | `It checks out no working tree` | Reference | The previous sentence identifies Ptah. |
| [trace-migrations 110](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/operate/trace-migrations.md#L110) | `that applies one migration sends these spans` | Reference | The sentence introduces a list of spans. |
| [trace-migrations 84](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/operate/trace-migrations.md#L84-L86) | `It collects them during the run` | Reference | The preceding text identifies the collector. |
| [trace-migrations 142](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/operate/trace-migrations.md#L142-L143) | `A span whose operation failed has an error status that carries the error message` | Repetition | The two uses of error refer to status and message. |
| [lint-conventions 25](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/versioned/lint-conventions.md#L25-L28) | `a column it declares` | Length | **Separate column types and their conditions.** |
| [lint-conventions 113](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/versioned/lint-conventions.md#L113-L116) | `A routine an earlier migration already defines is reported only when a measure above its limit grew` | Length | **Clarify when a growing metric triggers a warning.** |
| [lint-conventions 55](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/versioned/lint-conventions.md#L55-L57) | `a kind block without a` | Length | The sentence specifies when parsing fails. |
| [ecosystem 63](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/start/ecosystem.mdx#L63-L64) | `MongoDB publish separate provider releases` | Context | The list identifies separate provider releases. |
| [goose 26](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/migrate-from/goose.mdx#L26-L28) | `wrap a body with internal semicolons` | Length | The two annotations have different functions. |
| [goose 216](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/migrate-from/goose.mdx#L216) | `A file Goose refuses is refused` | Repetition | **Both verbs describe rejection.** |
| [goose 259](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/migrate-from/goose.mdx#L259-L261) | `a trigger body split at its internal semicolons does not reach the database as one statement` | Length | **Separate the verification step from its explanation.** |

</details>

<details>
<summary>The 13 prior edits the highlights missed</summary>

| Source | Editorial concern |
| --- | --- |
| [duckdb 27](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/extend/providers/duckdb.md#L27-L28) | Link directly to the supported statements and limitations. |
| [duckdb 124](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/extend/providers/duckdb.md#L124-L126) | Name the provider directly instead of repeating the opening construction. |
| [git-sources 81](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/operate/git-sources.md#L81-L82) | Make Ptah the subject of the rejection. |
| [git-sources 142](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/operate/git-sources.md#L142-L144) | Say which path the word “one” refers to. |
| [trace-migrations 65](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/operate/trace-migrations.md#L65-L65) | Avoid saying “output” twice. |
| [trace-migrations 143](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/operate/trace-migrations.md#L143-L144) | Identify who hides the password. |
| [trace-migrations 175](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/operate/trace-migrations.md#L175-L178) | Separate the retry conditions from the deadline. |
| [lint-conventions 28](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/versioned/lint-conventions.md#L28-L30) | The reason for having a project convention already appears above. |
| [ecosystem 42](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/start/ecosystem.mdx#L42-L43) | Choosing the needed repositories implies leaving out the others. |
| [quick-start-postgresql 136](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/start/quick-start-postgresql.mdx#L136-L136) | Move the qualification in the caption. |
| [quick-start-postgresql 159](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/start/quick-start-postgresql.mdx#L159-L160) | Start the CI recommendation with the action. |
| [goose 191](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/migrate-from/goose.mdx#L191-L192) | Remove the announcement that the conversion worked. |
| [goose 212](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/migrate-from/goose.mdx#L212-L213) | Explain the consequence before judging its importance. |

</details>

### Earlier whole-page annotations

For [pages p001 through p012](../../../reviews/2026-09-17-full-page-recall/annotations.json)
we used the original UTF-8 byte ranges. The 27 issues have 29 target
ranges. Even the sentences around the highlights missed every range.
The regular `technical` findings retained eight matches from the
[November review](../../../reviews/2026-11-07-current-main-editorial-review/README.md).
The highlights added none.

## What changed in four other documentation projects?

We asked three separate questions. Did the same pages change over five
years? Did a highlighted phrase contain a change from a merged Copilot
PR? How did whole pages added in such PRs compare with older pages?

### Same paths in 2021 and 2026

We took 120 changed paths per project. Both versions had a complete
index for 378 of the 480 pairs. The median change in the index was zero.
Among the 217 pairs within a factor of 1.20 in prose length, five old
and six new versions scored high. The date alone says little about
assistance on any particular page.

| Repository | Pairs | High in 2021 | High in 2026 |
| --- | ---: | ---: | ---: |
| [dotnet/AspNetCore.Docs](https://github.com/dotnet/AspNetCore.Docs) | 109 | 2 | 3 |
| [dotnet/docs](https://github.com/dotnet/docs) | 81 | 2 | 2 |
| [home-assistant/home-assistant.io](https://github.com/home-assistant/home-assistant.io) | 82 | 3 | 3 |
| [microsoft/vscode-docs](https://github.com/microsoft/vscode-docs) | 106 | 2 | 2 |
| Total | 378 | 9 | 10 |

### Changes to existing files in Copilot PRs

Of the first 68 merged PRs, 61 had a qualifying document. The selected
file already existed in 50 PRs. In 49 cases both versions had an index.
The overall index rose in eight, stayed the same in 32 and fell in nine.
Wording rose in 20, stayed the same in 20 and fell in nine.

| Project | Scored changes | Highlights after change | On a changed line | Containing a changed token |
| --- | ---: | ---: | ---: | ---: |
| ASP.NET Core | 20 | 9 | 0 | 0 |
| .NET | 15 | 14 | 3 | 2 |
| Home Assistant | 4 | 0 | 0 | 0 |
| VS Code | 10 | 6 | 0 | 0 |
| Total | 49 | 29 | 3 | 2 |

Only 11 of the 49 files had any highlights after the change. Two phrases
contained changed tokens, in [#56384](https://github.com/dotnet/docs/pull/56384)
and [#55944](https://github.com/dotnet/docs/pull/55944). One more phrase in
[#56384](https://github.com/dotnet/docs/blob/2cd7a47028a8fab9ce9af0f1d6daae6604f6eba8/docs/core/whats-new/dotnet-11/libraries.md#L256)
shared a line with an edit but contained none of the changed tokens.

The median share of changed tokens was 2.36% of the file, including
markup and code. Choosing as many long sentences as there were prompts
on each file found zero intersections. Neither count measures how many
of the agent's changes deserved an edit. A PR can include existing
material, templates and later human edits.

### Pages added in Copilot PRs

For each added page we chose a different page from the same project in
2021, close in length. We found 11 pairs in the first sample. After seeing
those results, we searched another 140 PRs in the two .NET repositories
for newly added pages. We found 33 documents, six below the word limit.

| Sample | Pairs | Higher wording on new page | Higher index on new page | High index on new page |
| --- | ---: | ---: | ---: | ---: |
| Initial | 11 | 10 | 10 | 3 |
| Follow-up | 27 | 19 | 18 | 3 |
| Total | 38 | 29 | 28 | 6 |

The median wording reading was **9 on the older pages and 31 on the
new pages**. None of the 38 older pages scored high on the overall
index. Of the 38 pairs, 34 came from .NET and four from ASP.NET Core.
Topic, template and publication date could all contribute to the gap.
The PR author establishes agent participation at the PR level. The
amount of generated text in each document remains unknown.

## How to inspect the evidence

- [Pages](pages.csv) records the source URL, SHA-256 digest, prose count,
  status and scores for all 1,431 inputs. Restrict comparisons to
  `available`. A shared source revision can appear in more than one PR.
- [Highlights](highlights.csv) gives all 1,050 ranges, including those
  on incomplete pages. Join `id` to the page table. Offsets count UTF-8
  bytes from zero and exclude the end byte. Change flags apply only to
  the 29 highlights on the edited files.
- [Comparisons](pairs.csv) links the 378 historical pairs, 49 changes
  and 38 added pages to their `before` and `after` page IDs. The last
  three columns count intersections with changed tokens.
- [Pull requests](pulls.csv) lists all 208 PRs and the selected page,
  if any. `primary` and `extra` distinguish the two searches.

<details>
<summary>Sampling and comparison procedure</summary>

For the seven Ptah guides, sort new paths by the SHA-256 digest of
`utility01/` followed by the path. Take the first seven with 320 to 750
words in a preliminary whitespace count. This count omits front matter,
fenced code, imports, exports and lines beginning with table or component
markup. It strips Markdown link destinations. The CLI supplies the final
prose counts.

For the four repositories, take the last commits through 2021-12-31
23:59:59 UTC and 2026-12-27 00:00:00 UTC. In each project sort common
paths with differing blob IDs by the SHA-256 digest of the path. Use
`docs/` for .NET and VS Code, `aspnetcore/` for ASP.NET Core and `source/`
for Home Assistant. Include `.md`, `.markdown` and `.mdx`. Exclude includes,
snippets, samples, blog posts, release notes, media and tables of contents.
The CLI received `.markdown` files with a `.md` extension.

Search merged PRs in each project with
`is:pr is:merged author:app/copilot-swe-agent merged:>=2026-01-01`.
Take up to 25 per project from the initial results. For the follow-up,
sort by creation date descending, skip the initial PRs and take 70 per
project. Use files with a patch and added lines among the first 100
files the GitHub API returns. Two PRs reached that limit.

Pick the file with the most added lines among eligible documents.
The initial sample allowed both modified and added files. The follow-up
allowed only additions. For existing files, compare the PR base and head
revisions. Use Python's `difflib.SequenceMatcher` with `autojunk=False`
on lines and separately on tokens, keeping inserted and replaced spans
in the head. The byte tokenizer uses `[\w\x80-\xff]+|[^\s\w\x80-\xff]`.

For added pages, take the closest unused historical page by absolute
difference in log word count. Require the same project and a length
ratio of at most 1.20, longer over shorter. Process the initial set in
recorded order. Process the follow-up by decreasing length, breaking
ties by URL. Keep the 11 original controls reserved.

</details>

To inspect a particular highlight, build [Unswell 7f2215396044](https://github.com/stokaro/unswell/commit/7f2215396044b7ef854c8dbdbb7dca41f987ac1f).
Save the source bytes from the linked revision in a clean directory and
verify the digest. For the Goose example, run the following command
outside a project with an Unswell configuration.

```sh
unswell check --project-root . --profile technical --no-gate --include-source \
  --report json:goose.json --report html:goose.html goose.mdx
```

The `ai_sounding.wording_highlights` entries carry both ranges and the
review question. The [playground](https://play.unswell.dev/) displays
the same selection for this build. Its live version can change.
