# Does asking twice add anything?

I added this secondary comparison while the reader was running, before
reviewing its answers. The [original design](DESIGN.md) remains the
primary test. Here is a cheaper way to use the first answer. Check
whether any word of that answer disappears entirely from the edited
text. Ignore question words and a fixed set of common words. Keep
negations, numbers and identifiers. Use [the same tokenizer](control.py)
for each input.

Compare this flag with a lost answer on the second reading, using only
questions answered correctly on the original. Count all four outcomes
against the expected loss on each set. Exclude ambiguous expectations.
Check both after dropping correct closed-book answers too.

These are deliberately targeted questions. Dropping the sentence
that prompted a question is already a strong indication of what the
writer of the question expected. Report that lookup as a design check
on the reserved pages. It uses the assignment, which a general editor
would not have. Do not equate any of these results with the ability
to choose questions or recommend cuts in new documents.
