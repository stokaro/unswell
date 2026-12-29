# Can a reader still answer after a cut?

**I would use a lost answer to flag a risky edit for review.** It
caught the loss of an instruction to stop, the cause of a wait and a
file the reader had to include. It also raised three alarms where I
could still find the information in the text.

I tested all [26 cuts proposed for Ptah](../2026-12-29-claim-evidence/README.md).
Qwen3 4B answered 18 of the 26 questions correctly on the original.
Of those 18, it kept 15 answers after the cut and lost three. **Eleven**
of the 15 also passed a stricter check. The model failed to give the
right answer when I withheld the passage entirely.

I wrote the questions and graded the answers as Codex, an AI
assistant. Qwen3 answered each question separately. We have no
reader study with people. This experiment leaves Unswell's rules,
scores and fixes unchanged.

## Why ask a question?

In [the installation guide](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/start/install-options.mdx#L352),
the sentence “Stop if it refuses.” ranked second by similarity in an
[earlier deletion test](../2026-12-28-sentence-deletion/README.md).
The rest of the paragraph describes success and failure in detail.
What action does the guide prescribe if cosign refuses verification?

| R107 | What the model answered |
| --- | --- |
| Original | Stop if it refuses. |
| After removing the instruction | The guide prescribes exiting with code 0 and printing the verified claims as JSON. |

That second answer describes success. The model found plausible words
in the remaining paragraph and used them for the wrong outcome.
A similar swap happened in R156. Asked what makes a report wait for
the migration lock, the reader went from identifying the runner
holding the lock to naming the timeout that bounds the wait.
In S9 it replaced the required integrity file with a directory flag.
I would keep all three instructions or explanations.

Now try the [reference data guide](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/versioned/reference-data.md#L168)
(S16). What is in the table after applying up and then down?

> The generated `down` is the exact inverse of `up`: an inserted row's down is a keyed `DELETE`, an update's down restores the prior values, and a deleted row's down re-inserts it. Applying up then down restores the original table contents.

The model answered correctly with both sentences and returned
`UNKNOWN` without the last one. The inverse operations still establish
the answer. The summary saves the reader a step of reasoning.

## Recheck the 26 proposals

The [question key](questions.tsv) and [locations](locations.tsv) also
cover nine previous rejections, one withdrawn suggestion (P4) and one
stylistic choice (N169). Each question tests one point. These 37 edits
span 34 pages. The table counts transitions between grades. A loss
requires a correct answer before the edit. A partial answer falls
short of the key.

| Prior judgment | Both right | Lost answer | Gained answer | Neither right |
| --- | ---: | ---: | ---: | ---: |
| Proposed cut | 15 | 3 | 2 | 6 |
| Keep | 2 | 4 | 0 | 3 |
| Withdrawn | 0 | 1 | 0 | 0 |
| Style choice | 0 | 1 | 0 | 0 |

I would read **R21, R140 and S16** again before cutting them.
In R21 the model still counted two changes, but invented a refusal
for a link inside the directory. The text explicitly says that link
is unaffected. In R140 the heading still attributes the pool to the
application. Removing “Ptah borrows the pool” left the model unable
to identify the owner. None of the three alarms establishes that a
person would need the sentence.

Of the eight proposals the model missed on first reading, two
produced a correct answer only after deletion (P25 and S18).
On S28 the model said that equality triggered a warning both times.
The rule says “more than.” Counting two identical mistakes as
successful preservation would hide this failure. Accepting partial
answers moves three proposals from neither right to both right.
The same three alarms remain.

On R7, R46, P1 and N91 the reader gave the right answer on both
versions **and without the passage**. That leaves these eleven for
a conservative second look. This filter is exploratory. A correct answer could still be a lucky
guess, even if a separate attempt failed.

| Item | Proposed deletion | What the question checks |
| --- | --- | --- |
| [R66](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/migrate-from/goose.mdx#L209) | The down file carries the same directive. | Which directions inherit the Goose transaction directive? |
| [R89](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/extend/write-a-provider/ydb-incomplete-knowledge.md#L51) | Two readings are wrong. | How many invalid inferences about object existence does the passage warn against? |
| [R147](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/databases/sqlite.md#L390) | A desired state can name a virtual table two ways. | What two inputs can describe a virtual table as desired state? |
| [A133](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/versioned/overview.md#L41) | Two ways, and the lifecycle after them is the same. | How does the review and execution process differ between generated and handwritten files? |
| [P20](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/atlas/retained-divergences.md#L441) | One thing here changed rather than being retained. | What part of the old refusal reporting was changed? |
| [P26](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/atlas/feature-matrix.md#L98) | Both readings are in the row. | Where is the discrepancy between the advertised and measured behavior recorded? |
| [P45](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/atlas/project-config.md#L1045) | Project data sources are lazy. | When does Ptah evaluate a recognized project data source? |
| [P52](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/inference/reference/commands.md#L339) | Nothing is lost and nothing is undone. | What happens to committed work and the recorded position on pause? |
| [N3](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/concepts/dialects-and-capabilities.md#L62) | Capabilities act at two layers. | Which two components apply capability checks or constraints? |
| [N86](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/reference/overview.mdx#L25) | Reference pages answer exact lookup questions. | What kind of task are reference pages for? |
| [S14](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/schema/export.mdx#L648) | It does not convert anything. | What conversion does the type override perform at runtime? |

## What happens on other pages?

I used the [same 182 files](../2026-12-27-wording-highlights/pages.csv).
The maintainer reports that AI wrote these documents without human
edits. This test concerns comprehension. It cannot tell who wrote
a sentence.

I excluded the 139 pages with a previous deletion judgment. Of the
43 left, one had an incomplete scan and nine lacked a qualifying
paragraph. On each of the other 33 I selected one paragraph by a
fixed hash and asked a question about each of its first two sentences.
These pages had seen use in other experiments. This was the first
deletion review on them.

For each of 66 questions I removed the sentence that prompted the
question, then tried removing its neighbor instead. The two comparisons
share an original response. They are dependent observations.

| Removed sentence | Both right | Lost answer | Gained answer | Neither right |
| --- | ---: | ---: | ---: | ---: |
| Source of the question | 2 | 55 | 0 | 9 |
| Neighbor | 52 | 5 | 4 | 5 |

The reader got 57 of the 66 originals right. Of 66 individual cuts,
56 lost at least one correct answer, six lost none and four started
with no correct answer to either question. Only one extra cut triggered
an alarm solely through the neighboring question, Q03a. The digest
was still in the passage. The model confused it with a commit.

Two of the five neighboring losses exposed real dependencies in my
review. In Q31b the goal of the SQL disappeared. In [Q32b](https://github.com/stokaro/ptah/blob/a6e583533fb1babae8a15c852d1b9ceded5c3823/docs/site/src/content/docs/start/quick-start.mdx#L47)
I asked which values depend on how Ptah was installed.

> The output names the version and platform. Their values depend on how you installed Ptah.

Without the first sentence the model repeated “Their values depend
on how you installed Ptah.” It could no longer say which values.
Without the *second*, the model answered “version and platform”
correctly even though the remaining sentence no longer connects them
to installation. The question itself supplied the missing connection.

## How much does a second reading buy?

I recorded which answers I expected each cut to remove before asking
the reader. On the 33 pages, 113 comparisons had a correct starting
answer and a definite expectation. That excludes 18 comparisons with
a failed baseline and one ambiguous case. For each comparison I
counted a loss if the second answer failed. I also checked whether
any [distinctive word](CONTROL.md) of the first answer disappeared.
The last row predicts a loss just from knowing which sentence
prompted the question.

| Test | Expected losses caught out of 57 | Alarms on 56 preserved answers |
| --- | ---: | ---: |
| Read again | 56 | 3 |
| Check words in the first answer | 52 | 6 |
| Always flag the source of the question | 55 | 1 |

The last comparison exposes the selection bias. Most questions ask
for a detail in just one sentence. A method that knows the assignment
makes fewer mistakes here than the model. The two readings caught
both lost references, but also produced three false alarms. After
excluding questions answered correctly without text, the reader
caught 54 of 55 expected losses with three alarms on 54 preserved
answers. The word check caught 51 with six alarms.

Among the 37 earlier cases, 25 had a correct starting answer and a
definite expectation. The reader caught five of six expected losses
with three alarms on 19 preserved answers. The word check caught
three with five alarms. The sixth loss was R2. The reader inferred
the empty enum value without the sentence that guaranteed it.
Recovering an answer and retaining a documented guarantee are
different tests.

## How to inspect the results

I [fixed the design](https://github.com/stokaro/unswell/commit/dbc9b03c29f5dd90f2c58e1efe3adf3e53f0b259)
and [froze the questions](https://github.com/stokaro/unswell/commit/3544b5176719e7c9efc9da46a69b411ecd25d68a)
before inference. I added the secondary word check during inference,
before grading. For the 103 questions the reader made 375 separate
responses. It answered 83 originals correctly and eight questions
correctly without text. I graded 314 distinct question and answer
pairs in shuffled order without the arm, scores or frequency and
[froze grades](https://github.com/stokaro/unswell/commit/300cd603f26b2ca96ef1922912035161cf304f91)
before comparing versions. I later clarified the R21 note. Its grade
did not change.

The [raw answers](answers.jsonl), [grades](grades.tsv) and
[reproduction steps](REPRODUCE.md) let another reviewer dispute any
call. All 103 deletions passed a full-page rescan. Each removed one
sentence and preserved the bytes and order of all other sentences.

These questions came from the sentences under test. They tell us
little about which details a reader would seek independently.
For a stronger test, collect questions from support requests before
choosing passages, then check whether the answer survives an edit.
