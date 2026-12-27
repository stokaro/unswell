package unswell_test

import (
	"strings"
	"testing"

	qt "github.com/frankban/quicktest"

	"github.com/stokaro/unswell"
	"github.com/stokaro/unswell/document"
)

func markerResult(t *testing.T, format document.Format, text string) unswell.Result {
	t.Helper()
	c := qt.New(t)
	engine, err := unswell.New(unswell.Options{AllowEmpty: true})
	c.Assert(err, qt.IsNil)
	result, err := engine.Analyze(t.Context(), document.Source{Name: "article.md", Format: format, Bytes: []byte(text)})
	c.Assert(err, qt.IsNil)
	c.Assert(result.Documents, qt.HasLen, 1)
	return result
}

func TestStyleMarkers(t *testing.T) {
	for _, test := range []struct {
		name, text, kind string
		segments         []string
	}{
		{"news", "The mayor stated that work begins today. Chen emphasized the deadline.", "attribution-cluster",
			[]string{"stated that", "emphasized"}},
		{"article", "The plan aims to lower fares, resulting in fewer cars.", "article-framing", []string{"aims to", "resulting in"}},
		{"modifiers", "We need a robust and comprehensive review.", "modifier-cluster", []string{"robust", "comprehensive"}},
		{"turn", "The catch? You have to wait.", "rhetorical-turn", []string{"The catch?"}},
		{"opening", "Sure! Here's the plan.", "reply-opening", []string{"Sure! Here's"}},
		{"preview", "Here’s a quick breakdown of the changes.", "answer-preview", []string{"Here’s a quick breakdown"}},
		{"count", "Two things you should know before leaving.", "counted-preview", []string{"Two things you should know"}},
		{"questions", "Five questions I still have about the proposal.", "counted-preview", []string{"Five questions I still have"}},
		{"closing", "The meeting is over.\n\nWould you like me to send the notes?", "follow-up-offer", []string{"Would you like me to"}},
		{"list", "- **Today:** open\n- **Tomorrow**: closed\n- **Friday:** open", "label-run",
			[]string{"**Today:**", "**Tomorrow**", "**Friday:**"}},
	} {
		t.Run(test.name, func(t *testing.T) {
			c := qt.New(t)
			doc := markerResult(t, document.Markdown, test.text).Documents[0]
			c.Assert(doc.Source, qt.Equals, "")
			c.Assert(doc.StyleMarkers, qt.HasLen, 1)
			m := doc.StyleMarkers[0]
			c.Assert(m.Kind, qt.Equals, test.kind)
			c.Assert(m.Location.Snippet, qt.Equals, "")
			var got []string
			for _, span := range m.Location.Segments {
				got = append(got, test.text[span.Start:span.End])
			}
			c.Assert(got, qt.DeepEquals, test.segments)
		})
	}
}

func TestStyleMarkerControls(t *testing.T) {
	for _, test := range []struct{ name, text string }{
		{"overlap", "The plan aims to enhance flow."},
		{"single", "The committee expressed concern."},
		{"repeat", "Pat stated that Lee stated that it was so."},
		{"distance", "They emphasized " + strings.Repeat("a ", 65) + "commitment to change."},
		{"paragraph", "They emphasized one detail.\n\nShe stated that it was late."},
		{"code", "They emphasized `--force` and expressed concern."},
		{"fence", "```\nWould you like me to help?\n```"},
		{"quoted", "> Would you like me to help?"},
		{"negation", "I would not be happy to help."},
		{"count", "Five questions were on the exam."},
		{"word boundary", "Here's an overviewing test."},
		{"numbers", "Two things broke. Three shipments arrived."},
		{"middle", "Would you like me to stop?\n\nWe waited."},
		{"singleton", "The multifaceted lens is robustly mounted."},
		{"same", "A robust design for a robust system."},
		{"sentences", "The design is robust. The tests are comprehensive."},
		{"two labels", "- **Today:** open\n- **Tomorrow:** closed\n- Closed on Friday."},
		{"protected label", "- **`x`:** open\n- **Tomorrow:** closed\n- **Friday:** open"},
	} {
		t.Run(test.name, func(t *testing.T) {
			c := qt.New(t)
			c.Assert(markerResult(t, document.Markdown, test.text).Documents[0].StyleMarkers, qt.HasLen, 0)
		})
	}
}

func TestMarkerCoordinatesAndGate(t *testing.T) {
	for _, format := range []document.Format{document.Markdown, document.MDX, document.Plain} {
		t.Run(string(format), func(t *testing.T) {
			c := qt.New(t)
			text := "Title\r\n\r\nRenée emphasized one fact and clarified another."
			r := markerResult(t, format, text)
			c.Assert(r.Gate.Passed, qt.IsTrue)
			c.Assert(r.Findings, qt.HasLen, 0)
			c.Assert(r.Documents[0].Maximum, qt.Equals, 0.0)
			c.Assert(r.Documents[0].StyleMarkers, qt.HasLen, 1)
			loc := r.Documents[0].StyleMarkers[0].Location
			c.Assert(loc.Start, qt.Equals, document.Position{Line: 3, Column: 7})
			c.Assert(text[loc.Span.Start:loc.Span.End], qt.Equals, "emphasized one fact and clarified")
		})
	}
}

func TestMarkerLimit(t *testing.T) {
	c := qt.New(t)
	doc := markerResult(t, document.Plain, strings.Repeat("The plan aims to improve access, resulting in fewer delays.\n\n", 33)).Documents[0]
	c.Assert(doc.StyleMarkers, qt.HasLen, 32)
	c.Assert(doc.StyleMarkersTruncated, qt.IsTrue)
}
