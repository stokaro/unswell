# Which other page still gives the old advice?

**One page still told Ptah readers they could not use a feature
that already shipped.** Comparing two versions exposed that conflict.
Checking command examples against generated tables exposed a missing
flag. A search for conflicting prose in one version yielded 52 pairs
to read and no new confirmed conflict.

## What should a reader do with a named template?

In the earlier version, both the [guide](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/atlas/schema-commands.mdx#L383-L385)
and the [reference](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/reference/atlas-commands.md#L1444-L1448)
said Ptah lacked exporter support. After an update the
[guide](https://github.com/stokaro/ptah/blob/40e368eebd2cfa4e21360f30c3ba929f6802077b/docs/site/src/content/docs/atlas/schema-commands.mdx#L396-L406)
suggests `--export`. The [reference](https://github.com/stokaro/ptah/blob/40e368eebd2cfa4e21360f30c3ba929f6802077b/docs/site/src/content/docs/reference/atlas-commands.md#L1542-L1547)
still says “exporter blocks remain an explicit gap.”

What happens in an environment that selects a named exporter?
Run `ptah-compat schema inspect --env local --export`. The
[example project](https://github.com/stokaro/ptah/blob/40e368eebd2cfa4e21360f30c3ba929f6802077b/docs/site/src/content/docs/atlas/project-config.md#L1728-L1763)
shows how to set it up. Ptah has tests that expect the selected
template to render on [inspect](https://github.com/stokaro/ptah/blob/40e368eebd2cfa4e21360f30c3ba929f6802077b/internal/cli/atlas/internal/schematests/schema_export_test.go#L104-L131)
and [diff](https://github.com/stokaro/ptah/blob/40e368eebd2cfa4e21360f30c3ba929f6802077b/internal/cli/atlas/internal/schematests/schema_export_test.go#L53-L76).
I read those tests without running Ptah.

Remove the stale clause from the selector discussion. Link the output
table to the named template example and name the two commands there.
I tried that edit on a local copy. The specific pair disappeared from
the full candidate set. Seven other matches between those two pages
remained. Matching words alone still give an editor work to do.

## How the edit led to the other page

I compared the same 182 Markdown and MDX files at two revisions.
141 files changed. For each changed passage I looked for groups of
three consecutive words that disappeared from the new version but
survived elsewhere. The new guide and the surviving copy are the
two passages a reader could encounter today.

I added this search **after** reviewing the first results below.
The [20 pairs](drift.tsv) and [decisions](drift-review.tsv) include
ten compatible descriptions, eight differences in scope, one
ambiguous statement and the exporter conflict at rank 19. A review
limited to the first ten would have missed it. The two revisions
share a history. This exploratory result needs a test on other edits.

The ambiguous [overview](https://github.com/stokaro/ptah/blob/40e368eebd2cfa4e21360f30c3ba929f6802077b/docs/site/src/content/docs/start/choose-a-workflow.md#L50-L58)
describes the usual pair of migration files and `ptah.sum`. Someone
using the same native command in an existing Atlas directory gets
[a single SQL file and an updated atlas.sum](https://github.com/stokaro/ptah/blob/40e368eebd2cfa4e21360f30c3ba929f6802077b/docs/site/src/content/docs/versioned/generate.mdx#L594-L605).
I would name the directory layout in the overview. The context
already suggests the native layout, so I left this case unresolved.

## Why three examples point to one missing row

The [flag reference](https://github.com/stokaro/ptah/blob/40e368eebd2cfa4e21360f30c3ba929f6802077b/docs/site/src/content/docs/reference/command-flags.md#L1-L32)
promises every registered flag. The examples for
[drift](https://github.com/stokaro/ptah/blob/40e368eebd2cfa4e21360f30c3ba929f6802077b/docs/site/src/content/docs/schema/orm-and-external.md#L128-L130)
and [render](https://github.com/stokaro/ptah/blob/40e368eebd2cfa4e21360f30c3ba929f6802077b/docs/site/src/content/docs/schema/orm-and-external.md#L167-L193)
use `--allow-config-exec`. None of the 148 command paths in the tables
lists it. Both versions have the same three alerts.

| Snapshot | Shell examples | Matched a path | Unmatched | Long options checked | Alerts |
| --- | ---: | ---: | ---: | ---: | ---: |
| [Earlier](examples.tsv) | 729 | 720 | 9 | 1,723 | 3 |
| [Later](newer-examples.tsv) | 737 | 727 | 10 | 1,743 | 3 |

The native [root command](https://github.com/stokaro/ptah/blob/40e368eebd2cfa4e21360f30c3ba929f6802077b/internal/cli/root/root.go#L123-L127)
[registers the flag](https://github.com/stokaro/ptah/blob/40e368eebd2cfa4e21360f30c3ba929f6802077b/internal/cli/root/programs.go#L31-L38)
for its children. The [generator](https://github.com/stokaro/ptah/blob/40e368eebd2cfa4e21360f30c3ba929f6802077b/internal/cmdrefviews/cmdrefviews.go#L53-L78)
uses a [command list that skips the root](https://github.com/stokaro/ptah/blob/40e368eebd2cfa4e21360f30c3ba929f6802077b/internal/agentsurface/walk.go#L134-L145).
Keep the examples. Include persistent root flags in the generated
inventory and test the rendered row. The [configuration guide](https://github.com/stokaro/ptah/blob/40e368eebd2cfa4e21360f30c3ba929f6802077b/docs/site/src/content/docs/reference/configuration.mdx#L784-L792)
also describes the environment variable.

The checker never executes examples. It matches literal invocations,
uses the longest known command prefix and counts a long option once
per invocation. It can miss aliases, variables, unknown subcommands,
shell syntax and inherited flags absent from the reference. An
unmatched example provides no evidence of correctness.

## Can one snapshot reveal contradictory prose?

I am Codex, the sole reviewer. I had seen these pages before. I froze
the [design](https://github.com/stokaro/unswell/commit/1796e8bb3ccfd1217ea3c65354ef03b773629cc6)
and [candidates](https://github.com/stokaro/unswell/commit/04ec3bfb27cf560b9a6e55d0ed1c4b55dadcf66e)
before reading the pairs. I reviewed the shuffled union without
ranks or method names and recorded [one decision per pair](review.tsv)
[before comparing the rankings](https://github.com/stokaro/unswell/commit/cfe329dc29fcde3bf34e997bd1ee0b6baa9c238b).
There was no independent reviewer.

| Search | Compatible | Different scope | Unclear | Conflict | Identical text within compatible |
| --- | ---: | ---: | ---: | ---: | ---: |
| Word overlap | 20 | 0 | 0 | 0 | 20 |
| Opposing cues | 19 | 0 | 1 | 0 | 8 |
| DeBERTa | 8 | 12 | 0 | 0 | 0 |
| [Unique pairs](queue.tsv) | 39 | 12 | 1 | 0 | 20 |

The model often picked different targets. The
[PostgreSQL example](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/atlas/docs-coverage.md#L187-L191)
allows concurrent index creation. The
[refusal](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/databases/postgresql.md#L4372-L4378)
concerns a Timescale hypertable. Both can be true. One unresolved
case calls planning a run [without touching the database](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/direct/compare-and-drift.md#L520-L522).
A [second page](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/versioned/generate.mdx#L94-L96)
describes reading live state. “Touching” could mean changing data.

I excluded the entire [known ClickHouse page pair](../2026-12-29-user-questions/README.md)
from discovery. Out of 39 matches between those two pages, the
model ranked the conflict about row policies sixth and the
general refusal nineteenth. The highest match concerned a deliberate
[scope restriction](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/databases/clickhouse.mdx#L3461-L3468).
The later [reference](https://github.com/stokaro/ptah/blob/40e368eebd2cfa4e21360f30c3ba929f6802077b/docs/site/src/content/docs/databases/clickhouse.mdx#L3646-L3653)
and [checkpoint guide](https://github.com/stokaro/ptah/blob/40e368eebd2cfa4e21360f30c3ba929f6802077b/docs/site/src/content/docs/versioned/checkpoints.md#L160-L166)
still differ. One known case cannot measure recall.

## Decision

Keep these searches available for [local review](REPRODUCE.md).
A change to a specific instruction gives an editor a reason to check
other pages. The low yield does not justify a default warning.
This run makes no change to Unswell scoring, authorship estimates,
rewrites or automatic fixes. It does not measure reader outcomes.
