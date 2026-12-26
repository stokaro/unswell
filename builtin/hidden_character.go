package builtin

import (
	"cmp"
	"context"
	"fmt"
	"slices"
	"strings"
	"unicode"
	"unicode/utf8"

	"github.com/stokaro/unswell/document"
	"github.com/stokaro/unswell/internal/glyph"
	"github.com/stokaro/unswell/rule"
)

func hiddenCharacterRule() rule.Rule {
	d := descriptor("format.hidden-character",
		"Retype a word that holds a character the reader cannot see or cannot tell from a Latin letter.",
		"readability", "sentence", 0)
	d.Description = "Reports a word with a character that shows nothing on the page, such as a zero-width space, a soft hyphen, " +
		"a direction mark, a variation selector, or a tag character, and a word of Latin letters with a Cyrillic or Greek letter " +
		"that looks like a Latin one or with fullwidth Latin letters. The message names the code point, its Unicode name, and the word."
	d.Limitations = "A character that belongs to the text is not reported: a variation selector or a joiner after an emoji, " +
		"the tags of a flag, a variation selector after a Han or Mongolian character, a zero-width joiner or non-joiner between two letters " +
		"of a script that uses them, a direction mark in a block with right-to-left letters, and a byte order mark at the start of a file." +
		" No-break spaces and other Unicode spaces are ordinary typography. A word written wholly in Cyrillic or Greek letters," +
		" a look-alike letter of another script, and a small Greek letter other than omicron are not reported." +
		" Code and URLs are not read. A hidden character in a string literal can be deliberate; suppress or except it there." +
		" The rule says nothing about how the character got into the text or who wrote it."
	d.Defaults.Score = rule.Score{}
	d.Examples = []rule.Example{
		{Text: "It is impor\u200btant to close the connection.", Match: true},
		{Text: "It is imp\u043ertant to close the connection.", Match: true},
		{Text: "It is \uff4e\uff4f\uff54 important to close the connection.", Match: true},
		{Text: "Close the connection \u26a0\ufe0f after 10\u00a0\u03bcs."},
	}
	return check{d, hiddenCharacters}
}

// strangeWord is a word with the characters that make its reading differ from
// its text. hidden and letters are in text order.
type strangeWord struct {
	start, end int
	hidden     []document.Hidden
	letters    []rune
}

func hiddenCharacters(ctx context.Context, view rule.View, emit rule.Emitter) error {
	m := newEditorialMatcher(ctx, view)
	for _, block := range view.Document.Blocks {
		if block.Excluded || len(block.Sentences) == 0 {
			continue
		}
		words, err := strangeWords(m, block)
		if err != nil {
			return err
		}
		for _, word := range words {
			count := len(word.hidden) + len(word.letters)
			evidence := rule.Evidence{Kind: "exact", Activation: 1000, Message: word.message(block.Text),
				Occurrences: []rule.Occurrence{word.occurrence(block)},
				Metrics:     []rule.Metric{{Name: "hidden-characters", Value: float64(count), Unit: "characters", Onset: 0, Saturation: 1}}}
			if err := emit.Emit(evidence); err != nil {
				return err
			}
		}
	}
	return ctx.Err()
}

// strangeWords gathers the reported characters of a block by the word that
// holds them or stands next to them.
func strangeWords(m *editorialMatcher, block document.Block) ([]strangeWord, error) {
	found := make(map[int]*strangeWord)
	at := func(start, end int) *strangeWord {
		if found[start] == nil {
			found[start] = &strangeWord{start: start, end: end}
		}
		return found[start]
	}
	for _, hidden := range misplacedCharacters(block) {
		if err := m.spend(); err != nil {
			return nil, err
		}
		word := at(nearestWord(block.Text, hidden.At))
		word.hidden = append(word.hidden, hidden)
	}
	for start, end := range letterRuns(block.Text) {
		if err := m.spend(); err != nil {
			return nil, err
		}
		if letters := lookalikeLetters(block.Text[start:end]); len(letters) > 0 {
			word := at(nearestWord(block.Text, start))
			word.letters = append(word.letters, letters...)
		}
	}
	result := make([]strangeWord, 0, len(found))
	for _, word := range found {
		result = append(result, *word)
	}
	slices.SortFunc(result, func(a, b strangeWord) int { return cmp.Compare(a.start, b.start) })
	return result, nil
}

// misplacedCharacters returns the hidden characters of a block that do not
// belong to its text.
func misplacedCharacters(block document.Block) []document.Hidden {
	var result []document.Hidden
	for rest := block.Hidden; len(rest) > 0; {
		run := hiddenRun(rest)
		rest = rest[len(run):]
		if run[0].Rune == byteOrderMark && run[0].Span.Start == 0 {
			run = run[1:]
		}
		if len(run) > 0 {
			before, after := neighbors(block.Text, run[0].At)
			result = append(result, run[belongingPrefix(run, before, after):]...)
		}
	}
	if len(result) > 0 && strings.ContainsFunc(block.Text, rightToLeftLetter) {
		return slices.DeleteFunc(result, func(hidden document.Hidden) bool { return directionMark(hidden.Rune) })
	}
	return result
}

// hiddenRun returns the characters at the start of a list that stand at the
// same place in the text.
func hiddenRun(hidden []document.Hidden) []document.Hidden {
	if end := slices.IndexFunc(hidden, func(other document.Hidden) bool { return other.At != hidden[0].At }); end > 0 {
		return hidden[:end]
	}
	return hidden
}

// neighbors returns the visible characters on both sides of an offset, or zero
// at an edge of the text.
func neighbors(text string, at int) (before, after rune) {
	if at > 0 {
		before, _ = utf8.DecodeLastRuneInString(text[:at])
	}
	if at < len(text) {
		after, _ = utf8.DecodeRuneInString(text[at:])
	}
	return before, after
}

// belongingPrefix returns how many characters at the start of a run belong to
// the visible characters around it: a variation selector and a joiner after an
// emoji, the tags of a flag, the variation selector of a keycap or of a
// character with variants, and one joiner between two letters that it joins.
func belongingPrefix(run []document.Hidden, before, after rune) int {
	switch {
	case before == blackFlag:
		return flagTags(run)
	case glyph.Symbol(before):
		return prefix(run, emojiSelector) + prefix(run[prefix(run, emojiSelector):], isRune(zeroWidthJoiner))
	case after == combiningKeycap:
		return prefix(run, isRune(emojiPresentation))
	case unicode.In(before, unicode.Han, unicode.Mongolian) && prefix(run, variationSelector) == 1:
		return 1
	case joiningLetter(before) && joiningLetter(after):
		return prefix(run, func(r rune) bool { return r == zeroWidthJoiner || r == zeroWidthNonJoiner })
	}
	return 0
}

// prefix returns 1 when the first character of a run matches, and 0 otherwise.
func prefix(run []document.Hidden, match func(rune) bool) int {
	if len(run) > 0 && match(run[0].Rune) {
		return 1
	}
	return 0
}

func isRune(wanted rune) func(rune) bool { return func(r rune) bool { return r == wanted } }

func emojiSelector(r rune) bool { return r >= 0xFE00 && r <= 0xFE0F }

func variationSelector(r rune) bool { return unicode.Is(unicode.Variation_Selector, r) }

const (
	zeroWidthNonJoiner = 0x200C
	zeroWidthJoiner    = 0x200D
	combiningKeycap    = 0x20E3
	emojiPresentation  = 0xFE0F
	byteOrderMark      = 0xFEFF
	blackFlag          = 0x1F3F4
	cancelTag          = 0xE007F
)

// flagTags returns the length of a complete tag sequence, which names the
// subdivision of a flag. A pirate flag has a joiner instead.
func flagTags(run []document.Hidden) int {
	for i, hidden := range run {
		switch {
		case hidden.Rune == cancelTag && i > 0:
			return i + 1
		case i == 0 && (hidden.Rune == zeroWidthJoiner || hidden.Rune == emojiPresentation):
			return 1
		case hidden.Rune < 0xE0020 || hidden.Rune > 0xE007E:
			return 0
		}
	}
	return 0
}

// joiningLetter reports a letter or a vowel sign of a script in which a
// zero-width joiner or non-joiner changes how letters connect.
func joiningLetter(r rune) bool {
	return unicode.In(r, unicode.L, unicode.M) && unicode.In(r, unicode.Arabic, unicode.Syriac, unicode.Nko, unicode.Mandaic,
		unicode.Mongolian, unicode.Devanagari, unicode.Bengali, unicode.Gurmukhi, unicode.Gujarati, unicode.Oriya, unicode.Tamil,
		unicode.Telugu, unicode.Kannada, unicode.Malayalam, unicode.Sinhala, unicode.Khmer, unicode.Myanmar)
}

func rightToLeftLetter(r rune) bool {
	return r >= 0x0590 && unicode.IsLetter(r) &&
		unicode.In(r, unicode.Hebrew, unicode.Arabic, unicode.Syriac, unicode.Thaana, unicode.Nko, unicode.Adlam)
}

// directionMark reports a mark, an embedding, or an isolate of bidirectional
// text. The two overrides are left out: they show the letters of a word in
// another order than the text has them.
func directionMark(r rune) bool {
	return r == 0x061C || r == 0x200E || r == 0x200F || (r >= 0x202A && r <= 0x202C) || (r >= 0x2066 && r <= 0x2069)
}

// lookalikeLetters returns the letters of a run that only look Latin. A run
// with a Cyrillic or Greek letter that has no Latin look is a word of its own
// language or a formula, and so is a run without a Latin letter.
func lookalikeLetters(run string) []rune {
	var letters []rune
	latin := false
	for _, r := range run {
		switch {
		case glyph.Fullwidth(r):
			letters, latin = append(letters, r), true
		case glyph.Lookalike(r):
			letters = append(letters, r)
		case unicode.In(r, unicode.Cyrillic, unicode.Greek):
			return nil
		case unicode.Is(unicode.Latin, r):
			latin = true
		}
	}
	if !latin {
		return nil
	}
	return letters
}

// letterRuns yields the ranges of consecutive letters that hold a letter
// outside ASCII.
func letterRuns(text string) func(func(int, int) bool) {
	return func(yield func(int, int) bool) {
		start, plain := -1, true
		for at, r := range text + " " {
			if unicode.In(r, unicode.L, unicode.M) {
				if start < 0 {
					start, plain = at, true
				}
				plain = plain && r < utf8.RuneSelf
				continue
			}
			if start >= 0 && !plain && !yield(start, at) {
				return
			}
			start = -1
		}
	}
}

// nearestWord returns the range of the word that holds or touches an offset,
// or else of the next word, or else of the one before. In a text of symbols
// alone it falls back to any characters that show.
func nearestWord(text string, at int) (int, int) {
	visible := func(r rune) bool { return r != 0 && !unicode.IsSpace(r) }
	for _, belongs := range []func(rune) bool{wordRune, visible} {
		if start, end := around(text, at, belongs); start < end {
			return start, end
		}
		if next := strings.IndexFunc(text[at:], belongs); next >= 0 {
			return around(text, at+next, belongs)
		}
		if last := strings.LastIndexFunc(text[:at], belongs); last >= 0 {
			return around(text, last, belongs)
		}
	}
	return at, at
}

// around returns the range of the characters of one kind that holds or touches
// an offset. It is empty when none does.
func around(text string, at int, belongs func(rune) bool) (int, int) {
	start := len(strings.TrimRightFunc(text[:at], belongs))
	return start, len(text) - len(strings.TrimLeftFunc(text[at:], belongs))
}

func wordRune(r rune) bool {
	return r == '\'' || r == '’' || r == '-' || r == '_' || unicode.In(r, unicode.L, unicode.M, unicode.N)
}

// occurrence covers the word and the hidden characters beside it.
func (w strangeWord) occurrence(block document.Block) rule.Occurrence {
	spans := block.Spans(w.start, w.end)
	for _, hidden := range w.hidden {
		spans = append(spans, hidden.Span)
	}
	slices.SortFunc(spans, func(a, b document.Span) int { return cmp.Or(cmp.Compare(a.Start, b.Start), cmp.Compare(a.End, b.End)) })
	merged := spans[:1]
	for _, span := range spans[1:] {
		last := &merged[len(merged)-1]
		if span.Start <= last.End {
			last.End = max(last.End, span.End)
			continue
		}
		merged = append(merged, span)
	}
	return rule.Occurrence{BlockID: block.ID, SentenceID: sentenceAt(block, w.start), Spans: merged}
}

// sentenceAt returns the sentence that holds an offset of the block text, or
// the nearest one before it.
func sentenceAt(block document.Block, at int) int {
	id := block.Sentences[0].ID
	for _, sentence := range block.Sentences {
		if len(sentence.Tokens) == 0 || sentence.Tokens[0].Start > at {
			break
		}
		id = sentence.ID
	}
	return id
}

// Bounds of a message.
const (
	maxNamedCharacters = 3
	maxShownWordRunes  = 40
)

func (w strangeWord) message(text string) string {
	word := []rune(text[w.start:w.end])
	if len(word) > maxShownWordRunes {
		word = append(word[:maxShownWordRunes], '…')
	}
	var parts []string
	if len(w.hidden) > 0 {
		runes := make([]rune, 0, len(w.hidden))
		for _, hidden := range w.hidden {
			runes = append(runes, hidden.Rune)
		}
		parts = append(parts, fmt.Sprintf("Delete %s %s %q; a reader does not see it.", characterNames(runes), w.place(), string(word)))
	}
	if len(w.letters) > 0 {
		parts = append(parts, fmt.Sprintf("Type plain Latin letters in %q; it holds %s.", string(word), characterNames(w.letters)))
	}
	return strings.Join(parts, " ")
}

// place says where the hidden characters stand against the word.
func (w strangeWord) place() string {
	switch {
	case w.hidden[len(w.hidden)-1].At <= w.start:
		return "before"
	case w.hidden[0].At >= w.end:
		return "after"
	}
	return "in"
}

// characterNames lists the distinct characters of a word by code point and
// Unicode name.
func characterNames(runes []rune) string {
	var names []string
	for i, r := range runes {
		if slices.Contains(runes[:i], r) {
			continue
		}
		name := fmt.Sprintf("U+%04X", r)
		if known := glyph.Name(r); known != "" {
			name += " " + known
		}
		names = append(names, name)
	}
	if more := len(names) - maxNamedCharacters; more > 0 {
		names = append(names[:maxNamedCharacters], fmt.Sprintf("%d more", more))
	}
	if len(names) == 1 {
		return names[0]
	}
	return strings.Join(names[:len(names)-1], ", ") + " and " + names[len(names)-1]
}
