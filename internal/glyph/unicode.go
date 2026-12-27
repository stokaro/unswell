package glyph

import "unicode"

// DefaultIgnorable implements Default_Ignorable_Code_Point using Go's
// Unicode tables and the exclusions defined in DerivedCoreProperties.txt.
func DefaultIgnorable(r rune) bool {
	if r < 0xAD {
		return false
	}
	return unicode.In(r, unicode.Cf, unicode.Other_Default_Ignorable_Code_Point, unicode.Variation_Selector) &&
		!unicode.In(r, unicode.White_Space, unicode.Prepended_Concatenation_Mark) &&
		(r < 0x13430 || r > 0x13440) && (r < 0xFFF9 || r > 0xFFFB)
}

// EmDash reports whether r counts as one em dash in prose.
func EmDash(r rune) bool {
	switch r {
	case '—', '\u2015', '\u2e3a', '\u2e3b', '\ufe58':
		return true
	}
	return false
}

// ProsePunctuation returns the analysis form of dash and hyphen variants.
func ProsePunctuation(r rune) rune {
	if EmDash(r) {
		return '—'
	}
	switch r {
	case '\u2010', '\u2011':
		return '-'
	}
	return r
}
