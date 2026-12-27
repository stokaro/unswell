package unswell

import (
	"bytes"
	"regexp"
	"slices"
	"strings"

	"github.com/stokaro/unswell/document"
)

var (
	articleTransition = regexp.MustCompile(`(?i)^(?:however|additionally|moreover|furthermore|meanwhile|notably|` +
		`despite this|despite these (?:challenges|concerns)|in addition|in contrast|as a result|in response|` +
		`overall|ultimately|for now|in conclusion|in summary),`)
	significanceFrame = regexp.MustCompile(`(?i)\b(?:highlights?|underscores?|illustrates?|stresses) the ` +
		`(?:importance of|need for|significance of|value of|role of|challenges of|complexity of|` +
		`growing (?:importance|demand|concern)|ongoing (?:debate|challenges|concerns))\b`)
)

type transitionWindow struct {
	opener string
	spans  []document.Span
	age    int
}

// Continue across a paragraph break only when the source between blocks
// is whitespace. Markdown can omit whole regions, including fenced code.
func (s *markerScan) beginParagraph(i int) bool {
	b := &s.doc.Blocks[i]
	if b.Excluded || b.Kind != "paragraph" || b.Words == 0 || strings.IndexByte(b.Text, 0) >= 0 {
		s.transition = transitionWindow{}
		return false
	}
	if i > 0 && len(s.transition.spans) > 0 {
		gap := document.Span{Start: s.doc.Blocks[i-1].Span.End, End: b.Span.Start}
		if gap.Start != gap.End && (!gap.Valid(len(s.doc.Source)) || len(bytes.TrimSpace(s.doc.Source[gap.Start:gap.End])) > 0) {
			s.transition = transitionWindow{}
		}
	}
	return true
}

func (s *markerScan) articleSentence(b *document.Block, start, end int, tokens []document.Token) {
	for _, token := range tokens {
		if token.Protected {
			s.transition = transitionWindow{}
			return
		}
	}
	text := b.Text[start:end]
	if at := significanceFrame.FindStringIndex(text); at != nil {
		s.add("significance-frame", "This phrase introduces an interpretation of the facts. Check what supports it.",
			b.Spans(start+at[0], start+at[1]))
	}
	s.transition.age++
	opener := articleTransition.FindString(text)
	if opener == "" {
		return
	}
	spans := b.Spans(start, start+len(opener)-1)
	prev := s.transition
	if len(prev.spans) > 0 && prev.age <= 3 && !strings.EqualFold(prev.opener, opener) {
		s.add("transition-pair", "Two nearby sentences open with transitions. Check how the statements connect.",
			slices.Concat(prev.spans, spans))
		s.transition = transitionWindow{}
		return
	}
	s.transition = transitionWindow{opener: opener, spans: spans}
}
