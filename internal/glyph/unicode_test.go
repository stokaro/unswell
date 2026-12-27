package glyph_test

import (
	"testing"
	"unicode"

	qt "github.com/frankban/quicktest"

	"github.com/stokaro/unswell/internal/glyph"
)

func TestDefaultIgnorableTracksGoUnicodeTables(t *testing.T) {
	c := qt.New(t)
	c.Assert([]string{"15.0.0", "17.0.0"}, qt.Contains, unicode.Version,
		qt.Commentf("Review the Default_Ignorable_Code_Point derivation after a Unicode update."))
	for _, r := range "\u00ad\u034f\u061c\u180f\u200b\u200c\u200d\u200e\u202e\u2060\ufe0f\ufeff\U000e0061\U000e007f" {
		c.Assert(glyph.DefaultIgnorable(r), qt.IsTrue, qt.Commentf("%U", r))
	}
	for _, r := range "A \u00a0\u0600\u2009\u202f\u3000\ufff9\U00013430\U00013440\U0001f3fd" {
		c.Assert(glyph.DefaultIgnorable(r), qt.IsFalse, qt.Commentf("%U", r))
	}
}
