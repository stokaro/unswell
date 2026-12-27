package wording

import (
	"regexp"
	"strings"
	"unicode"

	"github.com/stokaro/unswell/document"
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
	token              int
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
	read, ok := n.Read(doc)
	return read.Logit, ok
}

// Reading holds the page mean and the exact positions used to compute it.
// A position can see up to two neighbors on either side, including boundaries.
type Reading struct {
	Logit     float64
	Sentences []Sentence
}

// Sentence maps positions back to token indices. Values excludes the synthetic
// sentence boundary, which stays in the page mean.
type Sentence struct {
	Block, Index int
	Tokens       []int
	Values       []float32
}

// Read computes the logit and retains its local evidence in one forward pass.
// Table cells and emoji have no positions. Only a scored prefix can be shown.
func (n *Network) Read(doc document.Document) (Reading, bool) {
	sequence, parts := n.positions(doc)
	result := Reading{Sentences: parts}
	if len(sequence) == 0 {
		return Reading{}, false
	}
	values := make([]float32, len(sequence))
	result.Logit = n.mean(sequence, values)
	for i := range result.Sentences {
		part := &result.Sentences[i]
		n := len(part.Tokens) + 1
		part.Values, values = values[1:n:n], values[n:]
	}
	return result, true
}

func (n *Network) positions(doc document.Document) ([]position, []Sentence) {
	var sequence []position
	var parts []Sentence
	for bi, block := range doc.Blocks {
		if block.Excluded || block.Kind == "table-cell" {
			continue
		}
		for si, sentence := range block.Sentences {
			from := len(sequence)
			sequence = n.appendSentence(sequence, sentence)
			if len(sequence) == from {
				continue
			}
			part := Sentence{Block: bi, Index: si, Tokens: make([]int, len(sequence)-from-1)}
			for i, pos := range sequence[from+1:] {
				part.Tokens[i] = pos.token
			}
			parts = append(parts, part)
			if len(sequence) == maxPositions {
				return sequence, parts
			}
		}
	}
	return sequence, parts
}

// appendSentence adds a boundary and the tokens of one sentence. A sentence
// of emoji alone adds nothing.
func (n *Network) appendSentence(result []position, sentence document.Sentence) []position {
	opened := false
	for ti, token := range sentence.Tokens {
		item, ok := n.position(token)
		if !ok {
			continue
		}
		if !opened {
			result, opened = append(result, position{word: boundaryWord, tag: boundaryTag}), true
		}
		if len(result) == maxPositions {
			break
		}
		item.token = ti
		result = append(result, item)
		if len(result) == maxPositions {
			break
		}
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
