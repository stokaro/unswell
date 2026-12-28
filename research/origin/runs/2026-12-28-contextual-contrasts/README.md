# Which contrasts can an editor cut?

A paragraph in the [Ptah lint guide](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/reference/lint-rules.md#L55-L60)
explains that a command reports findings. It gives the one condition
that changes the exit code. Then it repeats the distinction between
reporting a problem and stopping an operation. We can end the paragraph
after the condition and keep the configuration switch intact.

A similar contrast in the [approval guide](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/operate/ai-agent-permissions.md#L97)
limits approval to a single configured target. Dropping the contrast
would remove the warning about other databases in the same class.

The new screen picked both passages. Across **all 33 locations** it
selected, Codex would shorten 11 and keep 22. Even the more selective
screen would send an editor to two useful distinctions for every cut.

**Decision.** Leave [contrast density](../../../../docs/adr/0043-contrast-frequency-opt-in.md)
opt-in. Keep the new screen in research. It missed too many edits and
showed no consistent association with AI assistance across repositories.

The [twelve Ptah edits](#twelve-ptah-edits-from-the-initial-review)
give the source lines and a possible revision for each cut in the first
sample. A [local inspection script](inspect_page.py) shows the decisions
the screens make on another file.

## How context changed the review

The [earlier study](../2026-12-28-documentation-constructions/README.md)
counted individual expressions. This time we used Unswell's parser to
find each comparison, keep its original byte range and test the text
around it. A single note from the existing rule can highlight several
locations. All comparisons below count locations, including related
ones. A cut means the text nearby already makes the same point and
an editor can remove the repetition without losing a requirement.

We [reserved the sources](https://github.com/stokaro/unswell/commit/02c968c4b44015d186744fc35a761498e0828393)
and [fixed the screens](https://github.com/stokaro/unswell/commit/5ce8c8e170efd1047ea561cb543331a84143c8b0)
before the main run. The **focused screen** looks for either of two
clues. The previous sentence may share two distinct content words with
the rejected alternative. Or another comparison may come just before
a comparison with an explanatory phrase, such as `because` or `, so`.
A guard skips alternatives containing numbers, protected text or
certain qualifications. The [protocol](PROTOCOL.md) gives the exact
windows, exceptions and sampling rules.

Codex reviewed every comparison marker on 45 sampled pages. Of 119
locations, 26 had a proposed cut, 92 needed the distinction and one
remained uncertain. The table counts the uncertain case against precision.

| Selection | Reviewed locations | Cuts | Keeps | Uncertain | Cuts per selection | Share of 26 cuts found |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| All markers | 119 | 26 | 92 | 1 | 21.8% | 100% |
| Existing opt-in rule | 48 | 11 | 37 | 0 | 22.9% | 42.3% |
| Another contrast nearby | 7 | 2 | 5 | 0 | 28.6% | 7.7% |
| Explanatory phrase | 13 | 7 | 5 | 1 | 53.8% | 26.9% |
| Words from the previous sentence | 16 | 5 | 11 | 0 | 31.3% | 19.2% |
| Focused screen | 19 | 7 | 12 | 0 | 36.8% | 26.9% |

Only two cuts appeared in both the existing and focused selections.
The new screen gained five and lost nine. Our decision criterion required
at least as many cuts with fewer distractions. Leaving one page out at
a time gave a cut fraction of 33.3–38.9% for the focused screen and
21.7–25.0% for the existing rule. Coverage stayed lower for the focused
screen in every case, at 24.0–29.2% versus 40.0–44.0%.

### What the sample leaves out

We sampled pages with one to eight markers and gave extra places to
pages with a focused hit. These are counts of agreement with one
assistant on that sample. They cannot establish how much time an editor
saves. The 39 pages with more than eight markers contain 631 of the
1,734 locations. This review cannot estimate missed edits on those pages
or outside the construction family.

| Source | Pages with a focused hit | Other pages with a note | Pages with singletons only | Cuts / locations reviewed | Existing rule found | Focus found |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Ptah | 4 | 5 | 4 | 12 / 45 | 7 | 2 |
| Controlled writing | 4 | 5 | 4 | 7 / 32 | 2 | 1 |
| MicrosoftDocs | 10 | 5 | 4 | 7 / 42 | 2 | 4 |

The [frozen review](https://github.com/stokaro/unswell/commit/59543c5bcce73e8ef6e083c462021277fa568379)
preceded scoring. The sheets hid screen flags and source labels.
A window on page 09 exposed an `ai-generated` field in the source.
Both decisions there were keeps. Removing that page leaves 7/19 for
focus and 11/46 for the existing rule. The replay now masks front matter.
Domain terms, similar versions of the same guide and familiar examples
also make this a partially masked review.

### Check every focused hit

We [then reviewed](CENSUS.md) the other 14 locations with the screen
known. Four were cuts, all on Ptah. This brings Ptah to **6/17**, the
controlled material to 1/4 and MicrosoftDocs to 4/12. The two reviews
together cover all 33 focused locations on the 1,876 complete inputs.
They supply no extra credit in the first table.

One passage on [reporting a structural difference](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/direct/compare-and-drift.md#L434-L437)
matches a [known development example](../../../reviews/2026-10-04-contrast-defaults/accepted-loss.json).
Removing it leaves 10 cuts at 32 locations. Another example shows
the cost of a false alarm. In [the chunk settings](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/inference/reference/specification.md#L135-L138),
rejecting an invalid overlap and clamping it have different outcomes.
The second comparison in the sentence explains that difference.

## Do models use these combinations more often?

We ran the full CLI on 1,879 inputs from the two earlier studies.
Three reports were incomplete, one Ptah page and one page in each
MicrosoftDocs arm. We excluded them from volume counts and dropped both
affected pairs for the comparison. The 1,876 complete reports cover
2,512,612 prose words. The normal rule issued 171 notes spanning 368
locations. The focused screen selected 33 locations on 28 pages.

| Complete inputs | Pages | All markers | Existing rule | Focused screen |
| --- | ---: | ---: | ---: | ---: |
| Ptah outside Atlas | 169 | 879 | 294 | 17 |
| Historical originals | 38 | 30 | 2 | 0 |
| Generated from facts | 228 | 175 | 22 | 4 |
| Model edits | 227 | 168 | 8 | 0 |
| MicrosoftDocs with no disclosure | 607 | 160 | 14 | 6 |
| Marked `ai-assisted` | 567 | 274 | 22 | 4 |
| Marked `ai-generated` | 40 | 48 | 6 | 2 |

The Ptah maintainer reports that models wrote the guides without
human edits. We use those pages for inspection and volume only. In
MicrosoftDocs a missing field leaves authorship unknown. A disclosure
applies to a whole page and says nothing about a particular sentence.

For the controlled tasks we averaged each source's change in markers
per 1,000 words over six outputs, then averaged by repository. For the
606 complete MicrosoftDocs pairs we averaged within each repository.
Each repository supplies one direction. The table gives increases,
ties and decreases, then the one-sided sign test with Holm adjustment
across six tests in each comparison.

| Selection | Generation, 20 repositories | Adjusted p | Disclosed pages, 9 repositories | Adjusted p |
| --- | ---: | ---: | ---: | ---: |
| All markers | 12 / 1 / 7 | 0.898 | 7 / 0 / 2 | 0.539 |
| Existing opt-in rule | 4 / 15 / 1 | 0.898 | 3 / 4 / 2 | 1 |
| Another contrast nearby | 3 / 17 / 0 | 0.750 | 2 / 7 / 0 | 1 |
| Explanatory phrase | 5 / 13 / 2 | 0.898 | 2 / 4 / 3 | 1 |
| Words from the previous sentence | 2 / 18 / 0 | 0.898 | 2 / 4 / 3 | 1 |
| Focused screen | 2 / 18 / 0 | 0.898 | 2 / 4 / 3 | 1 |

No screen passed the 0.05 criterion. For editing, all 20 repositories
tied at zero focused hits. These rare events leave little power to
detect differences. Ten input records repeat bytes from other versions
in the controlled tasks. We retained each assigned task for the paired
analysis and sampled identical text only once for editorial review.

## Does the explanation cue work on other pages?

The 7/13 result for explanatory phrases suggested trying that cue on
its own. We [fixed a new test](https://github.com/stokaro/unswell/commit/6c408e0a258b40b528d40eeccc1cd0442b58b3e1)
on 4,584 other MicrosoftDocs pages. Six scans were incomplete. This
time we checked the first suggestion a reader would see on each
selected page. We kept the wording test and the editorial rubric
unchanged.

| Selection | Pages reached / 4,578 | Locations | First suggestions reviewed | Cuts | Descriptive 95% Wilson interval |
| --- | ---: | ---: | ---: | ---: | ---: |
| Existing opt-in rule | 98 | 220 | 24 | 0 | 0–13.8% |
| Explanatory phrase | 82 | 89 | 24 | 2 | 2.3–25.8% |

For example, the [PowerShell reference](https://github.com/MicrosoftDocs/PowerShell-Docs/blob/7fc681d1cd5cfb1a3129621e5be5d53fcee80f66/reference/7.5/Microsoft.PowerShell.Core/Invoke-Command.md#L1204)
already assigns all results to the reconnected session. The ending
repeats that they cannot split across sessions. Other PowerShell
comparisons explain why filtering during retrieval saves work.
These two examples have the same surface cues.

The [48 decisions](https://github.com/stokaro/unswell/commit/2369994c536fca061a0e42bb91959afce5e3a4d5)
covered 46 pages. Two pages contributed distinct locations to both
samples. Templates also repeat across files. Counting identical
sentences once after [collapsing whitespace](sentences.tsv) leaves
2/17 for the explanation cue and 0/21 for the existing rule. The
intervals treat observations as independent, so they can understate
uncertainty. The [follow-up](FOLLOWUP.md) used different page mixes
and a different selection unit from the first review. Both methods produced many suggestions the reviewer would dismiss.
This comparison gives no estimate of recall.

## Twelve Ptah edits from the initial review

These are suggested edits for the linked passages. The last two columns
show whether each screen pointed to the reviewed comparison. Leave
surrounding conditions, code and examples in place.

| Passage and first line | Proposed wording or edit | Existing rule | Focused screen |
| --- | --- | --- | --- |
| [Object storage · 126](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/operate/object-storage.md#L126-L127) | A stopped proxy fails the pull because it is a configuration problem. Keep the preceding list of failures that end the read. | Yes | Yes |
| [AI assist · 33](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/operate/ai-assist.md#L33) | Read the reported version. | No | No |
| [AI assist · 118](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/operate/ai-assist.md#L118-L119) | A pasted block arrives as one question and keeps its line breaks. | Yes | No |
| [Verify a release · 44](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/operate/verify-a-release.md#L44-L47) | Versioned migrations and direct schema changes use the same grammar as a pre-migration check. | No | No |
| [Lint rules · 57](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/reference/lint-rules.md#L57-L60) | Findings leave the exit code unchanged unless `PTAH_ATLAS_PLAN_LINT_FAIL_ON_ERROR=1` requests a threshold. | Yes | Yes |
| [Choose a consistency mode · 53](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/inference/strategies/choose-a-consistency-mode.md#L53) | Measure the write cost. | No | No |
| [Plan provider capacity · 64](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/inference/strategies/plan-provider-capacity.md#L64-L65) | If the provider limits your rate, lower `--batch-inputs` and run the backfill in sessions. | No | No |
| [Plan provider capacity · 105](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/inference/strategies/plan-provider-capacity.md#L105-L108) | Ptah rejects a specification without `truncate` before any verb runs. Keep the next explanation of why silent truncation produces misleading search results. | Yes | No |
| [Editor and shell · 37](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/extend/editor-and-shell.mdx#L37-L39) | The exact line varies by shell and platform. The binary prints the line for yours. Keep the help command and platform details. | Yes | No |
| [Resume and recover · 38](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/inference/guides/resume-and-recover.md#L38-L39) | Fix the endpoint and run `backfill` again. It resumes from its checkpoint. | Yes | No |
| [Visualize · 175](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/schema/visualize.mdx#L175-L177) | A local `--format svg` run can produce a correct diagram with different bytes. This is expected. | Yes | No |
| [Visualize · 298](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/schema/visualize.mdx#L298-L299) | If the rendered diagram loses relationships, the visualization has a bug. | No | No |

### Four further edits with the selection visible

The later review of the remaining hits on Ptah found these four cuts.
The first was the familiar example from the previous policy review.

- [Drift checks](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/direct/compare-and-drift.md#L434-L437) · Keep the defined answer and the description of its contents. Drop the aside about falling over.
- [Verification](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/inference/reference/commands.md#L299) · End the sentence once the directory satisfies the index policy.
- [Protobuf exports](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/schema/protobuf.md#L528) · Keep the reason for editing the line and stop when Ptah refuses the modified file.
- [Validation](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/schema/validate-and-format.md#L343) · Remove “rather than carrying on” after the render fails. Preserve how the other targets handle the name.

## Reproduce the study

Run the following commands in this directory with Python 3.10 or later.
They use the standard library and the repository's existing archives.

```sh
python3 -B summarize.py
python3 -B followup.py
python3 -B -m unittest -q test_contrasts
```

[Main measurements](pages.jsonl.gz) and [additional measurements](remaining.jsonl.gz)
contain identities, source digests, status and byte ranges. Public
document bodies stay outside these files. Each row of the [initial
review](review.tsv), [additional review](census.tsv) and [first-suggestion
review](one.tsv) records a decision and its reason. Cuts also include
a repair. Keys combine the sheet number and zero-based starting byte.
The additional review uses the full inventory row number. End offsets
are exclusive. The scripts print source references for all decisions.

To repeat the scans, build the CLI with `make build` at
[the measured build](https://github.com/stokaro/unswell/commit/3707fa55d6d9c237e68a8a262d1ef835e6d0d052).
Its Go code matches [the study base](https://github.com/stokaro/unswell/commit/6971986ea031426679ca0f74c33045933898fc26).
Save the exact bytes for each GitHub file in a directory under its
SHA-256 digest. Use the raw file at the commit in each record's URL.
The controlled texts come from the [long prose archive](../../../generation/studies/long-prose-v3/README.md).
Both commands check the new results against the committed measurements.

```sh
python3 -B experiment.py --binary /path/to/unswell --cache /path/to/files
python3 -B followup.py --binary /path/to/unswell --cache /path/to/files
```

For one local Markdown or MDX file, try the [inspection script](inspect_page.py).
It prints every marker in context, the screens that selected it and
the UTF-8 byte range. The script runs both CLI passes in a temporary
directory with the study configuration. It leaves the source untouched.

```sh
python3 -B inspect_page.py --binary /path/to/unswell guide.md
```
