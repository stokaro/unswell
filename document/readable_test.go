package document_test

import (
	"slices"
	"testing"
	"unicode"

	qt "github.com/frankban/quicktest"

	"github.com/stokaro/unswell/document"
)

// publishedIgnorable is Default_Ignorable_Code_Point as
// DerivedCoreProperties.txt of Unicode 18 lists it.
var publishedIgnorable = [][2]rune{
	{0xAD, 0xAD}, {0x34F, 0x34F}, {0x61C, 0x61C}, {0x115F, 0x1160}, {0x17B4, 0x17B5}, {0x180B, 0x180F}, {0x200B, 0x200F},
	{0x202A, 0x202E}, {0x2060, 0x206F}, {0x3164, 0x3164}, {0xFE00, 0xFE0F}, {0xFEFF, 0xFEFF}, {0xFFA0, 0xFFA0}, {0xFFF0, 0xFFF8},
	{0x1BCA0, 0x1BCA3}, {0x1D173, 0x1D17A}, {0xE0000, 0xE0FFF},
}

func TestDefaultIgnorableIsThePublishedProperty(t *testing.T) {
	c := qt.New(t)
	for r := rune(0); r <= unicode.MaxRune; r++ {
		published := slices.ContainsFunc(publishedIgnorable, func(pair [2]rune) bool { return pair[0] <= r && r <= pair[1] })
		if document.DefaultIgnorable(r) != published {
			c.Fatalf("U+%04X: derived %v, published %v", r, !published, published)
		}
	}
}

// The property comes from the tables of the toolchain. A new Unicode version
// can add a character to it, as Unicode 14 did with U+180F, so a toolchain
// with another version fails here until someone compares the property again.
func TestDefaultIgnorableWasComparedWithThisUnicodeVersion(t *testing.T) {
	qt.New(t).Assert([]string{"15.0.0", "17.0.0"}, qt.Contains, unicode.Version)
}

func TestReadableIsWhatAReaderSees(t *testing.T) {
	for _, tc := range []struct{ name, text, want string }{
		{"plain text", "The client retries.", "The client retries."},
		{"hidden characters", "im\u200bpor\u00adt\u2060a\ufeffnt\u202e \U000E0061note\ufe0f", "important note"},
		{"hyphens", "state\u2010of\u2011the-art", "state-of-the-art"},
		{"dashes", "a \u2015 b \u2e3a c \u2e3b d \ufe58 e \u2014 f", "a — b — c — d — e — f"},
		{"other dashes stay", "1\u20132 \u2012 \u2212", "1\u20132 \u2012 \u2212"},
		{"spaces stay", "10\u00a0MB\u202f\u2009\u3000", "10\u00a0MB\u202f\u2009\u3000"},
		{"letters stay", "imp\u043ertant \uff4eote", "imp\u043ertant \uff4eote"},
		{"visible format characters stay", "\u0600\u06dd\u070f\ufff9", "\u0600\u06dd\u070f\ufff9"},
		{"protected boundary stays", "a \x00 b", "a \x00 b"},
	} {
		t.Run(tc.name, func(t *testing.T) {
			c := qt.New(t)
			c.Assert(document.Readable(tc.text), qt.Equals, tc.want)
			c.Assert(document.Readable(tc.want), qt.Equals, tc.want)
		})
	}
	qt.New(t).Assert(document.Normalize("State\u2011of\u2011the\u2011ART it\u2019s\u200b"), qt.Equals, "state-of-the-art it's")
}

// mapped gives each byte of a text the span of its character.
func mapped(text string) document.MappedText {
	result := document.MappedText{Text: text}
	for at, r := range text {
		for range len(string(r)) {
			result.Map = append(result.Map, document.Span{Start: at, End: at + len(string(r))})
		}
	}
	return result
}

func TestReadableMappedTextKeepsEveryByte(t *testing.T) {
	for _, tc := range []struct {
		name, text, word, source string
		at                       int
	}{
		{"inside a word", "an impor\u200btant note", "important", "impor\u200btant", len("an impor")},
		{"after a word", "an important\u200b note", "important", "important\u200b", len("an important")},
		{"before a word", "an \u2060important note", "important", "important", len("an ")},
		{"after a letter of two bytes", "a caf\u00e9\u200b bar", "café", "café\u200b", len("a café")},
		{"at the start", "\ufeffimportant", "important", "important", 0},
	} {
		t.Run(tc.name, func(t *testing.T) {
			c := qt.New(t)
			got, hidden := mapped(tc.text).Readable()
			c.Assert(got.Map, qt.HasLen, len(got.Text))
			c.Assert(hidden, qt.HasLen, 1)
			c.Assert(hidden[0].At, qt.Equals, tc.at)
			c.Assert(tc.text[hidden[0].Span.Start:hidden[0].Span.End], qt.Equals, string(hidden[0].Rune))
			start := len(got.Text[:indexOf(got.Text, tc.word)])
			spans := got.Spans(start, start+len(tc.word))
			c.Assert(spans, qt.HasLen, 1)
			c.Assert(tc.text[spans[0].Start:spans[0].End], qt.Equals, tc.source)
		})
	}
}

func indexOf(text, word string) int {
	for at := range text {
		if len(text)-at >= len(word) && text[at:at+len(word)] == word {
			return at
		}
	}
	return -1
}

func TestReadableMappedTextDoesNotReachOverMarkup(t *testing.T) {
	c := qt.New(t)
	// "impor**<U+200B>tant": two source bytes stand between the letter and the character.
	source := document.MappedText{Text: "r\u200bt", Map: []document.Span{{0, 1}, {3, 6}, {3, 6}, {3, 6}, {6, 7}}}
	got, hidden := source.Readable()
	c.Assert(got.Text, qt.Equals, "rt")
	c.Assert(got.Map, qt.DeepEquals, []document.Span{{0, 1}, {6, 7}})
	c.Assert(hidden, qt.DeepEquals, []document.Hidden{{Rune: 0x200B, At: 1, Span: document.Span{Start: 3, End: 6}}})
}

func TestReadableMappedTextReadsARuneSpelledByEscapes(t *testing.T) {
	c := qt.New(t)
	// A Go literal can spell U+200B as "\xe2\x80\x8b", with one span for each byte.
	source := document.MappedText{Text: "a\u200bb", Map: []document.Span{{0, 1}, {1, 5}, {5, 9}, {9, 13}, {13, 14}}}
	got, hidden := source.Readable()
	c.Assert(got.Map, qt.DeepEquals, []document.Span{{0, 13}, {13, 14}})
	c.Assert(hidden[0].Span, qt.Equals, document.Span{Start: 1, End: 13})
}

func TestReadableMappedTextLeavesOrdinaryAndInvalidMapsAlone(t *testing.T) {
	c := qt.New(t)
	plain := mapped("The café retries — once.")
	got, hidden := plain.Readable()
	c.Assert(got, qt.DeepEquals, plain)
	c.Assert(hidden, qt.HasLen, 0)
	broken := document.MappedText{Text: "a\u200bb", Map: []document.Span{{0, 1}}}
	got, hidden = broken.Readable()
	c.Assert(got, qt.DeepEquals, broken)
	c.Assert(hidden, qt.HasLen, 0)
}
