package unswell_test

import (
	"strings"
	"testing"
	"unicode/utf8"

	qt "github.com/frankban/quicktest"

	"github.com/stokaro/unswell"
	"github.com/stokaro/unswell/document"
)

func TestWordingHighlights(t *testing.T) {
	c := qt.New(t)
	source := "# Résumé 🚀\r\n\r\n<Note>\r\n\r\n" + assistantProse + "\r\n\r\n</Note>\r\n\r\n" +
		"`secret`\n\n~~~text\n" + assistantProse + "\n~~~\n"
	index := aiSounding(c, t, "doc.mdx", document.MDX, source)
	c.Assert(index.Reading(unswell.AIReadingWording) >= 40, qt.IsTrue)
	c.Assert(len(index.WordingHighlights) > 0 && len(index.WordingHighlights) <= 3, qt.IsTrue)
	seen := map[string]bool{}
	for _, h := range index.WordingHighlights {
		p := h.Phrase
		c.Assert(p.Path, qt.Equals, "doc.mdx")
		c.Assert(p.Span.Start >= strings.Index(source, assistantProse) && p.Span.End <= strings.Index(source, "</Note>"), qt.IsTrue)
		c.Assert(h.Sentence.Start <= p.Span.Start && h.Sentence.End >= p.Span.End, qt.IsTrue)
		text := source[p.Span.Start:p.Span.End]
		c.Assert(utf8.ValidString(text), qt.IsTrue)
		c.Assert(seen[text], qt.IsFalse)
		seen[text] = true
		c.Assert(h.Message, qt.Not(qt.Equals), "")
		c.Assert(p.Snippet, qt.Equals, "")
		pos, err := document.Locate([]byte(source), p.Span.Start)
		c.Assert(err, qt.IsNil)
		c.Assert(pos, qt.Equals, p.Start)
	}
	c.Assert(aiSounding(c, t, "doc.md", document.Markdown, plainProse).WordingHighlights, qt.HasLen, 0)
	c.Assert(aiSounding(c, t, "doc.md", document.Markdown, "Too short.").WordingHighlights, qt.HasLen, 0)
}

func TestWordingEvidenceStopsAtCode(t *testing.T) {
	c := qt.New(t)
	source := strings.Repeat("The server reads `opaque` the request and sends `opaque` the response. ", 30)
	index := aiSounding(c, t, "doc.md", document.Markdown, source)
	c.Assert(index.Reading(unswell.AIReadingWording) >= 40, qt.IsTrue)
	c.Assert(index.WordingHighlights, qt.HasLen, 0)
}
