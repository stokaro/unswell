# Builtin rule dispositions for issue 26

This record covers the 37 rules enabled by technical or strict at
`c35f2999b05127854bfaa797e70a478ce6016ff0`. Technical enables 30, and strict
enables all 37. The other 26 catalog rules are opt-in experiments. OpenAI Codex
(GPT-6, one assistant) supplied the new editorial judgments under
[ADR 0041](../../../docs/adr/0041-assistant-review-acceptance.md).

`filler.wordy-phrase` qualifies as a stable warning in strict. The other 36
dispositions comprise 29 advisory rules, six experimental profile policies,
and the user-configured banned phrase policy. The six experimental policies
may block under the profiles shown below. The 98% hard-default target has no
qualified builtin phrase gate in this record. The banned phrase rule has an
empty builtin phrase list and reports when a project supplies its own list.

## Evidence

The [protocol](protocol.md) fixes the source selection, two contextual screens,
and scoring criteria. The [candidate order](candidate-order.json) records the
searches and enrollment. The [source manifest](sources.json) pins 72 ordinary
README pages and 25 pages enriched for two lexical constructions. The ordinary
pages come from 48 recent repositories and 24 mature repositories. Every page
completed in both profiles. The new review covers 74 distinct reports, 33 on
ordinary pages and 41 on contextual pages. A source location shared by the two
profiles has one editorial judgment. The review also records 37 clean blocks,
34 uncertain block candidates, and one block with a revision opportunity.

The [inventory](inventory.json) records report frequency on 4,968 complete,
previously opened page records, with three incomplete and 186 unavailable.
The records may share a source version. They cover the frozen documentation,
README, page-index, and de-slop cohorts used by the
[Unicode replay](../2026-12-27-unicode-prose/README.md). Historical report counts
measure exposure to a rule. The separate prior-panel columns count joint
acceptances, joint rejections, and other outcomes from Astra and Claude in the
four [assistant-panel final-test rounds](../../corpus/2026-11-11-assistant-panel/README.md).
Those outcomes judged the corresponding rule forms at the time. The executable
catalog examples passed for every rule under review, with 39 matching examples
and 42 controls across the 37 rules.

### Stable strict warning

| `filler.wordy-phrase` findings | Accepted | Rejected | Uncertain | Precision | Descriptive Wilson 95% interval |
| --- | ---: | ---: | ---: | ---: | ---: |
| Ordinary README pages | 6 | 0 | 0 | 100% | 61.0%–100% |
| Contextual README pages | 30 | 1 | 5 | 96.8% | 83.8%–99.4% |
| Combined | 36 | 1 | 5 | 97.3% | 86.2%–99.5% |

Strict matched all 22 independently marked positive source locations. The
negative references comprise 37 clean substantive blocks and the exact wording
of a cited talk title. The warning touched zero of the 37 clean blocks and
reported the title. Five uncertain findings are excluded from precision. The
original assistant panel jointly accepted 391 of 426 findings across its four
opened final sets. That supplies corroboration across wider phrase exposure.

The observed precision supports the 85% threshold for the stable strict
warning. The combined interval treats findings as units and ignores dependence
within a document. The contextual cohort favors listed phrases, and only the
mature ordinary pages yielded findings for this rule. Measures describe
agreement with the named reviewer on these sources. The warning stays off in
technical, consistent with the previously observed report load on historical
documents and the reach limits in [ADR 0058](../../../docs/adr/0058-default-rules-quiet-on-human-pages.md).

### Other decisions supported by fresh reports

`filler.nominal-support` found all five independently marked positives. Its
contextual sample is too small to qualify it and the ordinary pages had no
reports. `format.em-dash-frequency` retains the advisory decision from the
[dedicated confirmation](../2026-12-27-rule-qualification/README.md), where
6 of 15 judged reports were accepted. In this round two of three judged
reports covered parallel feature labels. All seven reports of
`syntax.uniform-register` were rejected, and one touched a selected clean
block. Formal register served a tutorial or a specification, or the document
already had functional changes in cadence. The rule remains advisory.

## Rule-by-rule record

The table gives the current profile behavior, the strict verdict counts in
the new study, and the disposition. `Y/N/U` is the count of accepted, rejected,
and uncertain reports. These include the separate enriched samples when the
rule participated in one. Each rule has an individual rationale in
[decisions.json](decisions.json) and separate profile measurements and intervals
in [summary.json](summary.json). The advisory disposition keeps an experimental
editorial signal with the listed severity. A `forbid` setting is a direct
per-rule gate. Aggregate index gating uses its own profile policy.

| Rule | Technical | Strict | Strict Y/N/U | Disposition |
| --- | --- | --- | ---: | --- |
| `density.connective-overuse` | warning | warning | 0/0/0 | advisory |
| `filler.announced-importance` | warning | forbid | 0/0/0 | experimental |
| `filler.document-justification` | warning | warning | 0/0/0 | advisory |
| `filler.evaluative-closure` | warning | warning | 1/0/0 | advisory |
| `filler.instruction-scaffolding` | off | note | 1/0/0 | advisory |
| `filler.modern-world-opening` | warning | forbid | 0/0/0 | experimental |
| `filler.nominal-support` | warning | warning | 5/0/0 | advisory |
| `filler.numbered-section-framing` | warning | warning | 0/0/0 | advisory |
| `filler.unnamed-numerical-choice` | warning | warning | 0/0/0 | advisory |
| `filler.unspecified-update` | warning | warning | 0/0/0 | advisory |
| `filler.wordy-phrase` | off | warning | 36/1/5 | stable |
| `format.decorative-emoji` | off | warning | 0/2/4 | advisory |
| `format.em-dash-density` | off | warning | 0/1/0 | advisory |
| `format.em-dash-frequency` | warning | warning | 1/2/1 | advisory |
| `format.hidden-character` | warning | warning | 0/0/0 | advisory |
| `hype.modifier-cluster` | warning | warning | 0/0/0 | advisory |
| `hype.vague-praise` | off | note | 1/0/0 | advisory |
| `policy.banned-phrases` | forbid | forbid | 0/0/0 | configured policy |
| `repetition.adjacent-word` | off | note | 1/0/0 | advisory |
| `repetition.definition-echo` | warning | warning | 0/0/0 | advisory |
| `repetition.duplicate-list-item` | warning | warning | 0/0/0 | advisory |
| `repetition.exact-sentence` | warning | warning | 0/0/0 | advisory |
| `repetition.explanatory-restart` | warning | warning | 0/0/0 | advisory |
| `repetition.near-sentence` | warning | warning | 0/0/0 | advisory |
| `repetition.redundant-predicate` | warning | warning | 0/0/0 | advisory |
| `repetition.redundant-support` | warning | warning | 0/0/0 | advisory |
| `repetition.repeated-claim` | warning | warning | 0/0/0 | advisory |
| `scaffold.ai-self-reference` | forbid | forbid | 0/0/0 | experimental |
| `scaffold.chat-preamble` | forbid | forbid | 0/0/0 | experimental |
| `scaffold.dive-in` | warning | forbid | 0/0/0 | experimental |
| `scaffold.follow-up-offer` | warning | forbid | 0/0/0 | experimental |
| `syntax.closing-denial-density` | warning | warning | 0/2/0 | advisory |
| `syntax.long-sentence` | off | note | 2/0/1 | advisory |
| `syntax.not-only-density` | warning | warning | 0/0/0 | advisory |
| `syntax.repeated-reframing` | note | note | 0/0/0 | advisory |
| `syntax.slogan-contrast` | warning | warning | 0/0/0 | advisory |
| `syntax.uniform-register` | warning | warning | 0/7/0 | advisory |

## Verify and replay

Run `make check-builtin-rule-dispositions` to validate the evidence and
acceptance thresholds. The offline check recomputes
precision, localization, and clean-block counts from the frozen files. Its
negative tests exercise a missing rule decision, unsupported promotions, and
changed reference bytes.

Build the CLI at the pinned revision with Go 1.26.0. Set the build commit with
`-ldflags '-X github.com/stokaro/unswell.BuildCommit=c35f2999b05127854bfaa797e70a478ce6016ff0'`.
Download each pinned source in `sources.json` as `<id>.md` in a directory with
no project configuration. Run `python3 replay.py --cli /path/to/unswell
--sources /path/to/sources` from this directory. The replay verifies the source
hashes, source locations, findings, and completion in both profiles. The
[independent references](reference.json), [clean blocks](clean-blocks.json),
and [finding review](finding-review.json) contain source coordinates and the
editorial reasons. [Engine measurements](findings.json) retain the original
UTF-8 offsets for every reported location used by the study.
