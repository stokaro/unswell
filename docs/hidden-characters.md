# Characters that a reader cannot see

A zero-width space inside a word changes nothing on the page. It can come with text
pasted from a web page, a PDF, or a chat window, and someone who wants a green build
can type it. Unswell deals with it in two ways:

- The rules [leave it out of the text](inputs.md#what-the-text-of-a-block-leaves-out),
  so the word is still found.
- `format.hidden-character` tells the writer where it is.

```text
draft.md:1:7: warning [format.hidden-character] Delete U+200B ZERO WIDTH SPACE in "important"; a reader does not see it.
```

The rule is on in every profile but `minimal`, with no gate and no weight in the score.

## What it reports

**A character that shows nothing.** That is any code point with the Unicode property
`Default_Ignorable_Code_Point`. The message names the code point, its Unicode name, and
the word that holds the character or stands next to it.

**A letter of another alphabet that looks like a Latin one.** The rule reports a word of
Latin letters with a Cyrillic or Greek letter that [UTS 39](https://www.unicode.org/reports/tr39/)
lists as a look-alike, such as the Cyrillic `о`. It reports fullwidth Latin letters as well:

```text
draft.md:1:7: warning [format.hidden-character] Type plain Latin letters in "impоrtant"; it holds U+043E CYRILLIC SMALL LETTER O.
```

One word gives one finding, whatever number of characters it holds.

## What it leaves alone

Some of these characters belong to the text, and the rule says nothing about them:

- a variation selector and a joiner after an emoji, the selector of a keycap, and the
  tags of a flag such as that of Scotland;
- a variation selector after a Han or Mongolian character;
- a zero-width joiner or non-joiner between two letters of a script that uses them, such
  as Arabic or Devanagari;
- a direction mark, an embedding, or an isolate in a block with right-to-left letters (an
  override is reported there too);
- U+FEFF as the first character of a file.

A no-break space and the other Unicode spaces are ordinary typography. A hyphen or a dash
that looks like another one counts as what it looks like, and gets no finding here. Units
and formulas such as `μs`, `kΩ`, and `Δt` are fine too.

A selector that stays behind when someone deletes the emoji before it is reported. The
heading looks clean, and the character is still in it.

## Refuse it in a build

After an invisible character is left out, it no longer decides a gate. A look-alike letter
still does: `l` + Cyrillic `е` + `verage` is not the word `leverage` to any other rule. If
your policy forbids a phrase, forbid this as well:

```yaml
version: 1
extends: [builtin:technical-v1]
rules:
  policy.banned-phrases:
    gate: forbid
    parameters:
      phrases: [leverage synergies]
  format.hidden-character:
    gate: forbid
```

In source code a hidden character in a string can be there on purpose, for example in a
test. An [exception](extraction-policy.md#literal-data) or a
[suppression](suppressions.md) covers it.

## Limits

- A word written wholly in Cyrillic or Greek letters is not reported, even where every
  letter looks Latin. Neither is a single such letter that stands alone.
- Of the small Greek letters only omicron counts as a look-alike. Alpha, gamma, nu, rho, and
  the others stand beside Latin letters in formulas and names, as in `PPARγ`.
- Look-alike letters of other scripts, such as Armenian or Cherokee, are not known to it.
- A block that is mostly in another script is excluded before any rule runs.
- Code spans, code blocks, and URLs are not read.
- U+FEFF at the start of a Markdown paragraph is skipped by the grammar and not reported.
- `unswell fix` does not delete a hidden character. It changes the marks of the
  [AI-sounding index](ai-sounding-index.md), and this is none of them.

The character says nothing about who wrote the page, and the rule doesn't either.

## What was measured

On pages that people wrote before November 2022 the rule reports 2 of 562 README files and
1 of 60 documentation pages. On 6,284 files without any of these characters every finding,
count, reading, and index stayed as it was before the change. The
[record](../research/reviews/2026-12-26-hidden-characters/README.md) has the numbers, and
[ADR 0069](adr/0069-text-as-a-reader-sees-it.md) has the decision.
