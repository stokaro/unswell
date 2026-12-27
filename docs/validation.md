# Race detection, fuzzing and coverage

The maintainer requested the final run after the [acceptance audit](acceptance.md)
and [rule review](../research/reviews/2026-12-27-builtin-rule-dispositions/README.md).
The two open research tasks have separate decisions. [#22](https://github.com/stokaro/unswell/issues/22)
needs independent human labels. [#25](https://github.com/stokaro/unswell/issues/25)
depends on that corpus. Neither task contributes a probability claim to this audit.

## Reproduce a run

Check out the commit recorded on [#123](https://github.com/stokaro/unswell/issues/123).
Run `make race`, `make fuzz` and `make check` from the repository root.
The three Linux jobs use the compiler pinned in `tools/go.mod`. Native CI
also runs the ordinary suite with the minimum Go version on Linux, macOS
and Windows. The [CI workflow](../.github/workflows/ci.yml) runs on pull
requests and pushes to `main`. Use the push run to verify the merged revision.

The [module list](../.gomodules) has three runtime modules (`.`, `goanalysis`
and `mcp`) and three consumers (`examples/consumer`, `research/annotation`
and `research/dependencies`). The `research` module bounds the records tree.
The `tools` module pins development tools. Neither contains a Go package
of its own.

## Race detector

`make race` runs `go test -count=1 -race -timeout 60m ./...` in each of
the six modules. The deadline applies to each package. The instrumented
engine tests can take more than Go's default ten minutes.

## Active fuzzing

`python3 -B scripts/validate_modules.py list` asks Go for each module's
compiled targets. Compare the package and function names with
`git grep -n '^func Fuzz' -- '*_test.go'`. The audit found 15 matches.
The old Makefile missed `FuzzComparisonPlan` and `FuzzResearchPredictionInputs`.

| Module | Package and function |
| --- | --- |
| Root | `baseline.FuzzLoad`, `config.FuzzPolicy`, `extract.FuzzSourceMap` |
| Root | `feature.FuzzLexicalKey`, `internal/suppress.FuzzDirectives` |
| Root | `nlp.FuzzDependencyTree`, `nlp.FuzzPrepareUnits` |
| Root | `report.FuzzSavedResult`, `ruleset.FuzzLoad` |
| Annotation | `annotation.FuzzLoad`, `corpus.FuzzLoadArtifact`, `corpus.FuzzLoadManifest` |
| Annotation | `evaluation.FuzzComparisonPlan`, `llmdet.FuzzLoadNumericalPack`, `training.FuzzResearchPredictionInputs` |

`make fuzz` runs one target at a time with `-run=^$`, an exact `-fuzz`
pattern, `-fuzztime=10s` and `-parallel=2`. A run must reach active
mutation, report executions and exit successfully. Keep any failing input
that Go writes to `testdata/fuzz` and rerun the failing package after the fix.
The `fuzz-evidence` artifact lists the executions per target.

## Statement coverage

`make check` runs `make cover` once in place of its plain test pass.
Each module runs `go test -count=1 -timeout=25m -covermode=set -coverpkg=./... -coverprofile=FILE ./...`.
The report counts each block once, including hits from another package's tests
in the same module. It checks the package list against `go list ./...`.
A test-only package such as `e2e` has no executable statements of its own.

| Area | Packages | Minimum |
| --- | --- | ---: |
| Engine and scoring | Root package | 90% |
| Rules | `rule`, `ruleset`, `builtin` | 90% |
| Configuration | `config`, `internal/appconfig` | 90% |
| Source mapping | `extract`, `document`, `internal/mapping` | 90% |
| Overall | All packages, including commands and research code | 85% |

The [#27](https://github.com/stokaro/unswell/issues/27) thresholds apply
to the exact statement counts before rounding. The local profiles and
summary are in `artifacts/cover/`. CI retains `summary.json` as
`cover-evidence`. Both JSON summaries include the commit, Go version,
operating system and architecture. The issue records the counts and
links to the CI jobs so the results survive artifact expiration.
