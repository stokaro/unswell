# Implementation and acceptance roadmap

The September 7, 2026 technical specification defines five stages. Stages 0 and 1
were the original alpha scope. The current engine also implements stage 2
integrations and much of stage 3's tooling; implementation does not establish a
qualified model. The [acceptance audit](acceptance.md) separates merged features,
published release evidence, ongoing work, and deferred requirements.

[ADR 0037](adr/0037-diagnostics-not-authorship.md) defines the current release
path: explainable diagnostics on technical prose.
[ADR 0041](adr/0041-assistant-review-acceptance.md) accepts assistant review for
diagnostic development and rule acceptance. Independent human review is not a
prerequisite. Calibrated probabilities, origin analysis and detector comparisons
retain their separate criteria below and remain outside the mandatory path.

## Issue queue

The table preserves the original issue sequence. An issue is complete only after its acceptance
evidence passes on the merged commit. Diagnostic quality requires actual source
examples and recorded judgments; implementation alone cannot supply those judgments.

Research followed two branches from September 10, 2026.
[#154](https://github.com/stokaro/unswell/issues/154) is complete: its
[acceptance record](acceptance.md#research-stages-of-154) reports all five stages,
including the later version 3 complete-document experiment and its negative
findings. It measured LLM-associated patterns without human labels under
[ADR 0036](adr/0036-llm-pattern-evidence.md). The mirrored experiments
[#176](https://github.com/stokaro/unswell/issues/176),
[#177](https://github.com/stokaro/unswell/issues/177), and
[#178](https://github.com/stokaro/unswell/issues/178) asked classification
questions on that evidence base and closed with negative results;
[#179](https://github.com/stokaro/unswell/issues/179), the origin fit, left
the mandatory path under [ADR 0037](adr/0037-diagnostics-not-authorship.md).
The stage that follows is the one in the next section.

The human-validation branch is on hold indefinitely, by the maintainer's
decision of September 11, 2026. Its deferred model-research criteria remain in
[#22](https://github.com/stokaro/unswell/issues/22), the umbrella
[#59](https://github.com/stokaro/unswell/issues/59), the held-out
evaluation of #25, and the editorial comparisons of #50, #51, #52, and #58.
The September 17 decision in ADR 0041 removes #26 from that human-review hold:
assistant judgments accepted by the maintainer can support diagnostic rule
qualification. Model-research engineering is recorded separately from the missing
data and calibration. Without a qualified pack the product reports revision
probability as unavailable with a reason and
enables no probability gate. Cohort measurements from the completed pattern branch
never count toward those criteria.

[ADR 0046](adr/0046-assistant-panel-corpus.md) adds a separate path for contextual
diagnostics. Two assistants from different model families annotate a corpus of at
least 5,000 units, split by repository. A local model fitted on it ships as an
advisory rule family at 85% precision on the final test, confirmed by a
third-assistant audit with placebo items. The 123-event screen of
[#349](https://github.com/stokaro/unswell/issues/349) is retired as a gate and kept
as a regression replay. This path produces no probability and leaves #22 and #25
on hold.

[ADR 0047](adr/0047-qualified-defaults-and-assistant-review.md) closes the fitted
model of that path with a negative result on real pages. It qualifies rule defaults
and phrase lists by review of findings, which is the evidence #26 asks for, and it
adds review by the calling assistant through the MCP server. The
[qualification record](research/rule-qualification.md) reports the measurements.
[ADR 0048](adr/0048-severity-follows-review.md) sets default severity from that
evidence: a warning needs 85% acceptance by both reviewers on real pages.
[ADR 0049](adr/0049-defaults-follow-reviewed-forms.md) reads the reviews inside a
rule: a rule, a matcher form, or a length band that reviewers reject leaves the
default. [ADR 0050](adr/0050-listed-phrases-leave-on-strong-evidence.md) lets a
listed phrase leave only on strong evidence.
[ADR 0051](adr/0051-review-command.md) adds `unswell review`, which gives the
review in context to a person at a terminal and to a CI job: a model the user
names reads the document, and the command binds its flags to source bytes. On
generated documents it reaches 45.3% of the marked items after confirmation by
a second model, where the default rules reach 7.3%. Open after it: SARIF output
for review findings, documents above the size limit, and a configuration
section that names the model.
[ADR 0052](adr/0052-claims-follow-human-references.md) limits the claims to
what was measured against people: the default rules do not separate sentences
that maintainers reworded from the others (4.0% against 4.2%), the review
separates them a little (18.8% against 11.6%), editors do not agree with each
other on which places to change, and the models tried as judges did not share
professional writers' preferences.
[ADR 0053](adr/0053-trim-admitted-by-model-consensus.md) accepts a weighted
consensus of models as the judge of revisions and admits `unswell trim`: a
model proposes sentences with words removed, and a deterministic check keeps
the proposals that only delete.
[ADR 0054](adr/0054-trim-measured-against-editors.md) measures the command
against human editors: on answers of chat models that experts edited it removes words
the expert also changed, more often than chance, and brings the text nearer
to the expert's version than random removal does; on fiction and on documentation written by people its rule
is not met. Open after it: a second model that confirms each trim, free
revision under the same measure, trims for sentences with inline code, a human
reference of documentation that models wrote and people edited, and the
open-source linters that were registered as a comparison and not run.

[ADR 0059](adr/0059-page-index-and-fix.md) adds a page index of AI-sounding
documentation to `unswell check` and the command `unswell fix`, which removes
the marks of the index that have a mechanical replacement. Open after it:
people as judges of the fix, a check of the grammar of the fixed text, the
dashes between two clauses that the command does not recognize and joins with
a comma, the index for formats other than Markdown, and marks below the
surface of a page, where most of a cleaning edit happens.

[ADR 0060](adr/0060-rhythm-reading.md) gives the index a second reading, the
rhythm of the sentences, for a page that a model wrote under a style guide.
Open after it: people as judges, genres other than blog posts, and a remedy
that a reviser of any model can follow without making the page read more like
a model's.

[ADR 0061](adr/0061-blind-check-of-a-revision.md) adds `unswell compare`, a
blind check of one revision, and records that a revision by the report lowers
the index and does not make a post read as a person's. Open after it: a
remedy after which a post is not told from human text, which no report or
rewrite that was tried gives; a comparison that reads more than the opening
of a page; and people as judges.

[ADR 0062](adr/0062-sentences-of-a-revision.md) makes `unswell compare`
compare the sentences of a page with its revision without a model, after the
search for statements had missed a removed sentence and a removed "not"
([#584](https://github.com/stokaro/unswell/issues/584)).

[ADR 0063](adr/0063-every-changed-sentence.md) turns that rule around: a
sentence is kept only when it stands in the revision word for word, and every
other sentence goes to the judge
([#594](https://github.com/stokaro/unswell/issues/594)).

[ADR 0064](adr/0064-words-left-out-of-a-sentence.md) answers what that
measurement left open ([#596](https://github.com/stokaro/unswell/issues/596)):
the command names the words that a revision leaves out of a sentence, it does
not take a quote of the remains, and it no longer shows the judge a sentence
that the revision kept. Open after it: how many ordinary revisions one
sentence rejects, and whether "nothing is lost" should be a verdict apart
from "reads less like a model's text"; a sentence that a revision cuts and
also rewords; words that a revision puts in around a kept sentence; what a
page says across several sentences, such as the order of steps; a language
other than English; and people as judges.

[ADR 0065](adr/0065-habits-of-a-page.md) adds two rules for habits of a page
that no rule counted: paragraphs that end on a denial, and one formal register
from the first line to the last
([#603](https://github.com/stokaro/unswell/issues/603)). Pilots on the fitting
half then showed that a page revised until both are quiet is still told from
human posts, as is one revised in four rounds by a judge's own remarks
([record](../research/reviews/2026-11-17-revision-pilots/README.md)). Open
after it: whether paragraphs that a person wrote change what a blind judge
names; reference pages and specifications; and a language other than English.
The first rule has since got a fourth form, for a denial whose negation
stands late in its clause
([#607](https://github.com/stokaro/unswell/issues/607)).

[ADR 0066](adr/0066-two-results-of-compare.md) makes `unswell compare` say
apart whether nothing is lost and whether the revision reads less like a
model's text, and lets a caller require the first alone
([#605](https://github.com/stokaro/unswell/issues/605)). Open after it: a
blind comparison that gives the same answer on the next run, and whether a
revision that loses nothing is worth publishing.

[ADR 0067](adr/0067-page-index-for-mdx.md) gives an MDX page the AI-sounding
index of its prose, with the weights of Markdown pages, and lets `unswell fix`
change it ([#631](https://github.com/stokaro/unswell/issues/631)). Open after
it: a reference of MDX pages before and after a cleanup.

[ADR 0068](adr/0068-wording-reading.md) adds a third reading of the page index, the
wording, from a small network inside the binary. Open after it: pages that a model
only edited, a reading that names the sentences it hears, and human pages from
outside PyPI that no measurement has read.

[ADR 0069](adr/0069-text-as-a-reader-sees-it.md) makes the rules read a page as a
reader sees it, and `format.hidden-character` names a character that hides in a word
([#675](https://github.com/stokaro/unswell/issues/675)). Open after it: arrows other
than the two that the index counts, a spaced en dash in place of an em dash, and
look-alike letters outside Cyrillic, Greek, and the fullwidth forms.

During alpha implementation, race detection, active fuzzing, and coverage are deferred.
Their tests and commands remain available. #123 is on hold and may start only on
an explicit maintainer request, after the other implementation tasks have a
recorded disposition. It restores these CI checks and fixes discovered issues.
An earlier audit must keep this final validation outstanding.
Alpha API compatibility with previous releases is not required; current schemas,
consumer tests, and the public package ledger remain maintained.

| Issue | Work |
| --- | --- |
| [#5](https://github.com/stokaro/unswell/issues/5) | Alpha: enforce Bash syntax, ShellCheck and shfmt in CI |
| [#6](https://github.com/stokaro/unswell/issues/6) | Alpha: parse source languages and Markdown with gotreesitter |
| [#7](https://github.com/stokaro/unswell/issues/7) | Alpha: select prose contexts globally and per language with reasoned exceptions |
| [#8](https://github.com/stokaro/unswell/issues/8) | Alpha: document the AI-style reduction motivation and workflows |
| [#32](https://github.com/stokaro/unswell/issues/32) | MCP: expose offline self-checking through the shared engine |
| [#33](https://github.com/stokaro/unswell/issues/33) | MCP: prove agent self-checking and repository dogfooding |
| [#34](https://github.com/stokaro/unswell/issues/34) | Containers: publish a standalone Unswell CLI image |
| [#35](https://github.com/stokaro/unswell/issues/35) | Containers: publish a separate Unswell MCP image |
| [#46](https://github.com/stokaro/unswell/issues/46) | Containers: automate verified Docker Hub mirrors |
| [#36](https://github.com/stokaro/unswell/issues/36) | MCP Registry: publish and verify the Unswell server |
| [#37](https://github.com/stokaro/unswell/issues/37) | Distribution: publish and verify a dedicated Homebrew tap |
| [#38](https://github.com/stokaro/unswell/issues/38) | Distribution: publish and verify the Unswell GitHub Action |
| [#66](https://github.com/stokaro/unswell/issues/66) | Distribution: verify automatic release update PRs, checked merges, and Action publication |
| [#48](https://github.com/stokaro/unswell/issues/48) | Release: distinguish the project license from bundled notices in SBOM metadata |
| [#9](https://github.com/stokaro/unswell/issues/9) | Alpha: verify and publish the first prerelease |
| [#10](https://github.com/stokaro/unswell/issues/10) | Stage 2: add the bounded custom rule DSL |
| [#11](https://github.com/stokaro/unswell/issues/11) | Stage 2: add local inheritance, file overrides and terminology |
| [#12](https://github.com/stokaro/unswell/issues/12) | Stage 2: add reasoned structural suppressions |
| [#13](https://github.com/stokaro/unswell/issues/13) | Stage 2: add explicit baseline debt management |
| [#14](https://github.com/stokaro/unswell/issues/14) | Stage 2: analyze committed changes with full paragraph context |
| [#15](https://github.com/stokaro/unswell/issues/15) | Stage 2: enforce trusted base policy in change checks |
| [#16](https://github.com/stokaro/unswell/issues/16) | Stage 2: add a public go/analysis adapter |
| [#17](https://github.com/stokaro/unswell/issues/17) | Stage 2: expand filler, hype and rhetorical signals |
| [#18](https://github.com/stokaro/unswell/issues/18) | Stage 2: expand repetition beyond sentences |
| [#19](https://github.com/stokaro/unswell/issues/19) | Stage 2: add surface syntax and readability signals |
| [#20](https://github.com/stokaro/unswell/issues/20) | NLP: evaluate a real dependency backend and capability contract |
| [#21](https://github.com/stokaro/unswell/issues/21) | Stage 3: define the editorial annotation and data protocol |
| [#55](https://github.com/stokaro/unswell/issues/55) | Research: fix targets, methodology, and a versioned method registry |
| [#56](https://github.com/stokaro/unswell/issues/56) | Research: share versioned features across rules, training, and inference |
| [#22](https://github.com/stokaro/unswell/issues/22) | Stage 3: collect and validate the human-labeled corpus (on hold; see #154) |
| [#57](https://github.com/stokaro/unswell/issues/57) | Research: execute reproducible comparisons with grouped evaluation |
| [#50](https://github.com/stokaro/unswell/issues/50) | Research: compare lexical and stylometric quality baselines |
| [#23](https://github.com/stokaro/unswell/issues/23) | Stage 3: implement reproducible Go training and calibration |
| [#24](https://github.com/stokaro/unswell/issues/24) | Stage 3: add probability applicability and calibrated gating |
| [#25](https://github.com/stokaro/unswell/issues/25) | Stage 3: publish held-out probability evaluation |
| [#51](https://github.com/stokaro/unswell/issues/51) | Research: evaluate an offline pure-Go LLMDet port |
| [#52](https://github.com/stokaro/unswell/issues/52) | Research: test compression similarity as an optional feature |
| [#53](https://github.com/stokaro/unswell/issues/53) | Research: define optional model-based detector comparisons |
| [#26](https://github.com/stokaro/unswell/issues/26) | Stage 4: qualify stable rules against a real corpus |
| [#27](https://github.com/stokaro/unswell/issues/27) | Stage 4: meet coverage and failure-path acceptance |
| [#28](https://github.com/stokaro/unswell/issues/28) | Stage 4: establish reproducible performance and resource limits |
| [#29](https://github.com/stokaro/unswell/issues/29) | Stage 4: verify SARIF consumers and reproducible release artifacts |
| [#30](https://github.com/stokaro/unswell/issues/30) | Stage 4: close the product documentation and acceptance audit |
| [#154](https://github.com/stokaro/unswell/issues/154) | Research: collect empirical evidence for LLM-associated patterns in technical English (complete, stages A–E) |
| [#123](https://github.com/stokaro/unswell/issues/123) | Final task: restore race detection, active fuzzing, and coverage; fix findings and record acceptance evidence |

## Next stage: diagnostics on real texts

The [whole-page audit](../research/reviews/2026-09-17-full-page-recall/README.md)
was merged in #298. Its measured misses and false alarms drive the next work:
[#299](https://github.com/stokaro/unswell/issues/299) for contextual framing and
certainty, and [#300](https://github.com/stokaro/unswell/issues/300) for repetition
scope and short duplicates. Both require before/after evidence and separately
frozen confirmation pages. The same assistant may review those pages.
[#26](https://github.com/stokaro/unswell/issues/26) records per-rule acceptance;
it no longer waits for independent human reviewers.

The maintainer restated the goal on September 11, 2026, and
[ADR 0037](adr/0037-diagnostics-not-authorship.md) records the audit
against it. Unswell finds concrete constructions and explains the edit; it
does not establish authorship. This stage improves named diagnostics on
texts the project already has. Report measurements against the stated reviewer
and sample under ADR 0041.

| Item | Deliverable | Acceptance |
| --- | --- | --- |
| Regression fixtures per rule | A match, a near miss from ordinary technical prose, and a rewritten text that must not fire, for every catalog rule | The fixtures run in ordinary CI on frozen inputs |
| Role stratum | Prevalence by role inside the pattern tables | The tables of the acquisition runs carry it |
| Frequency command | Word n-grams, sentence openers, and part-of-speech templates counted per cohort and role, with rates per 1,000 words and cohort ratios | The command runs on the committed candidates and its output is recorded |
| Review on real texts | Every catalog rule on the 800 controlled responses and the repository's own documentation; per rule, the findings a reader judged justified under the rule's statement and the ones not, with examples | The review record exists |
| Sources beyond repositories | Documentation sets and specifications with a verifiable historical version and license under the corpus contract | At least one such source is acquired |

The human-labeled corpus, calibrated probability, the origin channel, and
the detector comparisons stay on hold with their records. None of them is
on the path to a release unless a concrete diagnostic needs it and that
need is written down.

## Alpha acceptance: stages 0 and 1

| Requirement | Evidence required before release |
| --- | --- |
| Public repository and project setup | Public GitHub state; license, contribution and security guidance; protected main; pinned CI and tools |
| Standalone public Go API | External consumer module analyzes bytes, registers a custom rule, writes JSON, and passes CI |
| Pure Go offline runtime | Native tests and `CGO_ENABLED=0` release builds; dependency and model notices |
| Source mapping | Exact UTF-8 spans for Markdown, GFM, comments and string literals, CRLF, BOM, Unicode, entities, escapes, and emphasis |
| NLP baseline | Tokens, sentences, Penn Treebank POS, tested NP/VP/PP chunks; capability failures; backend comparison ADR |
| Required 16-rule catalog | Executable positive, negative, boundary and technical-prose examples; no unsupported quality claims |
| Index and local gate | Fixed-point trace, correlated-evidence and group caps, nondilution, threshold diagnostics, independent severity |
| Strict configuration | Unknown fields, rule IDs, parameters, duplicates, bad ranges and unavailable models fail before analysis |
| CLI | Files, directories, stdin, explicit formats, configuration inspection, rules, doctor, explain, saved-report transformation |
| Reports | Text, JSON, SARIF 2.1.0, standalone HTML and Markdown from one result; schema, escaping and write-error tests |
| Operational behavior | Empty input, cancellation, engine resource exhaustion and failed output cannot pass; a rule's own exhausted budget is a recorded abstention; input files remain unchanged |
| Determinism and ownership | Reordered inputs, worker counts and concurrent calls return equivalent results without shared result buffers |
| Project quality | Strict lint, qtlint, nolintguard, architecture/API/module gates and their negative tests; reproducible `make check` |
| Native platforms and release | Linux/macOS/Windows test results, minimum Go compiler without auto-upgrade, release binaries, checksums and SBOM |
| Dogfooding | The built CLI checks owned Markdown, Go code and Bash scripts with the committed strict policy; CI retains reports and proves a negative case fails |

The [alpha distribution evidence](alpha-distribution-evidence.md) records the
published alpha.3 and its verified installation paths. #66 closed after the
release automatically created update PRs, maintainers reviewed and merged them,
and the Action tag was published after checks. Repeated requests made no change.
Later changes on main do not alter the published alpha or verify the next release.

Acceptance is unproven until the listed evidence exists for the released commit.
Passing a subset of local unit tests does not establish release readiness. The
[acceptance audit](acceptance.md) records the current state of every requirement
on this page and links the evidence for each one.

## Stage 2: context and integration policy

- Extend and tune contextual signals using a documented evaluation corpus.
- Add the bounded custom rule DSL: phrase, RE2, token/POS sequences, gaps,
  positions, counters, density, Boolean combinations, exceptions and shared features.
- Add local inheritance, ordered file overrides, dictionary terms and explicit term exemptions.
- Add reasoned next-sentence, next-block and paired-region suppressions, rejecting
  unknown IDs, missing targets, missing reasons and unused directives.
- Add explicit baseline create/update/check with stable structural fingerprints.
  Preserve raw findings and scores when accepting existing debt.
- Add committed changed-unit analysis from merge-base to HEAD, clean-source
  verification, whole-paragraph rescanning and document context for repetition.
- Add trusted base-policy comparison and policy-change handling. Document the CI
  trust boundary when a pull request can modify its own checker or workflow.
- Add a compile-tested `go/analysis` adapter with `analysistest`.

## Stage 3: calibrated revision probability

The engineering contracts below are implemented. Human data collection,
qualification, and probability acceptance remain deferred under ADR 0037 and
[#59](https://github.com/stokaro/unswell/issues/59). They become release requirements
only if a later product decision brings them back into scope.

The [published annotation protocol](editorial-annotation.md) and its
[research tools](../research/annotation/README.md) support collection and review.
Real human annotation, the corpus minimums, and final held-out evidence remain
acceptance requirements; the tutorial fixtures do not satisfy them.

The [corpus preparation tool](../research/annotation/corpus/README.md) supplies
source manifests, grouped partition plans, original ranges, and re-extraction
verification for #22. Its 378 Ptah candidates remain unlabeled and entirely in
development. The human-labeled corpus and final-test acceptance remain open.
#22 is on hold until annotation resources exist. The completed
[pattern branch](research.md) reuses the same planner and candidates to count
patterns by cohort. Those counts are not labels and satisfy none of the
requirements below.

- Publish an editorial annotation rubric, data provenance and licenses.
- Collect at least 5,000 labeled sentence/paragraph units, including good
  AI-assisted and poor human-written prose, with at least two annotators.
- Reserve at least 1,000 held-out units. Split by document, repository and template
  family; keep related rewrites together and separate training, development,
  calibration and final evaluation.
- Implement reproducible Go training, regularized logistic inference and separate
  calibration. Record feature contracts, model/NLP hashes, seeds and split manifests.
- Publish precision/recall, clean-block false positives, Brier comparison,
  reliability plots and uncertainty. Target ECE at most 0.05 on a declared protocol.
- Return null with an applicability reason for missing, incompatible, short or
  unsupported-domain cases. Add probability gating only with a compatible model.

These requirements cannot be replaced by a sigmoid applied to the heuristic index.
The [research plan](research.md) defines baseline comparisons, feature ablations,
and optional detector experiments. Quality and provenance labels stay independent.
Provenance research does not determine the initial CI gate, and none of these
experiments is reported as a completed benchmark.

## Stage 4: release validation and deferred qualification

- Record the disposition of the original specification's 13 final criteria.
  Validate diagnostics, interfaces, distribution, and resources on the current
  release path; preserve deferred stage 3 requirements without claiming completion.
- Apply #26 to assistant-reviewed evidence accepted by the maintainer under
  ADR 0041: at least 15 positive and 15 negative examples per rule and
  contextual corpus evidence, including separate confirmation pages. Target 98%
  precision for hard defaults and 85% for soft defaults,
  with sample sizes and uncertainty; measure clean-block false positives separately.
- Meet the stated coverage goals: 90% for engine/rules/scoring/config/source mapping
  and 85% overall, without hiding difficult packages.
- Publish repeatable performance measurements against the proposed 100,000 words
  in 10 seconds and 512 MiB target on a specified 2-vCPU Linux host. The harness
  and alpha.3 measurements are in [scan cost](performance.md). Synthetic and pytest
  scans complete above 100,000 words; FastAPI and date-fns are incomplete on that
  release. #219 requires complete reruns after the parser repairs. Native repair
  tests cannot replace published-release measurements.
- Verify SARIF import in a real consumer, release reproducibility, current API consumers,
  all report/input formats and platform behavior. Release binaries already
  reproduce byte for byte across hosts with a pinned compiler; see
  [reproducible builds](reproducible-builds.md).
- Complete the full documentation set, model/data notices and release inventory.
- Finally, after an explicit maintainer request starts #123, restore race
  detection, active fuzzing, and coverage in CI, fix findings, and retain passing
  evidence for the merged commit.

Additional filler/hype signals and repeated rhetorical patterns are available as
[opt-in experiments](editorial-patterns.md); their corpus qualification remains open.
[Repetition experiments](repetition-signals.md) cover n-grams, templates, paragraph
overlap, and heading/summary echoes, with the same qualification requirement.
[Surface experiments](surface-signals.md) cover nominalization, noun stacks,
passive candidates, parenthetical load, readability, and formatting. These are
unqualified candidates; they remain disabled in builtin profiles.
The [dependency evaluation](../research/dependencies/README.md) records GoSpacy
reference parity, component terms, and adapter limitations. The engine now validates
requested trees and label schemes; the builtin provider remains surface-only.
Dependency-based passive, long-subject and nested-clause rules require a real
dependency backend. They must never silently fall back to surface approximations.
