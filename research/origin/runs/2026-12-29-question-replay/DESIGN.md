# Does a deletion cost a reader an answer?

What can a reader still answer? Freeze these two sets before the run.
These are familiar
Ptah pages, so neither set can estimate performance on a new project.
Keep both studies separate from production and from authorship labels.

## Revisit the editorial advice

Test all 34 items in the [claim review](../2026-12-29-claim-evidence/README.md).
Keep the 26 proposed cuts separate from the six rejected cuts, one
withdrawal and one stylistic choice. Include the three difficult cases
N90, S9 and S37 discussed there. Ask one concrete question per item.
Use the paragraph plus enough context to cover the recorded evidence.
Keep that window fixed across versions. A question tests one point.
It cannot certify that every function of a sentence survives.

## Reserve other pages

Start with the same 182 files. Exclude every page with any of the
362 earlier deletion decisions or 242 subsequent decisions. Of the 43
remaining pages, take all 33 with a ready paragraph in the
[frozen inventory](../2026-12-28-sentence-deletion/scores.gz).
These pages had no deletion decisions, though some were development
pages in the original work. No model or threshold tuning on them.

Choose one ready paragraph per page by the lowest SHA-256 digest of
`question1/pageID/paragraphID` in decimal. Take the first two
sentences in reading order. Ask one question about each, using the
paragraph alone. For each question try the original, deleting the
sentence that prompted the question and deleting the other sentence.
A question about the remaining sentence may still lose its answer
if that sentence depends on the missing one. Judge this explicitly.

## Protocol

Codex, an AI assistant, writes questions and required answer points
in English. Before inference, record whether the source still supplies
the answer after each cut, with reasons and original byte locations.
Mark unclear cases separately. Keep every item, including weak
questions. Record the reader, prompt and decoding parameters before
inspecting answers. Follow [ADR 0041](../../../../docs/adr/0041-assistant-review-acceptance.md).

Use a separate local model as the reader. Give it one passage and
question per request, without the key, history, labels, proposed
edit or other version. Allow an explicit unknown answer. Also run
each question with no passage to probe guessing. Shuffle requests.
Ask for short free text. Use no retries for poor answers.

Mix identical question and response pairs once for grading. Hide
arm, source, expected effects, scores and frequency from the grading
sheet. Codex grades against the frozen key before joining the results.
Accept paraphrases that cover all required points. Keep partial,
incorrect and unknown answers separate. Contradictions fail.
The same assistant knows the questions and can recognize cases.
This is a test of one model reader, without human comprehension data.

Count right to wrong, right to right, wrong to right and wrong to
wrong by group. Only the first transition is a detected loss.
Count initial failures as unavailable for conditional loss rates.
Report misses on expected losses and alarms on preserved answers.
Repeat after excluding questions answered correctly without text.
Show the number of cuts affected by at least one lost answer, including
the other sentence's question. Report damage and harmless deletion
examples alongside model errors. Publish all decisions even if the
test cannot distinguish the two.
