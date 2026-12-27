# Article transitions

Do writers use a sequence of sentence openings to guide the reader
from one point to the next? Measure the added reading load if Unswell
points to the words that do this. Keep article signals separate from
offers to continue a conversation.

## Plan before selection

Use the first 1,000 common Reuters keys in the order of the
[earlier study](../2026-12-27-style-markers/README.md) for exploration.
Inspect sentence openings, transitions, conclusions and interpretations
of significance in each cohort. Keep the next 1,000 keys for a single
confirmation pass. Report the available count if there are fewer.
A shared filename does not establish a paired generation task.

Test the selected pattern on the historical technical pages and three
model families of [long prose v3](../../../generation/studies/long-prose-v3/README.md).
Keep editing separate from generation. The earlier study already used
these pages for other patterns. Use the same Markdown settings in every
group. Count incomplete and truncated results explicitly.

Before inspecting confirmation, freeze the matcher with positive examples
and controls. Compare pages marked, pages that had no earlier article
marker, and length bands. Aim for at most 5% of each reference group
marked and a higher share in generated news. Treat these as descriptive
checks. A historical date supplies no judgment of quality or authorship.
The reviewer is the Codex assistant. Keep the gate and scores unchanged.

## Frozen matcher

On the development pages a raw search for two distinct comma transitions
anywhere marked 9 of 1,000 reference pages, 30 Claude pages and 231 GPT
pages. The four verb families followed by “the” appeared on 6, 75 and
80 pages respectively. These counts guided the choice of candidates.

- Require distinct comma transitions at sentence starts within three
  sentence steps. Include recap phrases. Pair each occurrence once.
- For interpretations of significance, require a verb and one of the
  selected noun phrases. Report at most the first per sentence.
- Keep the matcher in paragraphs. Break the transition window at code,
  lists, headings and other interruptions. Report the two kinds separately.
- Use the remaining news keys after the first thousand, up to 1,000.
  Also check the 151 engineering posts from the earlier article study.
  Count pages with a new kind and no old article kind as additions.
  Exclude reply openings and offers. A capped result may hide matches.
  Check 0–149, 150–299 and 300+ prose words. No fitting after this point.

## Amendment before confirmation

[The inventory check](https://github.com/stokaro/unswell/actions/runs/52158322456)
found exactly 1,000 common keys. The first collection has no unused
three-way sample. The run stopped before scoring any page. Keep all
Ghostbuster counts exploratory.

Keep the [matcher](https://github.com/stokaro/unswell/commit/59cdbbb0583c5a6517850fad977df45321342567)
unchanged. Check transfer on the XSum news and OpenWebText pages in
ARB instead. Use all 600 sources per domain and four H2L rewrites of
each. Count the gain and loss of marks per generator on matching source
IDs. The earlier study used these pages for different markers. Here the
development collection for the new patterns is Reuters alone. Keep the
technical and engineering controls as planned.
