package repopolicy_test

import (
	"strings"
	"testing"

	qt "github.com/frankban/quicktest"

	"github.com/stokaro/unswell/internal/repopolicy"
)

func TestRequiredValidation(t *testing.T) {
	const ci = ".github/workflows/ci.yml"
	for _, row := range []struct{ name, file, before, after, want string }{
		{"unrelated check", ci, "make check", "make check-registry", "missing required CI step in quality.*"},
		{"commented race", ci, "- run: make race", "# - run: make race", "missing required CI step in race.*"},
		{"no active fuzz", ci, "make fuzz", "make test", "missing required CI step in fuzz.*"},
		{"optional job", ci, "race:", "race:\n    continue-on-error: true", "missing required CI step in race.*"},
		{"disabled step", ci, "make fuzz", "make fuzz\n        if: false", "missing required CI step in fuzz.*"},
		{"ignored exit", ci, "make check", "make check || true", "missing required CI step in quality.*"},
		{"invalid jobs", ci, "jobs:", "jobs: invalid", "invalid CI workflow.*"},
		{"ordinary suite", "Makefile", "tidy cover lint", "tidy test lint # cover", "make check must collect coverage"},
		{"no instrumentation", "Makefile", "py cover", "py list", "missing validation recipe: cover"},
		{"only seeds", "Makefile", "py fuzz", "py list", "missing validation recipe: fuzz"},
		{"no detector", "Makefile", " -race", "", "missing validation recipe: race"},
	} {
		t.Run(row.name, func(t *testing.T) {
			c := qt.New(t)
			tree := fixture()
			file := tree[row.file]
			file.Data = []byte(strings.Replace(string(file.Data), row.before, row.after, 1))
			c.Assert(repopolicy.Check(tree), qt.ErrorMatches, row.want)
		})
	}
}
