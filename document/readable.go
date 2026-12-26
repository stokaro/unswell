package document

import (
	"strings"
	"unicode"
	"unicode/utf8"
)

// Hidden is a character of the source that a reader does not see. The text of
// a block leaves it out. At is the offset in that text where it stood, and
// Span is its place in the original bytes.
type Hidden struct {
	Rune rune `json:"rune"`
	At   int  `json:"at"`
	Span Span `json:"span"`
}

// DefaultIgnorable reports the Unicode property Default_Ignorable_Code_Point:
// a character that shows nothing on a page, such as a zero-width space, a soft
// hyphen, a direction mark, a variation selector, or a tag character. The
// property is derived from the tables of the unicode package, so it follows
// the Unicode version of the toolchain.
func DefaultIgnorable(r rune) bool {
	if r < 0xAD || !unicode.In(r, unicode.Cf, unicode.Other_Default_Ignorable_Code_Point, unicode.Variation_Selector) {
		return false
	}
	// Annotation anchors and the format controls of Egyptian hieroglyphs have a
	// visible effect, and so have the marks that enclose the digits after them.
	if (r >= 0xFFF9 && r <= 0xFFFB) || (r >= 0x13430 && r <= 0x1343F) {
		return false
	}
	return !unicode.In(r, unicode.Prepended_Concatenation_Mark, unicode.White_Space)
}

// Readable returns a text as a reader sees it. It leaves out the characters
// that DefaultIgnorable reports, writes the hyphens U+2010 and U+2011 as "-",
// and writes the dashes U+2015, U+2E3A, U+2E3B, and U+FE58 as an em dash.
// Letters are never folded.
func Readable(text string) string { return strings.Map(readableRune, text) }

// readableRune returns the character that stands for r in a readable text, or
// -1 for a character that is left out.
func readableRune(r rune) rune {
	switch r {
	case '\u2010', '\u2011':
		return '-'
	case '\u2015', '\u2E3A', '\u2E3B', '\uFE58':
		return '—'
	}
	if DefaultIgnorable(r) {
		return -1
	}
	return r
}

// Readable returns the mapped text as Readable gives it, and the characters
// that were left out. A character left out right after a visible one joins the
// origin of that one, so evidence on a word covers a character hidden in it.
// A text without one origin per byte is returned as it is.
func (m MappedText) Readable() (MappedText, []Hidden) {
	if len(m.Text) != len(m.Map) || !strings.ContainsFunc(m.Text, func(r rune) bool { return readableRune(r) != r }) {
		return m, nil
	}
	var hidden []Hidden
	reader := readableText{origins: make([]Span, 0, len(m.Map))}
	for at, size := 0, 0; at < len(m.Text); at += size {
		var r rune
		r, size = utf8.DecodeRuneInString(m.Text[at:])
		origins := m.Map[at : at+size]
		switch folded := readableRune(r); folded {
		case r:
			reader.add(m.Text[at:at+size], origins)
			reader.owned = r != 0 && !unicode.IsSpace(r)
		case -1:
			span := Bounds(origins)
			hidden = append(hidden, Hidden{Rune: r, At: reader.text.Len(), Span: span})
			reader.extend(span)
		default:
			text, span := string(folded), Bounds(origins)
			reader.add(text, repeated(span, len(text)))
			reader.owned = true
		}
	}
	return MappedText{Text: reader.text.String(), Map: reader.origins}, hidden
}

// readableText accumulates a readable text. The last character starts at last,
// and owned says that a hidden character after it belongs to it: whitespace
// and a protected boundary own nothing.
type readableText struct {
	text    strings.Builder
	origins []Span
	last    int
	owned   bool
}

func (t *readableText) add(text string, origins []Span) {
	t.last = len(t.origins)
	t.text.WriteString(text)
	t.origins = append(t.origins, origins...)
}

// extend gives a hidden character that follows the last one without a gap to
// its origin.
func (t *readableText) extend(span Span) {
	if !t.owned || t.origins[len(t.origins)-1].End != span.Start {
		return
	}
	whole := Span{Start: t.origins[t.last].Start, End: span.End}
	for i := t.last; i < len(t.origins); i++ {
		t.origins[i] = whole
	}
}

func repeated(span Span, count int) []Span {
	result := make([]Span, count)
	for i := range result {
		result[i] = span
	}
	return result
}
