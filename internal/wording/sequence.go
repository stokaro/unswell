package wording

import (
	"regexp"
	"slices"
	"strings"
	"unicode"
	"unicode/utf8"

	"github.com/stokaro/unswell/document"
	"github.com/stokaro/unswell/internal/glyph"
)

// Ids of the word channel. A word outside the list is read as its part of
// speech: firstTagWord plus the id of its tag.
const (
	codeWord     = 1
	numberWord   = 2
	boundaryWord = 10
	firstTagWord = 11
	firstWord    = firstTagWord + tagCount
	boundaryTag  = tagCount
)

// maxPositions bounds the work on one page.
const maxPositions = 20_000

// position is one token as the network reads it.
type position struct {
	word, tag, capital int
}

// tagNames are the Penn tags of the engine in the order of their ids, which
// start at one. Id zero is any other tag.
var tagNames = strings.Fields("NN NNP DT JJ IN NNS , . VBZ CC RB VB CD : VBN PRP VBP ) ( VBG TO VBD PRP$ MD WRB POS WDT FW WP JJR RP " +
	"JJS $ - EX RBR UH NNPS -NONE- SYM WP$ PDT '' RBS # LS ``")

var tagNumbers = func() map[string]int {
	result := make(map[string]int, len(tagNames))
	for index, name := range tagNames {
		result[name] = index + 1
	}
	return result
}()

var numberToken = regexp.MustCompile(`^[+\-~≈<>=]*\$?\p{Nd}[\p{Nd}.,:/x×%kKmMbBsS+\-]*$`)

// Score reads the running text, headings, and list items of a document with
// part-of-speech tags. The result is a logit: higher is closer to the pages
// that models wrote. It reports false for a document without such a token.
func (n *Network) Score(doc document.Document) (float64, bool) {
	sequence := n.sequence(doc)
	if len(sequence) == 0 {
		return 0, false
	}
	return n.mean(sequence), true
}

// sequence lists the tokens of a page, with one boundary before each sentence.
// Table cells are left out, and so are emoji: the index counts them elsewhere.
func (n *Network) sequence(doc document.Document) []position {
	var result []position
	for _, block := range doc.Blocks {
		if block.Excluded || block.Kind == "table-cell" {
			continue
		}
		emoji := emojiEnds(block)
		for _, sentence := range block.Sentences {
			result = n.appendSentence(result, sentence, emoji)
			if len(result) >= maxPositions {
				return result[:maxPositions]
			}
		}
	}
	return result
}

// emojiEnds returns the offsets in the text of a block at which a character
// with a hidden emoji selector or joiner ends. The selector turns a character
// such as an information sign or a digit in a keycap into an emoji.
func emojiEnds(block document.Block) []int {
	var ends []int
	for _, hidden := range block.Hidden {
		if hidden.At == 0 {
			continue
		}
		before, _ := utf8.DecodeLastRuneInString(block.Text[:hidden.At])
		after, _ := utf8.DecodeRuneInString(block.Text[hidden.At:])
		if (hidden.Rune == 0xFE0F || hidden.Rune == 0x200D) && (glyph.Symbol(before) || after == combiningKeycap) {
			ends = append(ends, hidden.At)
		}
	}
	return ends
}

const combiningKeycap = 0x20E3

// appendSentence adds a boundary and the tokens of one sentence. A sentence
// of emoji alone adds nothing.
func (n *Network) appendSentence(result []position, sentence document.Sentence, emoji []int) []position {
	opened := false
	for _, token := range sentence.Tokens {
		item, ok := n.position(token)
		if !ok || slices.ContainsFunc(emoji, func(end int) bool { return token.Start < end && end <= token.End }) {
			continue
		}
		if !opened {
			result, opened = append(result, position{word: boundaryWord, tag: boundaryTag}), true
		}
		result = append(result, item)
	}
	return result
}

// position reads one token. It reports false for an emoji.
func (n *Network) position(token document.Token) (position, bool) {
	tag := tagNumbers[token.Tag]
	item := position{word: firstTagWord + tag, tag: tag, capital: capitalClass(token.Text)}
	switch {
	case token.Protected:
		item.word = codeWord
	case strings.Contains(token.Text, "—"):
		// An em dash reads as a comma, by its word and by its tag, so it says
		// nothing of its own here.
		item.word, item.tag = firstWord+n.ranks[","], tagNumbers[","]
	case strings.ContainsAny(token.Text, "→⇒"):
	case strings.ContainsFunc(token.Text, pictograph):
		return position{}, false
	case numberToken.MatchString(token.Text):
		item.word = numberWord
	default:
		if rank, ok := n.ranks[strings.ToLower(token.Text)]; ok {
			item.word = firstWord + rank
		}
	}
	return item, true
}

// pictograph is wider than glyph.Pictograph: the network was fitted without
// any emoji, check mark, box, or arrow symbol.
func pictograph(r rune) bool { return unicode.Is(pictographs, r) }

var pictographs = &unicode.RangeTable{
	R16: []unicode.Range16{
		{Lo: 0x200D, Hi: 0x200D, Stride: 1}, {Lo: 0x2190, Hi: 0x21FF, Stride: 1}, {Lo: 0x2300, Hi: 0x23FF, Stride: 1},
		{Lo: 0x25A0, Hi: 0x27BF, Stride: 1}, {Lo: 0x2B00, Hi: 0x2BFF, Stride: 1}, {Lo: 0xFE0F, Hi: 0xFE0F, Stride: 1},
	},
	R32: []unicode.Range32{{Lo: 0x1F000, Hi: 0x1FAFF, Stride: 1}},
}

// Classes of capitalization.
const (
	lowerCase = iota
	initialCapital
	allCapitals
	mixedCase
)

// capitalClass reads the capitals of a token that starts with a letter.
func capitalClass(text string) int {
	runes := []rune(text)
	if len(runes) == 0 || !unicode.IsLetter(runes[0]) || isLower(runes) {
		return lowerCase
	}
	switch {
	case len(runes) > 1 && isUpper(runes):
		return allCapitals
	case unicode.IsUpper(runes[0]) && isLower(runes[1:]):
		return initialCapital
	}
	return mixedCase
}

// isLower reports text with a lower-case letter and no upper-case one.
func isLower(runes []rune) bool { return onlyCase(runes, unicode.IsLower, unicode.IsUpper) }

// isUpper reports text with an upper-case letter and no lower-case one.
func isUpper(runes []rune) bool { return onlyCase(runes, unicode.IsUpper, unicode.IsLower) }

func onlyCase(runes []rune, wanted, other func(rune) bool) bool {
	found := false
	for _, r := range runes {
		if other(r) || unicode.IsTitle(r) {
			return false
		}
		found = found || wanted(r)
	}
	return found
}
