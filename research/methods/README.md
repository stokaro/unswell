# Method registry

This directory implements the design record for
[#55](https://github.com/stokaro/unswell/issues/55), under
[#59](https://github.com/stokaro/unswell/issues/59). It contains source review and
a fixed [comparison protocol](protocol-v1.md), with links to subsequent evidence.
The [ADR](../../docs/adr/0015-research-methodology.md) defines the product boundary.
The [November 2026 non-LLM methods review](non-llm-text-methods-2026.md)
compares origin and editorial methodologies. Its separately frozen richness
screen measured exposed origin features, without qualifying an origin detector
or an editorial rule. The [#434 external-control pass](audits/2026-11-07-external-controls/README.md)
records current-engine behavior before selecting any new source-local operator.
The [five-feature origin transfer screen](../origin/runs/2026-11-08-interpretable-ensemble/README.md)
improved a source-disjoint ARB contrast but failed its fixed low-false-positive
transfer to academic human controls; it changes no product rule.

The pattern branch of the research has its own protocol in
[`llm-patterns-v2.md`](llm-patterns-v2.md) and its evidence release beside it:
a [data card](data-card-v1.md) for the corpus and a
[report](../report-v1.md) for the results, including the nulls.
The [version 3 protocol](llm-patterns-v3.md) and
[complete-document study](../generation/studies/long-prose-v3/README.md) add a fresh
20-repository comparison, saved model outputs, contextual measurements, and an
offline replay. The prior studies retain their original data and conclusions.

[`registry-v1.json`](registry-v1.json) uses format `unswell-method-registry-v1`.
Revision 5 records the pinned Harper guard methodology and the bounded #434
current-engine control pass. It does not record an upstream Harper execution.
Its `revision` increases when an observation or decision changes; a shape or
meaning change needs a new format version. Each entry identifies its publication,
unit, computation, code revision, components, limits, decision, and follow-up.
Unknown component terms, resource hashes, and measured costs remain null with a
reason. A repository license is not permission for its models or source datasets.

[`reviewed-resources-v1.json`](reviewed-resources-v1.json) contains measured SHA-256
digests and byte sizes of the small upstream files read on September 8-9, 2026.
Each URL includes the reviewed Git commit. These are source-review identities,
not hashes of downloaded model packs or datasets. No upstream code, weights,
tables, or corpus data is bundled in this directory. The original September 8
review did not execute upstream code. The later
[LLMDet component experiment](../llmdet/README.md) runs its pinned proxy function
and classifier on authored numerical controls; it does not reproduce text detection.
Downloading and hashing a README is not reproduction of its scientific results.

For each method, track these evidence fields independently:

| Field | Evidence needed for `complete` |
| --- | --- |
| `reviewed` | Named sources and a bounded account of what was inspected |
| `reproduced` | Pinned original implementation/resources, executable run, saved outputs, and measured costs |
| `ported` | Limited supported pack, Go/reference token and numeric parity, declared tolerances, and failure cases |
| `qualified` | Human-labeled evaluation on the declared product scope meeting the locked protocol |

Other states are `not_run`, `not_applicable`, and `blocked`, each with a reason.
An upstream publication's evaluation cannot populate Unswell's `reproduced` or
`qualified` evidence. A benchmark dataset has no Go-port requirement, but its
evaluation and resource review still need evidence. A new revision can revoke
compatibility without erasing the older evidence record.

The separate [editorial-reference record](../reviews/2026-09-30-editorial-references/README.md)
reproduces the published LENS-SALSA and MiniCheck inference examples and executes
fixed technical controls. Both screens fail. Their pretrained weights assess
edit quality or grounding; those outputs do not qualify a probability of needing
revision and do not change the origin-method decisions below.

The [Prometheus 2 necessity screen](../reviews/2026-09-30-prometheus-necessity/README.md)
tests a separate rubric-specific judge on 35 constructed technical controls.
The pinned BF16 model runs locally on MLX and fails the fixed admission criteria.
No full-page development inference follows. This records a tested local
configuration, not numerical parity with the authors' backend or reproduction
of their publication's evaluation. Newer M-Prometheus models were reviewed
separately and were not executed in this screen.

Decisions are `adopt`, `experimental`, `defer`, or `reject`, always with an explicit
scope. Adopting a feature hypothesis or benchmark design does not adopt a trained
detector or authorize data redistribution. The current decisions are:

| Method | Decision and scope | Next evidence |
| --- | --- | --- |
| StyloAI / stylometry | Adopt compact feature comparison; defer upstream reproduction | #50 and #56; locate an authoritative code/model release |
| LLMDet | Experimental numerical component parity | #51; resolve pack terms, reproduce tokenization and tables, then measure prose coverage |
| Fast-DetectGPT | Experimental reference only | #53/#57; isolated fixed-budget model run |
| Binoculars | Defer optional reference execution | #53; justify the two-model budget and tokenizer/model terms |
| DivEye | Defer code use and execution | #53; resolve component terms and the model dependency |
| ZipPy / compression | Experimental shared Go measurements; no upstream reproduction | #52; build independent reference groups and measure added value |
| RAID | Adopt robustness dimensions; defer dataset execution | #57; review source-data permissions and pin a permitted subset |
| DetectRL-X | Adopt editing scenarios; defer dataset/code use | #57; resolve conflicting stated usage terms and pin resources |
| Harper context guards | Defer new rule; use pinned counterexamples | #434; current Unswell passed the initial repetition controls, so map any future gap to #349 before implementation |

The [DetectRL-X README](https://github.com/ATH-MaaS/Marco-LLM/blob/f291775fc1f78d00e52ebbf390d5a1445e05f0af/DetectRL-X/README.md#-license)
names Apache 2.0 and also restricts use to noncommercial academic research.
Record that unresolved conflict before importing any data. The
[DivEye license](https://github.com/IBM/diveye/blob/ee7d53abfb56ea4dc4cac2cb24e17beec0146e5e/LICENSE)
is CC BY-NC-SA 4.0; its code is not a permissive runtime dependency.

The [pattern protocol](llm-patterns-v1.md) is a second protocol under
[ADR 0036](../../docs/adr/0036-llm-pattern-evidence.md) for
[#154](https://github.com/stokaro/unswell/issues/154). It counts constructions
by cohort without human labels and follows the same source-review discipline.
Its [sources record](llm-patterns-sources-v1.json) pins the six studies it
reviewed, and its [prompts](prompts/README.md) hold the verbatim pilot
conditions. The table above does not change: that protocol adopts the RAID
and DetectRL-X design dimensions already listed and reuses no dataset.

[`rule-classes-v1.json`](rule-classes-v1.json) is the input of that protocol's
experiment E1. It gives every rule of the pinned catalog one class before any
cohort is measured: `general_style`, `explicit_prohibition`, or
`llm_associated_candidate`. Each entry names the roles whose counts enter a
prevalence table. A candidate with a published hypothesis names the
sources-record entry behind it. A candidate is a hypothesis, never a result. The corpus
package loads the file with `corpus.LoadRuleClasses` and checks that it covers
the builtin catalog exactly, so a new rule cannot enter E1 unclassified. A
class change is a protocol amendment.

To extend the registry, inspect pinned primary sources, record separate terms for
code, tokenizers, weights/classifiers, tables, and data, and add hashes only for
bytes actually obtained. Preserve prior run references when updating decisions.
Use `not_run` for an experiment that has not happened, even when a paper supplies
favorable numbers. #57 will add executable comparisons; this directory does not
provide a benchmark runner or change public configuration/report schemas.

### Current catalog classes

[`rule-classes-v1-r5.json`](rule-classes-v1-r5.json) covers the 47-rule catalog.
Revision 3 added the two advisory construction rules from #294 as general style signals.
Revision 4 adds four local editorial constructions from the Ptah development review.
Revision 5 adds the unscoped-assurance construction from #299 as general style.
Their recognition was developed on declared probes; no cohort association or
editorial precision is claimed. These files retain the older catalog measurements.
`rule-classes-v1.json` remains the unchanged 40-rule snapshot referenced by frozen
research runs. Existing classifications and archived measurements are unchanged.

[`rule-classes-v1-r6.json`](rule-classes-v1-r6.json) covers the 48-rule catalog,
adding complete duplicate list items as general style. It retains all revision 5
classes; the earlier manifests and their measurements remain frozen.

Revision 7, [`rule-classes-v1-r7.json`](rule-classes-v1-r7.json), covers the
51-rule catalog. Adjacent word duplication, repeated assertions and explanatory
restarts are general style signals. Command tests at that revision used it;
previous manifests and their results stay frozen.

Revision 8, [`rule-classes-v1-r8.json`](rule-classes-v1-r8.json), covers the
53-rule catalog. Instruction scaffolding and redundant predicates are general
style signals. Command tests at that revision used it. Earlier classes and
measurements stay frozen; these additions make no claim about authorship.

Revision 9, [`rule-classes-v1-r9.json`](rule-classes-v1-r9.json), covers the
55-rule catalog. Nominal support and repeated grammatical support are general
style signals. Command tests at that revision used it. Its entries preserve all
previous classifications; the editorial study does not qualify an origin signal.

Revision 10, [`rule-classes-v1-r10.json`](rule-classes-v1-r10.json), covers the
56-rule catalog. Count-centered introductions paired with generic count headings
are general style signals. Command tests at that revision used it; earlier classes
and measured results stay unchanged. No authorship association is asserted.

Revision 11, [`rule-classes-v1-r11.json`](rule-classes-v1-r11.json), covers the
57-rule catalog. Unnamed numerical choice openings are general style signals.
Previous classes and measured results remain frozen; the rule establishes no
authorship association or broad recall.

Revision 12, [`rule-classes-v1-r12.json`](rule-classes-v1-r12.json), covers the
58-rule catalog. Standalone unspecified update announcements are general
style signals. Earlier classifications and measurements remain frozen; this
rule establishes no authorship association or broad recall.

Revision 13, [`rule-classes-v1-r13.json`](rule-classes-v1-r13.json), covers the
60-rule catalog. Emoji in headings and list items and the em dash
count of a whole document are general style signals. Both were tested on files
before and after commits that say they remove AI-sounding wording
([ADR 0056](../../docs/adr/0056-rules-tested-on-de-slop-commits.md)). What
revisions 1 to 12 classified and measured is unchanged, and the two rules
establish no authorship association.

Revision 14, [`rule-classes-v1-r14.json`](rule-classes-v1-r14.json), covers the
62-rule catalog. Paragraphs that end on a denial and a page that never
leaves one formal register are general style signals. Both were measured on
posts of a product blog, on texts that two models wrote, and on pages that
people wrote ([record](../reviews/2026-11-17-page-habits/README.md)). The
revisions before it stay as they are, and neither rule says who wrote a page.

Revision 15, [`rule-classes-v1-r15.json`](rule-classes-v1-r15.json), covers the
current 63-rule catalog. A character that a reader cannot see, or cannot tell
from a Latin letter, is a general style signal: it comes with pasted text,
whoever wrote it. Pages that people wrote and pages before and after a cleanup
commit were counted
([record](../reviews/2026-12-26-hidden-characters/README.md)). Current command
tests use revision 15, and the earlier revisions stay as they are.
