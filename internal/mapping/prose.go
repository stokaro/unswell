package mapping

import (
	"strings"
	"unicode"
	"unicode/utf8"

	"github.com/stokaro/unswell/document"
	"github.com/stokaro/unswell/internal/glyph"
)

// NormalizeProse removes default-ignorable characters and folds dash and hyphen
// variants. Deleted bytes extend the adjacent mapped rune when contiguous.
func NormalizeProse(source document.MappedText) document.MappedText {
	if !strings.ContainsFunc(source.Text, func(r rune) bool {
		return glyph.ProsePunctuation(r) != r || glyph.DefaultIgnorable(r)
	}) {
		return source
	}
	var text strings.Builder
	text.Grow(len(source.Text))
	offsets := make([]document.Span, 0, len(source.Map))
	var pending document.Span
	var previous rune
	previousAt := 0
	for at, r := range source.Text {
		size := utf8.RuneLen(r)
		span := document.Span{Start: source.Map[at].Start, End: source.Map[at+size-1].End}
		if glyph.DefaultIgnorable(r) {
			pending = carryIgnored(offsets[previousAt:], previous, pending, span)
			continue
		}
		if r != 0 && pending.End == span.Start && pending.End > 0 {
			span.Start = pending.Start
		}
		pending = document.Span{}
		previous, previousAt = r, len(offsets)
		folded := glyph.ProsePunctuation(r)
		text.WriteRune(folded)
		for range utf8.RuneLen(folded) {
			offsets = append(offsets, span)
		}
	}
	return document.MappedText{Text: text.String(), Map: offsets}
}

// carryIgnored keeps only contiguous source bytes. Pending bytes can bind to
// the following rune when the previous rune is a space or protected marker.
func carryIgnored(previous []document.Span, r rune, pending, ignored document.Span) document.Span {
	if r != 0 && !unicode.IsSpace(r) && previous[0].End == ignored.Start {
		for i := range previous {
			previous[i].End = ignored.End
		}
		return document.Span{}
	}
	if pending.End == ignored.Start && pending.End > 0 {
		ignored.Start = pending.Start
	}
	return ignored
}
