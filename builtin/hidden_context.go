package builtin

import (
	"slices"
	"unicode"

	"golang.org/x/text/unicode/bidi"

	"github.com/stokaro/unswell/internal/glyph"
)

type proseRune struct {
	value rune
	at    int
}

func rightToLeft(r rune) bool {
	props, _ := bidi.LookupRune(r)
	return props.Class() == bidi.R || props.Class() == bidi.AL
}

func ordinaryIgnorable(chars []proseRune, i int, rtl, fileStart bool) bool {
	r := chars[i].value
	switch r {
	case '\uFEFF':
		return fileStart
	case '\u061C', '\u200E', '\u200F', '\u202A', '\u202B', '\u202C', '\u202D', '\u202E',
		'\u2066', '\u2067', '\u2068', '\u2069':
		return rtl
	case '\u200C', '\u200D':
		return scriptJoiner(chars, i) || (r == '\u200D' && emojiJoiner(chars, i))
	case '\uFE0E', '\uFE0F':
		return emojiSelector(chars, i)
	}
	return false
}

func scriptJoiner(chars []proseRune, i int) bool {
	left, right := i-1, i+1
	for left >= 0 && unicode.IsMark(chars[left].value) && !glyph.DefaultIgnorable(chars[left].value) {
		left--
	}
	if left < 0 || right == len(chars) {
		return false
	}
	before, after := chars[left].value, chars[right].value
	if !unicode.IsLetter(before) || !unicode.IsLetter(after) {
		return false
	}
	return slices.ContainsFunc([]*unicode.RangeTable{
		unicode.Arabic, unicode.Syriac, unicode.Thaana, unicode.Nko, unicode.Mandaic, unicode.Mongolian,
		unicode.Devanagari, unicode.Bengali, unicode.Gujarati, unicode.Gurmukhi, unicode.Kannada,
		unicode.Malayalam, unicode.Oriya, unicode.Sinhala, unicode.Tamil, unicode.Telugu,
	}, func(script *unicode.RangeTable) bool {
		return unicode.Is(script, before) && unicode.Is(script, after)
	})
}

func emojiJoiner(chars []proseRune, i int) bool {
	if i == 0 || i+1 == len(chars) || !glyph.EmojiBase(chars[i+1].value) {
		return false
	}
	left := i - 1
	if modifier := chars[left].value; modifier >= 0x1F3FB && modifier <= 0x1F3FF {
		left--
	}
	if left >= 0 && chars[left].value == '\uFE0F' {
		left--
	}
	return left >= 0 && glyph.EmojiBase(chars[left].value)
}

func emojiSelector(chars []proseRune, i int) bool {
	if i == 0 {
		return false
	}
	before := chars[i-1].value
	return glyph.EmojiBase(before) ||
		(i+1 < len(chars) && chars[i+1].value == '\u20E3' &&
			(before >= '0' && before <= '9' || before == '#' || before == '*'))
}

// flagTagEnd returns the index after a complete subdivision flag sequence,
// or the starting index if the black flag has no complete tag sequence.
func flagTagEnd(chars []proseRune, start int) int {
	i := start + 1
	for i < len(chars) {
		r := chars[i].value
		if (r < 0xE0061 || r > 0xE007A) && (r < 0xE0030 || r > 0xE0039) {
			break
		}
		i++
	}
	if i > start+1 && i < len(chars) && chars[i].value == 0xE007F {
		return i + 1
	}
	return start
}
