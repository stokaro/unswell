package unswell

import (
	_ "embed"
	"slices"
	"strings"

	"github.com/stokaro/unswell/document"
)

// The vocabulary contains the expressions selected in the development
// study linked from docs/style-markers.md. Each row has a family and a
// lowercase expression. See make check-style-markers for the selection audit.
//
//go:embed style_vocabulary.tsv
var styleVocabulary string

var articlePhrases, styleModifiers = indexStyleVocabulary()

type articlePhrase struct {
	text        string
	attribution bool
}

func indexStyleVocabulary() (map[string][]articlePhrase, map[string]bool) {
	index := make(map[string][]articlePhrase)
	modifiers := make(map[string]bool)
	for row := range strings.SplitSeq(strings.TrimSpace(styleVocabulary), "\n") {
		group, text, _ := strings.Cut(strings.TrimSuffix(row, "\r"), "\t")
		if group == "modifier" {
			modifiers[text] = true
			continue
		}
		first, _, _ := strings.Cut(text, " ")
		index[first] = append(index[first], articlePhrase{text, group == "attribution"})
	}
	return index, modifiers
}

type articleWindow struct {
	phrase articlePhrase
	spans  []document.Span
	gap    int
}

// Keep a single preceding phrase in this paragraph. Never bridge code or
// count repeated occurrences of one expression as independent evidence.
func (s *markerScan) article(b *document.Block, window *articleWindow, tokens []document.Token) {
	for i := 0; i < len(tokens); i++ {
		t := tokens[i]
		if t.Protected {
			*window = articleWindow{}
		}
		if !t.Word || t.Protected {
			continue
		}
		phrase, n := phraseAt(b.Text, tokens[i:])
		if n == 0 {
			window.gap++
			continue
		}
		i += n - 1
		spans := b.Spans(t.Start, tokens[i].End)
		if len(window.spans) > 0 && window.gap <= 64 && phrase.text != window.phrase.text {
			s.articlePair(*window, phrase, spans)
			*window = articleWindow{}
		} else {
			*window = articleWindow{phrase: phrase, spans: spans}
		}
	}
}

func phraseAt(text string, tokens []document.Token) (articlePhrase, int) {
	for _, phrase := range articlePhrases[tokens[0].Normal] {
		n := strings.Count(phrase.text, " ") + 1
		if n > len(tokens) {
			continue
		}
		span := document.Span{Start: tokens[0].Start, End: tokens[n-1].End}
		if span.Valid(len(text)) && strings.EqualFold(text[span.Start:span.End], phrase.text) {
			return phrase, n
		}
	}
	return articlePhrase{}, 0
}

func (s *markerScan) articlePair(left articleWindow, right articlePhrase, spans []document.Span) {
	both := slices.Concat(left.spans, spans)
	if left.phrase.attribution && right.attribution {
		s.add("attribution-cluster", "Nearby reporting phrases were common in rewritten articles. Check the attribution.", both)
		return
	}
	s.add("article-framing", "These nearby phrases frame an event or its significance. Check what each adds to the facts.", both)
}
