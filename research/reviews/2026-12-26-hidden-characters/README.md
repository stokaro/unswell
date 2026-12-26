# Characters that a reader cannot see

December 26, 2026. A zero-width space inside a word hid the word from every rule of
`unswell check`. The rules now read a page without the characters that show nothing, and
`format.hidden-character` names them. This record measures two things: whether the rule is
quiet on pages that people wrote, and whether anything else moved.

[RESULTS.md](RESULTS.md) holds the numbers, and `make check-hidden-characters` recounts
every one of them from the data here. The bars were written on
[issue 675](https://github.com/stokaro/unswell/issues/675) before the rule ran on a
measured part. [ADR 0069](../../../docs/adr/0069-text-as-a-reader-sees-it.md) has the
decision, and [the documentation](../../../docs/hidden-characters.md) says what the rule
reads.

## Outcome

Both bars hold.

- **H. Quiet on people.** The rule reports 2 of 562 README files from before November
  2022 and 1 of 60 documentation pages of the test part. The limit is one in twenty. Five
  of the 627 pages could not be read, and counted as reported they change nothing.
- **S. Nothing else moves.** 6,284 files hold none of these characters. On each of them
  the findings with their places, the counts, the readings, and the index are those of
  the build before the change.

Without a bar: on the test part of the cleanup commits the rule reports 3 files before the
commit and 3 after it, each for an emoji selector with no emoji before it. Whether people
take hidden characters out when they clean a page can't be read from so few.

## Two readings

The rule, its lists, and its exceptions were chosen on the development part and on nothing
else. That part showed one mistake at once: a selector at the start of a heading was not
reported. Commit `9ad25322` holds the build that then read the measured parts.

That first reading found a defect that no bar covers. A bold label in a list lost its mark
when a hidden character stands right after its asterisks. The build was corrected, and the
measured parts were read a second time. The bars held in both, with the same counts for bar
H. [first-reading.json](first-reading.json) keeps the first numbers. So a bar here says less than
one read on pages that no run has seen, for the part of the code that finds bold labels.

## What moved

A file that holds one of the characters can get another result, and that is the purpose of
the change. On most of them only a place moved: the mark of an emoji now covers its
selector. RESULTS.md lists the nine files with another reading or count.

On eight of them the wording reading moves by 1 to 4 points or the index follows it. The
ninth pair is one page before and after an edit, with a paragraph of a single left-to-right
mark. Its wording goes from 8 to 39. The old build gives 39 as well once that mark is
deleted from the file, so the old number was the odd one.

The files of this repository that moved are mostly tests with a byte order mark in a string.
A string of that mark alone is no prose now, and the block is gone.

## Builds

Before: commit `a2d5ae67`, the one that issue 675 was written on. After: the build of this
change. Both ran with every rule on, the opt-in ones too, over the same directories of files.

What a file holds was counted apart from the engine, with the Unicode tables of Python. A
character reference and an escape in a literal count as the character that they spell.

## Data

| File | Rows |
| --- | --- |
| `data/pages.jsonl.gz` | each page and use: its set, part, side, and id, whether it could be read, what it holds, whether both builds agree, the words that the rule reports for each character, and both results where they differ |

No text is stored, and no word of a page. The ids are those of the
[record of November 12](../2026-11-12-human-reference/README.md), which has the
repository, the commit, and the path of each page. A file of this repository has a hash of
its path.

137 files are gone from GitHub since that record. Two README files are not UTF-8 text without
NUL bytes, and neither build reads them.

`scripts/pages.py` lists the pages and `scripts/measure.py` compares the builds. The pages
were fetched with `fetch_raw.py` of the
[record of December 25](../2026-12-25-wording-network/README.md). Files of this repository
over 40,000 bytes were left out, because a report with every rule on didn't fit in memory.

## Not measured

The blog posts and the style-guide articles of the earlier records, whose texts stay with the
maintainer. Look-alike letters in real pages: no page of any set has one that the rule
reports, so nothing here says how often it is right about them. Pages in other scripts.
