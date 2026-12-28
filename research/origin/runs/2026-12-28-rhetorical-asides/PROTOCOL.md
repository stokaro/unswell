# Candidate and review units

Use one row per available sentence reported by the technical profile.
Replace excluded bytes with NULs to prevent matches in or across code.
For the searches require terminal punctuation (a period, question mark
or exclamation point). The independent reading includes fragments too.

The [patterns](asides.py) define four overlapping families. Prefer a
focused match, then the first family in this list, then its first match.

1. Emphasis covers reminders and claims of importance. Consider every
   match for review, since a writer can trim a lead-in to a long sentence.
2. Images come from a short list of expressions like “under the hood”
   and “promise.” Some are ordinary technical terms. The earlier edit
   with “teeth” informed the list.
3. Contrasts include explicit alternatives and comma-led negations.
   Prefer short comparisons with a linking verb and a comma.
4. Summaries include openings like “That is” and “In short.” Keep
   explicit introductory phrases ending in a comma in the focused set.

Other focused matches must fit in twelve whitespace-separated tokens
and pass a filter for protected ranges, technical punctuation, digits,
conditions and qualifications. The filter cannot recognize every
identifier. No match is an instruction to delete a sentence.

Use the [planned sample sizes](DESIGN.md). Within each group, order
by the SHA-256 digest of the ASCII string
`aside1/<source SHA-256>/<decimal sentence start>`. Use `review1` for
a second shuffle of the combined draw. Read the five audit pages in
source order. Save half-open UTF-8 byte ranges for the sentence, cue
and any edit. Mark each sentence keep, uncertain, trim or drop.
For a trim preserve the replacement or record an empty string for a
deletion. For a drop remove the entire sentence. A sentence may contain
a cut beyond the detected cue. Count that separately as a miss.
