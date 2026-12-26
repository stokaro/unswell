# Public API policy

All public packages are experimental during `v0.1.0-alpha.*`. An alpha suffix does
not excuse unannounced incompatible changes: compare API changes against the
preceding release and document intentional differences. Pin the exact release.

| Import path | Purpose | Stability |
| --- | --- | --- |
| `github.com/stokaro/unswell` | Engine, options and versioned results | alpha |
| `github.com/stokaro/unswell/baseline` | In-memory debt artifacts, fingerprints, and comparison | alpha |
| `github.com/stokaro/unswell/document` | Sources, byte spans and neutral document model | alpha |
| `github.com/stokaro/unswell/rule` | Rule contract, typed parameters and evidence | alpha |
| `github.com/stokaro/unswell/ruleset` | Bounded in-memory compilation of declarative rules | alpha |
| `github.com/stokaro/unswell/builtin` | Explicit builtin catalog factory | alpha |
| `github.com/stokaro/unswell/config` | Strict in-memory policy compiler | alpha |
| `github.com/stokaro/unswell/extract` | Source-preserving input extractors | alpha |
| `github.com/stokaro/unswell/feature` | Versioned prose measurements and repetition preprocessing | alpha |
| `github.com/stokaro/unswell/model` | Immutable numerical classifiers, separate calibration, and deterministic Go fitting | alpha |
| `github.com/stokaro/unswell/probability` | Explicit revision-probability packs, compatibility, and per-unit applicability | alpha |
| `github.com/stokaro/unswell/nlp` | Neutral providers, capabilities, and shared target preparation | alpha |
| `github.com/stokaro/unswell/nlp/english` | Default pure-Go English backend | alpha |
| `github.com/stokaro/unswell/report` | Writers and saved-result decoding | alpha |
| `github.com/stokaro/unswell/review` | Items, rubric, and prompts for review in context; binding of a reviewer's flags to source bytes; the trim prompt, check, and application; the prompts, the parsers, and the rule of the revision check, with its comparison of sentences that needs no model | alpha |
| `github.com/stokaro/unswell/goanalysis` | Go analysis adapter in a separate module | alpha |

Research records live in `github.com/stokaro/unswell/research`, a module without
Go packages. It keeps them out of the root module: the Go module proxy refuses a
source tree above 500 MB, and the records alone exceed that. `v0.1.0-alpha.5`
predates the boundary; it cannot be downloaded as a module.
`make check-module-size` holds the root module under 64 MB.

`make check-published-module` selects the newest published release (prereleases
included). Use `scripts/verify-published-module.sh --version TAG` to select one
explicitly. The script builds and tests the consumer module against the published
core module (using consumer sources from the same tag). The separate Go analysis
adapter is resolved from the local checkout. The script also names public
packages the working tree's consumer imports that the published module does not
contain, so a passing check
never implies that the current API shipped. The
[first recorded check](release/v0.1.0-alpha.1-module-check.json) resolved
`v0.1.0-alpha.1` with module sum `h1:ZA6hvY4AxndacjiwGGnN5hiFSjn5iKi6QultXJjuY50=`
and passed; it listed seven packages added since that release. The
[alpha.3 check](release/v0.1.0-alpha.3-module-check.json) resolved
`v0.1.0-alpha.3` with module sum `h1:6W13JkcUs6pieX/At4Bz+FXXh830u/ao8Z0QL1rC158=`
and passed with no package missing from the published module.

Packages under `internal/` are implementation details; `cmd/unswell` is an
executable, not an importable library. The tools module isolates build dependencies
from the runtime module and its minimum compiler. The consumer module is an
executable public-API contract test, not another supported library.
The `model` package supplies the shared numerical logistic objective, training
normalization, optimizer, and immutable inference; it takes ordered complete
numeric vectors. A sigmoid response is uncalibrated; the parameter snapshot does
not establish feature compatibility, corpus qualification, or a usable probability
gate. Existing engine results and `calibration.model: none` retain their contracts.
See [ADR 0020](adr/0020-logistic-numerical-core.md) and [model documentation](../model/README.md).
`Forest`, `NewForest`, and `FitForest` add the bounded nonlinear candidate in #50.
Snapshots contain complete preorder trees; inference returns owned paths and leaf
class fractions. `ForestOptions` records randomization and resource limits.
Forest responses are uncalibrated and are distinct from logistic linear scores.
See [ADR 0031](adr/0031-forest-numerical-core.md) and the [forest contract](../model/forest.md).
`FitOptions.Validate` exposes the same numerical option checks used by fitting,
so callers can reject invalid limits before preparing rows; it does not inspect data.
`Isotonic` and `FitIsotonic` add a separate monotonic calibration candidate over
frozen scores and binary labels. Snapshots contain ordered knots; inference
interpolates only inside their range. `ErrCalibrationRange` is a numerical
boundary, not a validated domain classifier. A fitted mapping does not establish
independent calibration data, acceptable held-out error, or editorial probability
qualification. See [ADR 0021](adr/0021-isotonic-calibration.md).
The separate `mcp/` module provides the `unswell-mcp` executable and its protocol
tests. It calls the public engine and keeps the MCP SDK out of the core module.
The `research/annotation` consumer module defines versioned research artifacts
and developer commands for annotation and corpus preparation. Its `corpus`
subpackage consumes public extraction/NLP contracts; it does not extend the
supported engine, CLI, MCP, or saved-report APIs. See
[ADR 0013](adr/0013-annotation-protocol.md) and [ADR 0014](adr/0014-corpus-acquisition.md).
`annotation.Round.Decisions` adds a separate research export with resolved labels,
unresolved reasons, original input identities, and detached target references.
It shares primary-response selection with agreement calculations; the existing
round schema and product reports retain their contracts. See
[ADR 0019](adr/0019-editorial-decision-export.md).
`annotation.Round.MatchTargets` and `corpus.Join` bind decisions to reproduced
corpus targets and measurements from the public engine. The separate
`unswell-corpus-feature-bindings-v1` artifact retains unqualified decisions,
source-group partitions, and complete prepared mappings; it does not change
product results or qualify training data. See
[ADR 0024](adr/0024-corpus-feature-bindings.md).
`corpus.MeasureFindings` and the `corpus measure` command run one pinned
policy over a reproduced corpus and attach each finding to the candidates that
contain its primary span. The `unswell-corpus-findings-v1` artifact records
counts per document and per unit under that policy's identity; it carries no
label and no rate. `corpus.MakeDatasetPlan`, `corpus.PinShards`, and the
`corpus dataset` commands assign whole components across shard manifests and
pin each shard with the global partition; `corpus.DetectDuplicates` and the
`corpus duplicates` command report near-duplicate sources for curation and
can add their cluster keys to a manifest. `corpus analyze` and the research
`patterns` package build the `unswell-pattern-tables-v1` E1 tables by
document or unit kind. Their intervals are a cluster bootstrap over
provenance components; they decide nothing. `corpus first-appearance` writes
the `unswell-first-appearance-v1` filter of a later cohort's new units, and
`corpus dedupe` the `unswell-unit-selection-v1` selection that keeps each
unit text once across cohorts. Research `generation` samples documentation
tasks with deterministic fact sheets and builds request texts. Saved
responses become `unswell-generation-v1` records and controlled-cohort
shards through `corpus tasks`, `requests`, and `generations`; no command
calls a model. `corpus.OriginDecisions` labels the origin task from declared
cohorts and origins; `corpus.CohortDecisions` labels the cohort task. The
join, training, evaluation, and comparison paths have `Decisions` variants
that take such a set in place of a round; `annotation.Labels` names each
task's classes. `corpus dataset union` joins selected pinned shards into one
manifest whose paths name their checkouts. Manifest snapshots may name the dated
historical periods `historical-2012`, `historical-2016`, and
`historical-2018`; a dataset holds up to 1,024 shards. `corpus acquire` builds a shard
manifest from a checkout by the fixed rules of a record and lists every file
left out; `scripts/acquire-corpus.sh` does the network work. See
[ADR 0036](adr/0036-llm-pattern-evidence.md).
The research `training` package and `corpus train` command connect these reproduced
targets to Go fitting with separate training and calibration partitions. Their
`unswell-editorial-training-v3` artifact records unqualified numerical experiments;
it does not extend the engine's model loading or probability contract. See
[ADR 0025](adr/0025-corpus-training.md).
Training v3 requires an explicit `Options.Estimator` and one options/model pair:
`Fit`/`Logistic` or `Forest`/`Forest`. These fields are pointers; the unused pair
must be nil. Prediction v2 distinguishes forest responses from logistic scores.
Older training and prediction versions are rejected. Both estimators share corpus
selection, frozen predictions, and evaluation; see [ADR 0031](adr/0031-forest-numerical-core.md).
`feature.NewCompression`, `Compression.Measure`, and `CompressionCatalog` add an
optional reference-dependent primitive over those same prepared targets. Results
retain compressor/reference identities, full source bindings, raw byte sizes,
and absent values at compression boundaries. It is not registered in model-free
feature collection or the product gate. Reference-pack selection, training, and
qualification remain separate work; see [ADR 0032](adr/0032-compression-measurements.md).
`annotation.Round.Origins` exports separately curated, source-bound origin claims.
`corpus.BuildCompressionBank` assembles explicit ordered training references over
the same prepared targets; it records the common connected-group exclusion union.
The bank contains source prose and remains unqualified. Consumers must apply its
reservations before fitting; see [ADR 0033](adr/0033-compression-reference-bank.md).
`corpus.JoinRules`, `training.RunRules`, and `--rule-config` add the existing
engine's raw activations as an explicit research feature source. They share
target verification, row selection, Go fitting, and calibration with prepared
features. The artifact declares block measurement scope and source-document
context; unmatched targets and disabled rules remain unavailable. See
[ADR 0026](adr/0026-rule-baseline-binding.md).
Research adds label-free `corpus.Measure` and `MeasureRules`, bounded numerical
`training.Load`, frozen `training.Predict`/`LoadPredictions`, and the separate
`evaluation` package. The developer commands `corpus predict` and `corpus evaluate`
separate model execution from evaluation labels; they preserve explicit context,
missing responses, and unqualified status. Predictions embed the current training
artifact; product model loading and reports are unchanged.
See [ADR 0027](adr/0027-frozen-research-predictions.md).
The research `evaluation.Compare` and `RunComparison` APIs add paired numerical
metrics and source-group intervals over saved predictions. `corpus compare`
validates a frozen comparison plan; it reports common coverage alongside the
full eligible flow. Its distinct artifact version leaves existing evaluation
and product results unchanged. See [ADR 0028](adr/0028-paired-research-evaluation.md).
The research `llmdet` package validates explicit token/probability rows and finite
numeric ensembles for component compatibility experiments. `cmd/llmdetprobe`
loads an explicit local pack at the application boundary. These research APIs
do not tokenize prose or extend product inference; their separate formats retain
coverage, absent features, reference margins, and uncalibrated responses. See
[ADR 0029](adr/0029-llmdet-numerical-parity.md) and the
[component experiment](../research/llmdet/README.md).
The root `e2e` directory contains only test code and fixtures; it exports no library API.

`research/annotation/cmd/reviewclaims` is a developer command over the existing
source-preserving extractor; its private `internal/claimreview` package binds
declared editorial claims and replays complete stage dispositions with separate
resolution and same-defect approvals. It supplies no model, new editorial labels,
core API, or probability gate. See [ADR 0042](adr/0042-editorial-claim-accounting.md).

`research/annotation/cmd/importtetra` is a developer command over explicit TETRA
source bytes; its private `internal/tetra` package verifies source hashes,
reconstructs complete original/revised sections, and records paper-group
quarantine. The separate `unswell-tetra-import-v1` artifact assigns no task labels
or product qualification. It extends neither the core API nor product reports;
see [the import contract](../research/annotation/internal/tetra/README.md).

Alpha APIs may change without backward compatibility. The package ledger and
consumer tests describe the current contract; CI does not compare API snapshots
against earlier releases. See [the development policy](../CONTRIBUTING.md).

The separate `goanalysis/` module exports `New` and `Options`, builds a singlechecker
driver, and tests against the public engine; the adapter uses `analysis.Pass.ReadFile` for source
access and never imports Unswell internals. Default diagnostics reflect engine
gate failures; `ReportAll` explicitly includes advisory and accepted findings,
and all raw results remain available to dependent analyzers as `unswell.RunResult`.

The page index of AI-sounding documentation adds `DocumentResult.AISounding`
with the types `AISounding`, `AISignal`, `AIMark`, and `AIMarkFix` to the root
package. `RemoveAIMarks` applies the fixes that the marks carry to the source
they were found in; it reads nothing but its arguments. The index is the
highest of three readings: `AISounding.Readings` holds them as `AIReadings`,
`AISounding.Reading` returns one by its name (`AIReadingMarks`,
`AIReadingRhythm`, `AIReadingWording`), and `AILevel` names the level of an index or of a reading.
`AISignal.Reading` says which reading a signal belongs to. A signal of the
second reading counts runs of sentences: `AISignal.Sentences` and
`AIMark.Sentences` hold their lengths. `AISounding.Listed` returns the marks
that a report lists, which are the marks of each reading above the level
`low`; see [the index and the fix command](ai-sounding-index.md).

Shared block measurements add the public `feature` package, optional
`rule.Descriptor.SharedFeatures`, and `rule.View.Features`; enabled consumers
receive one immutable set per enriched document. Public callers can also use
`feature.Measure` and `feature.NewSet` with explicit NLP, policy, source, vocabulary,
preprocessing, and resource identities. Returned values distinguish observed zero
from absence; see [shared features](shared-features.md) and
[ADR 0016](adr/0016-shared-features.md).

The descriptor flag is additive in the existing saved-result schema. Old reports
remain readable; strict older readers need an update for the optional field.
Existing evidence metric names, values, and order retain their definitions. The
block contract has its own identity, `unswell-block-features-v1`; it does not
reinterpret the aggregate `unswell-features-v1` scoring/baseline identity. Descriptor
hashes change for rules requesting the shared set. Statistical model collection,
raw activation vectors, and the remaining feature families (#56) are not yet complete.

Lexical preprocessing adds `feature.WordSet`, `WordLimits`, `NewWordSet`,
`Overlap`, `CompareWords`, `InformativeWord`, and `LexicalCatalog`. These share the
existing repetition set-overlap formula and candidate filter. Available empty
sets differ from unavailable zero values; an empty union has no Jaccard number.
The contract is separately identified by `feature.LexicalContract`. No saved-result
fields change; the block `Catalog` retains its existing measurement order.
Callers must retain source and preprocessing identities for model use and must
not export the explicit word/key accessors in reports by default.

Pattern preprocessing adds `SequenceLimits`, `NgramOptions`, `Ngram`, `ScanNgrams`,
`POSPattern`, `PreparePOSPattern`, and `PatternCatalog`, identified by
`feature.PatternContract`. These string keys have the common descriptor schema,
but are not numeric `Value` measurements. The streaming callback owns its n-gram
key and receives original token indices; failure stops the scan and invalidates
partial output. Surface templates keep explicit absence reasons and caller-selected
literal tokens. These additions preserve saved-result fields and existing rule
evidence. See [shared features](shared-features.md) for caller policy obligations.

`Options.Features` and `Engine.FeatureIDs` select and expose a canonical set of
implemented block measurements. `feature.SupportsBlock` declares their supported
unit kinds. Requested capabilities are validated before analysis. Collection reads
the existing shared set; it adds optional `RunResult.Features` containing
`FeatureCollection`, `FeatureSource`, and `FeatureUnit` records under
`FeatureCollectionVersion`. Source/policy/NLP identities and original segments
travel with the numeric values; incomplete runs remain incomplete model inputs.
The additive field is omitted by default. Old reports remain readable; strict
older readers need an update when collection is explicitly requested. See
[ADR 0017](adr/0017-feature-collection.md) for compatibility and remaining scope.

`document.Readable` returns a text as a reader sees it, `MappedText.Readable` does the
same with the source map, and `document.DefaultIgnorable` reports a character that
shows nothing. The text of an extracted `document.Block` is readable, and
`Block.Hidden` lists the characters it leaves out as `document.Hidden` values, each
with its rune, its offset in the text, and its source span. `document.Normalize` reads
its input in the same way. A caller that compared `Block.Text` with the bytes of the
source, or that looked for U+2010, U+2011, or U+2015 in it, has to read the source or
`Block.Hidden` now. See [ADR 0069](adr/0069-text-as-a-reader-sees-it.md).

`document.Block.Excluded` marks an extracted block that the engine excluded from
NLP and rules while retaining its identity, text, and mapping. `feature.Measure`
returns unavailable values for a marked prose block; `nlp.PrepareUnits` returns
no targets. `FeatureUnit.Excluded` carries that state into optional saved block
collection. Excluded scalar values use `excluded_unit`; rule activations use
`inapplicable/excluded_unit`. Reports validate the corresponding document
exclusion and reject counted tokens or numeric values for these units; see
[shared features](shared-features.md) and [prepared units](prepared-units.md).

Optional `FeatureUnit.Binding` adds `FeatureBlockBinding` and
`FeatureBlockBindingContract`. The `mapped-block-v1` binding contains full mapped
text and outer-whitespace-trimmed hashes (with separate complete source maps).
It includes punctuation and protected separators that counted token spans omit.
Readers accept legacy reports without it; they validate present bindings, including
preservation of interior segments after trimming. Strict older readers need an
update for this additive field. Full and trimmed maps count against the existing
collection budget; no rule values or prepared-target semantics change.
See [ADR 0026](adr/0026-rule-baseline-binding.md).

`nlp.PrepareUnits`, `PreparedUnit`, `UnitBinding`, `UnitOptions`, and `UnitLimits`
add shared sentence/paragraph/fragment preparation under `nlp.UnitContract`.
Prepared units retain separate target, surrounding prose, and grammar identities;
accessors return owned NLP data. `feature.MeasureUnit` and `UnitCatalog` reuse
descriptive formulas under `feature.UnitContract` with an explicit target scope.
They verify the actual provider and requested capabilities. Existing block
collection, rule activations, and saved reports keep their contracts. See
[prepared units](prepared-units.md) and [ADR 0022](adr/0022-shared-prose-units.md).

`Options.PreparedFeatures` and `PreparedKinds` select prepared target collection;
`Engine.PreparedFeatureIDs` and `PreparedUnitKinds` expose owned canonical sets.
`RunResult.PreparedFeatures` contains `PreparedFeatureCollection`,
`PreparedFeatureSource`, and `PreparedFeatureUnit` under
`PreparedFeatureCollectionVersion`. Target/context bindings, counted segments,
actual capabilities, and separate policy/extraction identities accompany the
numeric values; this optional additive field leaves default saved output and
block collection semantics unchanged. See [ADR 0023](adr/0023-prepared-feature-collection.md).
`PreparedFeatureSource.OriginalUnit` maps one target back to owned, exact source
segments after verifying the original `document.Source`. `OriginalPreparedUnit`
and `PreparedSourceSegment` preserve byte spans and protected gaps without
re-extracting prose. See [prepared units](prepared-units.md).

The additive `rule.Parameters.MaxAnswerWords` field configures the experimental
question/answer pattern. Its zero value is omitted from saved parameter objects;
enabled use requires a value from 1 through 100. The report schema includes the
optional field, and existing saved settings remain valid.
Older readers with a strict schema may reject new reports containing this field;
use a reader that supports the producing tool's schema additions.

Repetition signals add optional `rule.Parameters.MinNgramWords`, `MaxNgramWords`,
and `WindowBlocks` fields. Their supported ranges are 3 through 8 words (with an
ordered minimum/maximum) and 1 through 128 prose blocks. Zero values are omitted
from saved JSON. `rule.Descriptor.RequiresStructure` requests the existing
grammar-derived block context for an enabled rule, including per-file overrides;
it does not restore excluded prose. The saved-report schema includes these
additions; strict older readers need an update to accept reports using them.
Existing rule IDs and behavior versions retain their meaning; see
[repetition signals](repetition-signals.md) for formulas and limits.

Callers own returned result slices; source bytes must not change during analysis.
One engine supports concurrent calls; custom rules and providers are trusted Go
code and must honor the concurrency and read-only view contracts.

The engine reads no configuration paths, environment variables, current directory,
standard streams or network endpoints; the CLI supplies source bytes and policy.
Reporters consume an existing result and return write errors to the caller.

The custom-rule DSL adds `ruleset.Load`, immutable `Set` accessors,
`Options.RuleSets`, and `config.Compile`; the latter returns both the effective
policy and the additional implementations from inline `rule_sets`. `config.Load`
still returns only the policy; the engine registers inline rules from the compiled plan.
Declarative packs extend the selected Go registry. Duplicate IDs are errors.

Rule descriptors gain optional `Origin` metadata, examples gain an optional
`Format`, and effective policies gain `RuleSets`. These are additive fields in
the version-1 report schema. Old reports remain readable; readers pinned to an
older release that reject unknown fields need an update to read these new fields.
Ruleset identities are included in policy and ruleset hashes. Changing matcher
definitions invalidates their identity even when the human-readable release stays
the same. See [custom rules](custom-rules.md) for the versioned YAML contract.

Configuration inheritance adds `config.Bundle`, `Reference`, `SourceIdentity`,
`OverrideIdentity`, `Vocabulary`, and immutable `Plan`, plus `CompileBundle`,
`References`, and `ResolveReference`; plans return owned base and per-file policies
and a conservative list of possibly enabled rule IDs. `Plan.Resolution` and
`Engine.ResolvedPolicy` return the shared, read-only resolution of a file's
override combination for callers that only read it. `Options.ConfigBundle`,
`Engine.PolicyForFile`, and `Engine.Catalog` expose those capabilities through the
engine. The caller grants any outside-root permission explicitly; the library still
performs no filesystem access.

Rules gain opt-in `Descriptor.TermExemptions`, `View.TermExemptions`, `View.Exempts`,
`TokenRange`, and immutable `TermMatches` constructed with `NewTermMatches`;
supporting rules must exclude candidates before computing aggregate metrics.

Policies add identity, vocabulary, sources, overrides, and applied override metadata.
`unswell-config-bundle-v1` intentionally changes config hashes to include resource
provenance: equivalent inline/external configurations may now have different config
hashes while retaining the same ruleset hash and findings. Context-set ordering is
still irrelevant; existing config hashes cannot be compared across these algorithms.
See [configuration](configuration.md) for merge, root, origin, and pinning semantics.

The saved-result schema gains optional manifest config identity/source/override
fields and per-document config hashes and applied overrides. These additions retain
the existing schema version and old-report readability. Strict older readers need
an update to accept the added fields. MCP description gains an optional logical
filename; it returns the same selected policy used by analysis.

Source suppressions add `document.Directive`, `Document.Directives`,
`config.Suppressions`, and `Policy.Suppressions`. The engine validates and resolves
them after extraction and NLP. Results add `Suppression`, `SuppressionTarget`,
`RunResult.Suppressions`, `Finding.SuppressionIDs`, and
`Assessment.EffectiveContributions`. Existing findings, source locations, raw
contributions, and raw document statistics retain their meaning; effective unit
scores and gate decisions now account for valid source permissions.

These are additive fields in the existing result schema. Old saved reports remain
readable; strict older readers need an update. The new suppression policy defaults
intentionally change effective policy hashes, and no probability field is reinterpreted.
Malformed or unused permissions return an operational error and an incomplete result;
unused-permission errors preserve the raw findings and audit records already computed.

Baseline support adds `Options.Baseline`, `CollectBaseline`, and `GateMode`, the
public `baseline` package, `extract.Options.IncludeStructure`, and optional
`document.Block.Context`. Config gates add `Mode`, defaulting to `all`; this changes
effective configuration hashes. Result additions include snapshots, comparisons,
finding and assessment baseline identities, selected gate modes, and
`GateDecision.Accepted`. Old saved results remain readable under the existing schema
version; strict older readers need an update for these additive fields.

`Finding.ID` now distinguishes separate source occurrences of the same legacy
fingerprint. It is a run-local reference used by scoring and suppression traces;
it can change with line movement. The existing `Finding.Fingerprint` field retains
its algorithm. Durable debt uses the separately versioned `BaselineFingerprint`;
do not persist finding IDs as baseline identities. See [baseline behavior](baseline.md).

Committed comparison adds `Engine.AnalyzeChanged`, `ChangeSelection`,
`ChangedDocument`, and application-owned `GitSelection` provenance. Results gain
optional change identities/states on findings and assessments, `RunResult.Changes`,
`Manifest.Git`, and `GateDecision.Unchanged`. These additive fields retain the
existing schema version and old-report readability; strict older readers need an
update. Raw scores, baseline acceptance, and ordinary analysis keep their semantics;
see [changed-unit analysis](changes.md) for selection and clean-source requirements.

Trusted comparison adds `Engine.AnalyzeChangedWithOptions`, `ChangeOptions`,
`PolicyChange`, and `PolicyComparison`. Results gain optional `PolicyComparison`,
and suppressions gain optional `TrustState` and `TrustFingerprint`. These additive
fields retain the existing schema version; strict older readers need an update.
The caller asserts which engine policy, baseline, and before-sources are trusted;
the engine filters current permissions and performs full selection for reported
resource changes without loading policy resources. Ordinary analysis, baseline
identities, and directive syntax retain their contracts; see
[trusted policy](trusted-policy.md) for scope, hashes, and CI trust boundaries.

Dependency evaluation adds `document.DependencyTree`, `DependencyArc`, optional
`Sentence.Dependencies`, `nlp.Identity.DependencyScheme`, and
`rule.Descriptor.DependencyScheme`. `nlp.ValidateDependencies` checks block
coverage; `ValidateDependencyTree` validates basic sentence-local trees
against extracted byte ranges. Scheme IDs are compared
exactly; an empty rule scheme permits structural analysis without interpreting
labels. These additions do not advertise dependency support in the builtin NLP
provider. See [ADR 0012](adr/0012-dependency-contract.md).

Providers must supply the base token/sentence capabilities and every requested
representation. A requested dependency tree that is absent, malformed, or mapped
across protected content now fails before rule execution (including with
`NoGate`). Previously the engine checked the advertised dependency name without
having a tree contract. Custom providers relying on that incomplete behavior
must implement the representation; existing rules-only providers are unchanged.

The optional scheme fields extend saved provider/rule identities under the
existing schema version. Old reports remain readable; strict older readers need
an update for reports containing the new fields. Trees remain in the in-memory
document model and are not added to normal saved reports or MCP results. The
separate dependency research command is outside the supported product API: it
explicitly emits source-bearing traces for reference experiments.

Rule activation collection adds `feature.ActivationContract`, `ActivationDescriptor`,
`ActivationBuilder`, `NewActivations`, `BlockObservation`, `ValidateActivation`,
and `ValidApplicabilityReason`. The mutable builder is local to one evaluation;
its returned values are owned. `rule.Observer`, `View.Observer`, `View.Observe`,
and `Descriptor.BlockObservations` expose optional applicability reporting without
changing the Rule or Emitter interfaces; missing observations never imply zero.

`Options.Features` also accepts registered `activation/<rule-id>` requests.
`FeatureCollection.ActivationContract` and `FeatureSource.RulesetHash` bind the
new values to their formula and rules. These fields are additive and omitted for
ordinary block collection. Existing reports remain readable; strict older readers
need the new fields. Rule identities now include their observation declaration;
see [ADR 0018](adr/0018-rule-activation-features.md) for failure states and the
remaining applicability coverage required before training.

Research lexical training adds `corpus.Prepare`, `training.RunLexical`, and an
explicit source-derived vocabulary under `unswell-editorial-lexical-training-v1`.
`feature.CountLexical` and `ValidLexicalKey` share bounded word/character formulas
on existing `nlp.PreparedUnit` data; `nlp.PreparationHash` shares the existing source
preparation identity between the engine and research consumers. Existing v1 model
bytes remain unchanged; learned lexical dictionaries have their own identity,
separate from the engine's policy/vocabulary identity. Predictions, evaluation,
and comparison use the existing commands and retain unqualified status. See
[ADR 0030](adr/0030-lexical-research-baseline.md).

The `probability` package decodes one explicitly supplied revision-probability
pack and decides applicability per unit. `Load` validates the contract, columns,
capabilities, digest, and author declarations; `Compatible` compares only the run
inputs that change measured values; `Estimate` returns a calibrated value for an
applicable unit and an explicit abstention status otherwise. A missing measurement
is never imputed; a mismatched vector is a caller error. `StatusUnavailable`
keeps the existing model-free status of results. Loading a pack establishes
neither corpus qualification nor a usable probability gate; engine integration,
calibrated gating, and acceptance remain separate work. See
[ADR 0034](adr/0034-probability-pack.md).

`Options.Model`, `check --model`, and `calibration.model: pack` connect that pack
to the engine: `Assessment.ProbabilityStatus` now carries the decided status,
`ProbabilityDetail` names an unavailable column, and `Manifest.Probability`
records the pack's declarations. `config.Policy.Calibration` is absent unless a
policy requests a model, so model-free identities, accepted debt, and existing
reports are unchanged. Estimates do not affect findings, the index, or the gate;
every writer and `unswell-mcp --model` report the same decisions.
`config.Gate.Probability` adds the calibrated gate; it is absent unless a policy
configures it, requires an accepted pack, and produces the derived
`gate.<kind>-probability` and `gate.<kind>-probability-unavailable` diagnostics.
Estimates still do not change findings or the index.
`report.ValidateSARIF` and `report.SARIFSchemaVersion` check one SARIF report
against the published 2.1.0 schema (embedded so validation reads no external
resource). A valid document is well formed; it is not evidence that a particular
consumer accepts it. See [SARIF output and consumers](sarif.md).
`probability.TaskOrigin` and `Pack.Task` add the separate origin target;
`Options.OriginModel`, `config.Origin`, `Assessment.OriginEstimate`,
`OriginStatus`, `OriginDetail` and `Manifest.Origin` carry it through the engine
and the reports. The channel is absent unless a policy configures it; no
gate consults it. See [ADR 0035](adr/0035-origin-channel.md).
The research `training.BuildPack` and `corpus pack` convert one fitted artifact
into a pack the engine loads. They copy its numerical parameters and measurement
contract and add only an identifier, an applicability floor, the estimation
target, and an acceptance a maintainer states. A simulated artifact cannot
produce an accepted pack.
`report.Formats` names the five report writers in a stable order. Callers that
offer every format no longer repeat the list, and a writer that is added without
being listed fails its own contract test. `report.MaxBytes` is the bound a saved
result must fit for `report.Read` and `unswell report`; it rose from 128 to 256
MiB when the full-feature scan of this repository reached the old bound.

The research `evaluation.RiskPoint` adds a risk-coverage curve to the full-flow
summary. It sorts covered decisions by confidence; at each reachable threshold it
gives the error rate among the accepted prefix. A reader can then see where a
selective model stops being right. Saved records now carry
`unswell-research-evaluation-v5`, which also carries recall at fixed
false-positive limits, a prevalence-sensitivity table, a per-stratum
breakdown by recorded corpus attributes and generation arms, and cluster
bootstrap intervals over source groups (`evaluation.RecallPoint`,
`evaluation.PrevalencePoint`, `evaluation.Stratify`, `evaluation.ArmsFromRecords`,
`evaluation.SingleIntervals`). A new `figures` package and `corpus figures`
render that record as SVG. Both read the saved values and compute nothing, so a
chart cannot disagree with the metrics beside it.

The `feature` catalog adds a repetition family: `peak-word-frequency-ratio`,
`repeated-bigram-ratio`, `sentence-opener-repeat-ratio` and
`duplicate-sentence-ratio`. They join the existing contract, so earlier
descriptors keep their definitions and positions, while measurement identities
change because they cover the descriptor set. See
[ADR 0016](adr/0016-shared-features.md).

Budget abstentions add `rule.Abstention`, `rule.Abstain`,
`rule.ReasonBudgetExhausted`, `RuleAbstention`, `RunResult.Abstentions`, and
`Manifest.AbstainedRules`.

A rule returns an abstention from `Evaluate` when it declines one document for
a valid reason. The engine records it. It drops that rule's partial findings
and its values for the document, which become `inapplicable/<reason>`. The
other rules' findings stay; the run stays complete. Builtin rules and
declarative packs abstain with `budget_exhausted` when their own
`analysis.max_candidates` budget runs out. The engine budgets for shared
features, feature and prepared collection, term matching, and suppression
planning remain operational errors; a permission for an abstaining rule is not
an unused permission error. The new fields are omitted when empty, so earlier
saved results remain readable; `report.Read` requires the manifest to name
every abstaining rule.
