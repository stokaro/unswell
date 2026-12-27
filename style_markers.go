package unswell

import (
	"context"
	"regexp"
	"slices"
	"strings"

	"github.com/stokaro/unswell/document"
)

// StyleMarker locates a recurring writing pattern. It carries no score,
// authorship judgment, edit, or gate decision. Location.Segments identifies
// exactly what to highlight, including separate words in a cluster.
type StyleMarker struct {
	Kind     string   `json:"kind"`
	Message  string   `json:"message"`
	Location Location `json:"location"`
}

const maxStyleMarkers = 32

// A count on its own is insufficient. Look for an announced topic or question.
const countPreview = `(?:two|three|four|five|six|seven|eight|nine|ten|[2-9]|1[0-9]) ` +
	`(?:(?:key|important|quick|main) )?(?:(?:things|points) (?:you (?:should|need to|must) know|to (?:know|keep in mind|remember)|` +
	`worth (?:noting|mentioning))|questions (?:I (?:still )?have(?: left)?|(?:that )?remain|left to answer))`

var (
	replyOpening = regexp.MustCompile(`(?i)^(?:(?:of course|absolutely|certainly|sure|great question)[!,.]\s+` +
		`(?:here(?:['’]s| is| are)|let['’]s|I can)|I(?:['’]d| would) be happy to (?:help|explain|provide|assist)|` +
		`(?:OK(?:ay)?[,!]\s+)?let['’]s break (?:this|it|that) down)\b`)
	answerPreview = regexp.MustCompile(`(?i)^(?:here(?:['’]s| is) (?:a |an )?(?:(?:quick|brief|detailed|comprehensive|step-by-step) )?` +
		`(?:breakdown|overview|summary)\b|here are (?:some |a few |the )?(?:key|important) (?:takeaways|considerations|points)\b|` +
		`(?:key takeaways|the bottom line|why (?:this|it) matters)\s*[:?])`)
	numberPreview  = regexp.MustCompile(`(?i)^(?:(?:here|there) are (?:the )?|the )?` + countPreview + `\b`)
	rhetoricalTurn = regexp.MustCompile(`(?i)^(?:the (?:catch|result|twist|takeaway|upshot|good news|bottom line)|` +
		`why does (?:this|that|it) matter|(?:so,? )?what does (?:this|that) mean (?:for you|in practice))\?`)
	closingOffer = regexp.MustCompile(`(?i)^(?:would you like (?:me to|a (?:more )?(?:detailed|shorter|longer|step-by-step)|` +
		`to (?:explore|dive|delve|know more|learn more|see (?:a|an|more)))|(?:just )?let me know if you(?:['’]d like| want| need| have any)|` +
		`if you(?:['’]d like| want| prefer)[, ]+I (?:can|could)|feel free to (?:ask|let me know)|` +
		`is there (?:anything else|something specific) (?:you|I)|(?:I['’]d|I would) be happy to (?:help|elaborate|expand))\b`)
)

// These modifiers were selected on the development sample in the study
// linked from docs/style-markers.md. Repeating one word is insufficient.
var styleModifiers = strings.Fields("actionable compelling comprehensive crucial holistic impactful meaningful multifaceted " +
	"nuanced proactive profound robust seamless strategic tailored transformative unwavering")

type markerScan struct {
	doc   *document.Document
	found []StyleMarker
	err   error
}

func collectStyleMarkers(ctx context.Context, doc *document.Document, out *DocumentResult) error {
	if doc.Format != document.Markdown && doc.Format != document.MDX && doc.Format != document.Plain {
		return nil
	}
	scan := markerScan{doc: doc}
	for i := range doc.Blocks {
		if err := ctx.Err(); err != nil {
			return err
		}
		block := &doc.Blocks[i]
		if block.Excluded || block.Words == 0 {
			continue
		}
		scan.block(block, i == 0, i == len(doc.Blocks)-1)
		if scan.err != nil {
			return scan.err
		}
		if len(scan.found) > maxStyleMarkers {
			out.StyleMarkersTruncated = true
			break
		}
	}
	slices.SortStableFunc(scan.found, func(a, b StyleMarker) int { return a.Location.Span.Start - b.Location.Span.Start })
	out.StyleMarkers = scan.found[:min(len(scan.found), maxStyleMarkers)]
	return nil
}

func (s *markerScan) full() bool {
	return len(s.found) > maxStyleMarkers || s.err != nil
}

func (s *markerScan) add(kind, message string, spans []document.Span) {
	if s.full() || len(spans) == 0 {
		return
	}
	if spans[len(spans)-1].End-spans[0].Start > 2048 {
		return
	}
	loc, err := locate(s.doc, spans, false)
	if err != nil {
		s.err = err
		return
	}
	s.found = append(s.found, StyleMarker{Kind: kind, Message: message, Location: loc})
}

func (s *markerScan) block(b *document.Block, first, last bool) {
	switch b.Kind {
	case "list-item":
		s.labels(b)
	case "paragraph", "heading":
		var window articleWindow
		for i, sentence := range b.Sentences {
			if s.full() {
				break
			}
			if len(sentence.Tokens) == 0 {
				continue
			}
			start, end := sentence.Tokens[0].Start, sentence.Tokens[len(sentence.Tokens)-1].End
			if !(document.Span{Start: start, End: end}).Valid(len(b.Text)) {
				continue
			}
			s.prefix(b, start, end, first && i == 0, last && i >= len(b.Sentences)-2)
			s.modifiers(sentence)
			s.article(b, &window, sentence.Tokens)
		}
	}
}

func (s *markerScan) prefix(b *document.Block, start, end int, first, last bool) {
	text := b.Text[start:end]
	for _, entry := range []struct {
		enabled       bool
		input         string
		pattern       *regexp.Regexp
		kind, message string
	}{
		{last && b.Kind == "paragraph", text, closingOffer, "follow-up-offer",
			"The ending offers another turn in the conversation. Check whether the recipient needs that invitation."},
		{first, b.Text[start:], replyOpening, "reply-opening", "The opening announces a reply before giving it."},
		{true, text, numberPreview, "counted-preview", "The count introduces a generic promise or open questions."},
		{true, text, answerPreview, "answer-preview", "This phrase announces the shape of the answer."},
		{b.Kind == "paragraph", text, rhetoricalTurn, "rhetorical-turn", "A short question stages the next statement."},
	} {
		if !entry.enabled {
			continue
		}
		if at := entry.pattern.FindStringIndex(entry.input); at != nil {
			s.add(entry.kind, entry.message, b.Spans(start, start+at[1]))
			return
		}
	}
}

// modifiers reports each pair of distinct nearby modifiers only once.
// A protected token or a sentence boundary ends the window.
func (s *markerScan) modifiers(sentence document.Sentence) {
	var previous *document.Token
	distance := 0
	for i := range sentence.Tokens {
		t := &sentence.Tokens[i]
		if t.Protected {
			previous = nil
		}
		if t.Protected || !t.Word {
			continue
		}
		distance++
		if !slices.Contains(styleModifiers, t.Normal) {
			continue
		}
		if previous != nil && previous.Normal != t.Normal && distance <= 16 {
			s.add("modifier-cluster", "These modifiers were frequent in assistant replies. Check what each adds.",
				slices.Concat(previous.Spans, t.Spans))
			previous = nil
		} else {
			previous, distance = t, 0
		}
	}
}

// labels finds a sequence of three consecutive short bold labels in one
// list. A checkbox, plain item or nested list breaks the sequence.
func (s *markerScan) labels(b *document.Block) {
	if b.List == nil || b.List.Item != 1 || b.List.Items < 3 || b.ID+3 > len(s.doc.Blocks) {
		return
	}
	var spans []document.Span
	for i, item := range s.doc.Blocks[b.ID : b.ID+3] {
		if !simpleItem(item, b.List.ID, i+1) {
			return
		}
		span, ok := s.label(item)
		if !ok {
			return
		}
		spans = append(spans, span)
	}
	s.add("label-run", "Three consecutive list items lead with bold labels. Check whether the labels help scanning.", spans)
}

func (s *markerScan) label(item document.Block) (document.Span, bool) {
	found := boldLabelMarks(item, s.doc.Source)
	if len(found) == 0 {
		return document.Span{}, false
	}
	span := found[0].Span
	if span.End-span.Start > 64 || span.End > item.Span.End {
		return document.Span{}, false
	}
	label := string(s.doc.Source[span.Start+2 : span.End-2])
	colon := strings.HasSuffix(label, ":") || span.End < item.Span.End && s.doc.Source[span.End] == ':'
	return span, colon && !strings.ContainsAny(label, "`[]<>")
}

func simpleItem(item document.Block, id, ordinal int) bool {
	list := item.List
	return !item.Excluded && list != nil && list.ID == id && list.Item == ordinal && !list.Task && !list.Complex
}
