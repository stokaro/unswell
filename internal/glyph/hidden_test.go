package glyph_test

import (
	"testing"
	"unicode"

	qt "github.com/frankban/quicktest"

	"github.com/stokaro/unswell/document"
	"github.com/stokaro/unswell/internal/glyph"
)

func TestNameOfACharacter(t *testing.T) {
	c := qt.New(t)
	for r, want := range map[rune]string{
		0x200B: "ZERO WIDTH SPACE", 0xAD: "SOFT HYPHEN", 0xFE00: "VARIATION SELECTOR-1", 0xFE0F: "VARIATION SELECTOR-16",
		0xE0100: "VARIATION SELECTOR-17", 0xE01EF: "VARIATION SELECTOR-256", 0xE0061: "TAG LATIN SMALL LETTER A",
		0xE0041: "TAG LATIN CAPITAL LETTER A", 0xE0031: "TAG DIGIT ONE", 0xE007F: "CANCEL TAG", 0x43E: "CYRILLIC SMALL LETTER O",
		0x3BF: "GREEK SMALL LETTER OMICRON", 0xFF4E: "FULLWIDTH LATIN SMALL LETTER N", 0xFF21: "FULLWIDTH LATIN CAPITAL LETTER A",
		0xE0FFF: "", 'a': "",
	} {
		c.Assert(glyph.Name(r), qt.Equals, want, qt.Commentf("U+%04X", r))
	}
}

func TestEveryAssignedHiddenCharacterHasAName(t *testing.T) {
	c := qt.New(t)
	for r := rune(0); r <= unicode.MaxRune; r++ {
		if document.DefaultIgnorable(r) && unicode.In(r, unicode.Cf, unicode.L, unicode.M) {
			c.Assert(glyph.Name(r), qt.Not(qt.Equals), "", qt.Commentf("U+%04X", r))
		}
	}
}

func TestLookalikesAreLettersOfOtherScripts(t *testing.T) {
	c := qt.New(t)
	for _, r := range "аеорсухіАВЕКМНОРСТХοΑΒΕΖΗΙΚΜΝΟΡΤΥΧ" {
		c.Assert(glyph.Lookalike(r), qt.IsTrue, qt.Commentf("%q", r))
		c.Assert(unicode.In(r, unicode.Cyrillic, unicode.Greek), qt.IsTrue, qt.Commentf("%q", r))
	}
	for _, r := range "aoeμΩΔλαβγνρσжшяéß" {
		c.Assert(glyph.Lookalike(r), qt.IsFalse, qt.Commentf("%q", r))
	}
}

func TestSymbolCanStartAnEmoji(t *testing.T) {
	c := qt.New(t)
	for _, r := range "⚠✈©™ℹ‼↔\U0001F680\U0001F3FB" {
		c.Assert(glyph.Symbol(r), qt.IsTrue, qt.Commentf("%q", r))
	}
	for _, r := range "a1 +`я" {
		c.Assert(glyph.Symbol(r), qt.IsFalse, qt.Commentf("%q", r))
	}
}
