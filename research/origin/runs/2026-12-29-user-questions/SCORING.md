# Reading and retrieval

What counts as correct? Grade each distinct question and answer pair
once. Credit a concise
answer that resolves the question. Background details and examples in
the key may be omitted. Require a critical condition or exception
where ignoring it would change what to do. A correct part without
the rest is partial. A contradiction or an invented requirement is
wrong. An abstention is unknown. Only right counts as correct.

For I7216 require the omission marker. For I7295 require the Atomic
case and UUID mechanism. For I7513 require the single file and what
it contains without directives. I7628 concerns a matching temporary
table. I7629 asks about naming changed settings, including defaults.
For G702 accept a JSON status check or the exit flag, unless the
answer claims only pending migrations produce exit 1. For G790
require the command and no dev database. For G837 require the
rollback precaution for applied history. For G953 require the search
path mechanism and separation from revision writes. A direct yes or
no question can have a short answer.

For retrieval rank all 182 raw Markdown files with BM25. Use unique
case-folded word tokens from the question, skipping the earlier word
control's function words. Use the same tokenizer for pages. Set
k1 to 1.2 and b to 0.75. Use `log(1 + (N - df + 0.5) / (df + 0.5))`
and break ties by path. Recompute lengths and frequencies for each
corpus. The target is one selected evidence page per full answer.
This measures page retrieval, not where the model found the answer.

## Exploratory check of earlier rejections

After learning that neither proposed patch touched a selected passage,
I also checked all 604 decisions in the two earlier editorial studies.
This was during inference, before seeing answers. Exactly two removals
overlap. I added both to a separate run. Both had been rejected.
Use the same original and grade these answers in the same shuffled
sheet. Keep the two cases separate from the planned interventions.

- R54 removes the statement that the file is empty without directives.
  I expect I7513 to lose part of its answer.
- R154 removes the default name. I expect the answer about hyphens
  in an explicit name (I7516) to survive.
