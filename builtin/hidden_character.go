package builtin

import (
	"context"
	"fmt"
	"sort"
	"strings"
	"unicode"

	"golang.org/x/text/unicode/runenames"

	"github.com/stokaro/unswell/document"
	"github.com/stokaro/unswell/internal/glyph"
	"github.com/stokaro/unswell/rule"
)

func hiddenCharacterDescriptor() rule.Descriptor {
	d := descriptor("format.hidden-character", "Check unexpected Unicode characters in prose.", "readability", "sentence", 0)
	d.Description = "Reports unexpected default-ignorable characters, fullwidth Latin letters, and single-letter " +
		"Greek or Cyrillic look-alikes in otherwise Latin words."
	d.Limitations = "Checks extracted prose, including decoded entities. It leaves out protected code and URLs, " +
		"non-Latin prose blocks, conventional emoji sequences and script joiners, direction marks in right-to-left " +
		"blocks, and a file-leading byte order mark. Mixed-script words can be intentional. " +
		"This rule supplies a diagnostic without a replacement or a page-index signal."
	d.Examples = []rule.Example{
		{Text: "The client sends a re\u200bquest.", Match: true},
		{Text: "The client sends a requ\u0435st.", Match: true},
		{Text: "The client sends a request in 10\u00a0ms."},
	}
	for i := range d.Examples {
		d.Examples[i].Config = "version: 1\nrules:\n  format.hidden-character: {enabled: true}\n"
	}
	return d
}

func hiddenCharacters(ctx context.Context, view rule.View, emit rule.Emitter) error {
	m := newEditorialMatcher(ctx, view)
	for _, block := range view.Document.Blocks {
		if block.Excluded || len(block.Sentences) == 0 {
			continue
		}
		raw := block.MappedText
		if block.OriginalProse != nil {
			raw = *block.OriginalProse
		}
		if !strings.ContainsFunc(raw.Text, hiddenCandidate) {
			continue
		}
		if err := scanHiddenBlock(m, block, raw, emit); err != nil {
			return err
		}
	}
	return ctx.Err()
}

func scanHiddenBlock(m *editorialMatcher, block document.Block, raw document.MappedText, emit rule.Emitter) error {
	chars, rtl, err := hiddenBlockRunes(m, raw.Text)
	if err != nil {
		return err
	}
	for start := 0; start < len(chars); {
		if chars[start].value == '\U0001F3F4' {
			if end := flagTagEnd(chars, start); end > start {
				start = end
				continue
			}
		}
		end := hiddenWordEnd(chars, start)
		present := unexpectedRunes(raw, chars, start, end, rtl)
		if len(present) > 0 {
			if err := emitHiddenWord(block, raw, chars, start, end, present, emit); err != nil {
				return err
			}
		}
		start = end
	}
	return nil
}

func hiddenBlockRunes(m *editorialMatcher, text string) ([]proseRune, bool, error) {
	var chars []proseRune
	rtl := false
	for at, r := range text {
		if err := m.spend(); err != nil {
			return nil, false, err
		}
		chars = append(chars, proseRune{value: r, at: at})
		rtl = rtl || rightToLeft(r)
	}
	return chars, rtl, nil
}

func hiddenWordEnd(chars []proseRune, start int) int {
	end := start + 1
	if hiddenWordPart(chars[start].value) {
		for end < len(chars) && hiddenWordPart(chars[end].value) {
			end++
		}
	}
	return end
}

func hiddenWordPart(r rune) bool {
	return unicode.IsLetter(r) || unicode.IsDigit(r) || unicode.IsMark(r) || glyph.DefaultIgnorable(r)
}

func hiddenCandidate(r rune) bool {
	return glyph.DefaultIgnorable(r) || fullwidthLatin(r) || latinLookalike(r)
}

func fullwidthLatin(r rune) bool {
	return r >= 0xFF21 && r <= 0xFF3A || r >= 0xFF41 && r <= 0xFF5A
}

// Single Greek and Cyrillic letters whose UTS #39 confusable skeleton is a
// single ASCII Latin letter, from Unicode 16.0 confusables.txt.
func latinLookalike(r rune) bool {
	const greek = "αΑΒϲϹΕϜΗιιͺϳͿΚΙΜϺΝοσΟρϱΡᴦΤυνΧγΥϒΖ"
	const cyrillic = "аАЬВсСԁеҽЕԌһНіꙇӏјЈКІӀМоОрРԛгѕЅТѵѴѡԝԜхХуүУҮ"
	return r >= 0x0370 && (strings.ContainsRune(greek, r) || strings.ContainsRune(cyrillic, r))
}

func unexpectedRunes(raw document.MappedText, chars []proseRune, start, end int, rtl bool) []rune {
	word := chars[start:end]
	mixed := mixedLatinWord(word)
	var found []rune
	for i, char := range word {
		r := char.value
		fileStart := raw.Map[char.at] == (document.Span{End: len("\uFEFF")})
		ignored := glyph.DefaultIgnorable(r) && !ordinaryIgnorable(chars, start+i, rtl, fileStart)
		if ignored || fullwidthLatin(r) || mixed && latinLookalike(r) {
			found = append(found, r)
		}
	}
	return found
}

func mixedLatinWord(word []proseRune) bool {
	latin := false
	for _, char := range word {
		r := char.value
		switch {
		case unicode.Is(unicode.Latin, r):
			latin = true
		case unicode.IsLetter(r) && !latinLookalike(r):
			return false
		}
	}
	return latin
}

func emitHiddenWord(block document.Block, raw document.MappedText, chars []proseRune,
	start, end int, unexpected []rune, emit rule.Emitter,
) error {
	left, right := chars[start].at, len(raw.Text)
	if end < len(chars) {
		right = chars[end].at
	}
	spans := raw.Spans(left, right)
	bounds := document.Bounds(spans)
	index := sort.Search(len(block.Sentences), func(i int) bool {
		return block.Sentences[i].Span.End > bounds.Start
	})
	sentence := block.Sentences[min(index, len(block.Sentences)-1)]
	message := hiddenMessage(raw.Text[left:right], unexpected)
	return emit.Emit(rule.Evidence{Kind: "exact", Activation: 1000, Message: message,
		Occurrences: []rule.Occurrence{{BlockID: block.ID, SentenceID: sentence.ID, Spans: spans}}})
}

func hiddenMessage(word string, unexpected []rune) string {
	names := make([]string, 0, len(unexpected))
	seen := make(map[rune]bool)
	for _, r := range unexpected {
		if seen[r] {
			continue
		}
		seen[r] = true
		name := runenames.Name(r)
		if name == "" {
			name = "UNASSIGNED"
		}
		names = append(names, fmt.Sprintf("U+%04X %s", r, name))
	}
	visible := strings.Map(func(r rune) rune {
		if glyph.DefaultIgnorable(r) {
			return -1
		}
		return r
	}, word)
	if visible == "" {
		return "Check " + strings.Join(names, ", ") + " in prose."
	}
	return fmt.Sprintf("Check %s in %q.", strings.Join(names, ", "), visible)
}
