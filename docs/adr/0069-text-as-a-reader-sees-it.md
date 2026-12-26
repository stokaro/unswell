# ADR 0069: The rules read a page as a reader sees it

Status: proposed on December 26, 2026. It takes effect when the maintainer
merges it.

## Context

A zero-width space inside a word hid the word from every rule. `unswell check`
fails on "It is important to note that" and passed the same sentence with U+200B
inside `important`. The run was complete, no report said that a word went
unread, and on a rendered page the two sentences are the same. A gated phrase
passed in the same way. So did a page with a zero-width space in each stock word and
a horizontal bar for each em dash: its marks fell from 98 to 23.

`AGENTS.md` says that a missing capability cannot pass a gate. A sentence that the
rules cannot read is one.

[Issue 675](https://github.com/stokaro/unswell/issues/675) has the probes and the
two bars. It came from a reading of
[watermarks-remover](https://github.com/guillaumemeyer/watermarks-remover), whose
list of places where such a character belongs to the text this decision follows. No
code of it is used.

## Decision

1. **The text of a block is what a reader sees.** The extractor leaves out every
   code point with the property `Default_Ignorable_Code_Point`. It writes U+2010 and
   U+2011 as `-`, and U+2015, U+2E3A, U+2E3B, and U+FE58 as an em dash. All rules, the
   counts, and the page index read that text, so none of them needs a case of its own.

2. **The source keeps every byte.** A character left out after a visible one joins the
   source range of that one, and a finding on a word covers it.
   `document.Block.Hidden` lists what was left out.

3. **The property is derived** from the tables of Go's `unicode` package, with no
   new dependency. A test compares it with the published list for every code point,
   and another names the Unicode versions that were compared.

4. **Letters are not folded.** A table of look-alikes also maps real Cyrillic and Greek
   words onto Latin ones.

5. **`format.hidden-character` is new and on by default**, as a warning with no gate and
   no weight. It names a hidden character that does not belong to the text, and a
   look-alike letter in a word of Latin letters. [The documentation](../hidden-characters.md)
   lists what it leaves alone.

6. **What a policy asks for is read in the same way.** Phrases, terms, and values lose
   the same characters. A regex that needs one of them is refused, because it would
   pass every page in silence.

7. **The page index gets no new signal.** A mark enters it on evidence of what people
   remove ([ADR 0056](0056-rules-tested-on-de-slop-commits.md)), and there is none here.

## What was measured

The lists and the exceptions were chosen on the development part of the reference
of ADR 0056. The bars were on the issue before the rule ran on a measured part.

| Bar | Result |
| --- | --- |
| H. At most 5% of README files from before November 2022 have a report | 2 of 562, 0.4% |
| H. The same for the documentation pages of the test part | 1 of 60, 1.7% |
| S. Nothing moves on a page without such a character | 0 of 6,284 files moved |

With each page that could not be fetched or read counted as reported, the first two
are 1.1% and 3.3%.

The first reading found a defect that no bar covers. A bold label lost its mark
when a hidden character stood right after its asterisks, on two files. The build was
corrected and the pages were read again, so the numbers above are of a second
reading. The bars held in both.

## Consequences

A page that holds one of these characters can get another result than before. On nine
files of the record, without those of this repository, a reading moved by 1 to 31 points. The largest is a page with a
paragraph of one left-to-right mark: the new build gives what the old one gives for
that page without the mark.

Most pages that hold such a character hold an emoji with its selector. Their findings
stay, and the place of the emoji now includes the selector.

On the test part of ADR 0056 the rule reports 3 files before the commit and the same 3
after it. Each has an emoji selector with no emoji before it.

A look-alike letter still hides a word from the other rules. A project that gates a
phrase can gate this rule as well.

The [record](../../research/reviews/2026-12-26-hidden-characters/README.md) holds the
counts and recounts them.
