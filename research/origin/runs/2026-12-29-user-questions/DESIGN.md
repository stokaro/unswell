# Can someone still solve the reported problem?

Freeze [the tasks](questions.tsv) before looking for passages in
this run. The assistant doing the review has worked on this corpus
before. A public account supplies provenance for a task. It does
not establish who wrote the post or whether they used AI.

## Where the tasks came from

On December 29, 2026 I searched GitHub for
`repo:stokaro/ptah is:issue -author:denisvmedia created:<2026-12-29`.
The search returned 34 issues, open and closed. I excluded 14 bot
posts and two workflow tasks (#1 and #14). I turned each remaining
opening report into one question about documented behavior in the
frozen snapshot. These are my paraphrases. Two reporters supplied
the 18 tasks, one of them supplied 16. The reports describe several
releases. The test does not try to reproduce old bugs.

I took the one external question from the two Ptah Discussions.
The other is a maintainer welcome. D4400 preserves the original
question. I saw the reply during collection. Only the documentation
can justify an answer here. I used no issue comments for tasks.

For a separate transfer test I took all 24 opening posts in
pressly/goose Discussions, category Q&A, on the same date.
I translated each need into one question. They concern a different
product. G650, G722, G768 and G965 require a specific Goose error,
upgrade, API or table. Keep those four in the inventory as outside
scope. Test the other 20 needs against Ptah, including requests it
may not support. Do not pool the two projects.

The digest covers the UTF-8 title, one LF and the opening body with
CRLF changed to LF. Posts may change. The links identify the source.
I picked Goose because the proposed edits include a migration guide
for its users. Treat any overlap as exploratory.

## Before running a reader

Use the same 182 Ptah documents as the previous reading experiment.
For every in-scope question search for a sufficient passage and
record a minimal key or explain the gap. A direct, documented
refusal can answer a question. Silence cannot. Keep partial matches
and unresolved requests in the denominator. Select one contiguous
passage per supported task, without regard to overlap with any
edit. Record the evidence before scoring changes.

Test both previous sets of 11 and 26 cuts on the corpus. Count
passages actually changed. Also measure whether a fixed lexical
search still finds the selected passage's page in the top five.
An untouched passage or a search hit alone cannot validate a cut.

Where the passage has a complete prose sentence supporting the
answer, remove the strongest one as a stress test. Also remove a
different nearby sentence with the least bearing on the answer
where possible. Record expected information loss, including any
ambiguity, for each edit before inference. These deliberate edits
measure sensitivity. They do not estimate how often edits are safe.
Keep examples in code and tables intact.

Use the same isolated Qwen3 4B reader and prompts as in the
[previous study](../2026-12-29-question-replay/README.md).
Test original, changed passages and no text. Run identical prompts
for the same task only once. Shuffle distinct responses for grading
against the key without the variant or frequency. Only a correct
answer followed by a failure counts as a loss. Report failed
originals separately. Check guesses without text. Compare against
checking words of the first answer. Keep the experiment in research.
