# Follow-up on explicit page disclosures

After the eight tests, we found the `ai-usage` field in the
[.NET instructions for breaking changes](https://github.com/dotnet/docs/blob/25862682b8bbf636580ab70f6b28eb39bac8b08a/.github/prompts/breaking-change.md#L25-L53).
The field appears on 40 of the 94 additions and on 65 of the sampled
2025 documents. The instructions request separate sections about previous
and new behavior. They leave the exact opening words to the writer.

The following exploratory comparison was set before counting expressions
on the rest of the two repositories. We chose `rather than` after seeing
its controlled result. The compatibility template is a descriptive check.

- Use the December 2026 snapshots of `dotnet/docs` and `dotnet/AspNetCore.Docs`
  from the first study. Apply the same path filters as in the PR check.
  Exclude paths selected in that study or any PR or historical document
  from the eight tests. Exclude duplicate bytes within this new sample.
- Read single-line fields in the initial YAML front matter. Require
  `ms.date` in 2026 and 100 English prose words by our extractor. Accept
  U.S. and ISO dates. Treat `ai-assisted` and `ai-generated` as explicit
  disclosures. A missing field leaves authorship unknown. Exclude any
  other value. The date describes the page and can differ from its
  creation date.
- Within repository, first subdirectory under its documentation root,
  and document family, match each disclosed page with one unmarked page.
  Use the 1.25 ratio and the ordering and tie rules in the PR check.
  Use both types of disclosure for the main comparison and show the
  counts by type. Check a tighter 1.10 ratio and the subset outside
  compatibility pages for sensitivity.
- Report the one-sided paired sign test on the rate of `rather than`
  at 0.05. Also give the signs by section after averaging within each
  section. Project conventions and missing disclosures limit interpretation.
  Do not use any of these results to estimate authorship or product accuracy.
