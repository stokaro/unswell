package report_test

import (
	"bytes"
	"encoding/json"
	"strings"
	"testing"

	qt "github.com/frankban/quicktest"

	"github.com/stokaro/unswell"
	"github.com/stokaro/unswell/document"
	"github.com/stokaro/unswell/report"
)

func TestWordingPresentation(t *testing.T) {
	c := qt.New(t)
	source := strings.Repeat("The server reads the request and sends the response to the client. ", 16)
	for _, include := range []bool{false, true} {
		engine, err := unswell.New(unswell.Options{IncludeSource: include})
		c.Assert(err, qt.IsNil)
		result, err := engine.Analyze(t.Context(), document.Source{Name: "page.md", Format: document.Markdown, Bytes: []byte(source)})
		c.Assert(err, qt.IsNil)
		highlights := result.Documents[0].AISounding.WordingHighlights
		c.Assert(highlights, qt.HasLen, 1)
		span := highlights[0].Phrase.Span
		phrase := source[span.Start:span.End]
		for _, format := range []string{"html", "text", "markdown", "json"} {
			var out bytes.Buffer
			c.Assert(report.Write(&out, format, result, report.Options{}), qt.IsNil)
			if format == "json" {
				var saved unswell.RunResult
				c.Assert(json.Unmarshal(out.Bytes(), &saved), qt.IsNil)
				c.Assert(saved.Documents[0].AISounding.WordingHighlights, qt.DeepEquals, highlights)
				c.Assert(saved.Documents[0].AISounding.WordingHighlights[0].Phrase.Snippet, qt.Equals, "")
				continue
			}
			c.Assert(strings.Contains(out.String(), phrase), qt.Equals, include, qt.Commentf("%s", format))
			if include && format == "html" {
				c.Assert(out.String(), qt.Contains, "<mark>"+phrase+"</mark>")
			}
		}
		highlights[0].Sentence.End = span.Start
		c.Assert(report.Write(&bytes.Buffer{}, "html", result, report.Options{}), qt.ErrorMatches, "invalid wording highlight.*")
	}
}
