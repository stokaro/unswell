# Can an editor remove just the opening words?

After freezing the main review we saw 9 edits among 11 emphasis
suggestions in the MicrosoftDocs sample. Some involved an introductory
reminder. Test a narrower question on different pages.

Use the [remaining MicrosoftDocs inventory](../2026-12-28-contextual-contrasts/FOLLOWUP.md).
Exclude every page drawn for its earlier review. This leaves pages with
previous automated measurements but no judgments in that review or this
study. Search their original bytes for any of the prefixes below, then
run the technical profile on complete files that might match. Preserve
failures. Never treat a file skipped by the prefilter as a successful
parse.

* “Remember that”, “Keep in mind that”, “Bear in mind that” and the
  last two reminders with a comma in place of “that”.
* “It is” or “It's”, then “important”, “essential”, “crucial”, “useful”
  or “helpful”, then “to note”, “to know”, “to understand” or “to
  remember”, then “that”.
* “It is worth noting that” and “It's worth noting that”.

Require a sentence start, case-insensitive ASCII words separated by
whitespace, an ordinary final period, at least four remaining words,
no protected range in the prefix and no earlier technical finding on
the prefix. Propose only deleting that prefix and capitalizing an
initial lowercase ASCII letter if present. For each page take the first
such suggestion. Sort by SHA-256 of `lead1/` plus the lowercase
source digest. Review at most 40 pages. Also report reach on Ptah
retrospectively, with no further tuning.

Codex will read the context and judge the exact proposed edit. Keep
reminders needed for safety, a return to a prerequisite, a contrast
with the preceding text, or valid syntax and formatting. Record all
uncertainty and count it against the proposal. Report repeated sentences
and variation by project. This test estimates agreement at the first
suggestion on these pages. It cannot measure misses. No default changes.
