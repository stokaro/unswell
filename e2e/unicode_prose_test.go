package e2e_test

import (
	"path/filepath"
	"testing"

	qt "github.com/frankban/quicktest"
)

func TestCLIUnicodeBannedPhraseGate(t *testing.T) {
	binary := buildCLI(t)
	root := t.TempDir()
	const config = "version: 1\nextends: [builtin:technical-v1]\nrules:\n" +
		"  policy.banned-phrases: {enabled: true, gate: forbid, parameters: {phrases: [leverage synergies]}}\n" +
		"  format.hidden-character: {enabled: true}\n"
	writeFixture(qt.New(t), root, "policy.yaml", []byte(config))
	for _, tc := range []struct {
		name, phrase, rule string
		exit               int
	}{
		{"plain", "leverage synergies", "policy.banned-phrases", 1},
		{"zero-width space", "lev\u200berage synergies", "policy.banned-phrases", 1},
		{"soft hyphen", "leverage syn\u00adergies", "policy.banned-phrases", 1},
		{"word joiner", "leverage \u2060synergies", "policy.banned-phrases", 1},
		{"Cyrillic letter", "l\u0435verage synergies", "format.hidden-character", 0},
	} {
		t.Run(tc.name, func(t *testing.T) {
			c := qt.New(t)
			args := []string{"check", "--config", filepath.Join(root, "policy.yaml"), "--stdin", "--filename", "draft.md"}
			text := "The two teams " + tc.phrase + " between the billing service and the ledger."
			stdout, stderr, exit := invoke(t, binary, root, args, []byte(text))
			c.Assert(exit, qt.Equals, tc.exit, qt.Commentf("%s\n%s", stdout, stderr))
			c.Assert(stdout, qt.Contains, "["+tc.rule+"]")
		})
	}
}
