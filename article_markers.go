package unswell

import (
	"slices"
	"strings"

	"github.com/stokaro/unswell/document"
)

// These phrases had excess document frequency across both development
// domains. See the selection record linked from docs/style-markers.md.
var articlePhrases = indexPhrases(
	"emphasized|stated that|stating|expressed|clarified|noted that the|notes that|emphasizing|acknowledged that|acknowledges|"+
		"highlighted the|highlighted that|asserts|noting that|explained that|mentioned that|he stated|she stated",
	"additionally|despite this|this move|this approach|ranging from|aims to|commitment to|the importance of|could potentially|"+
		"resulting in|contributing to|anticipated to|to enhance|a comprehensive|a substantial|a significant|crucial for",
)

type articlePhrase struct {
	text        string
	attribution bool
}

func indexPhrases(attributions, framing string) map[string][]articlePhrase {
	index := make(map[string][]articlePhrase)
	for i, group := range []string{attributions, framing} {
		for text := range strings.SplitSeq(group, "|") {
			first, _, _ := strings.Cut(text, " ")
			index[first] = append(index[first], articlePhrase{text, i == 0})
		}
	}
	return index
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
