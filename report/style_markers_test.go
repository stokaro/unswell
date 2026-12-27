package report_test

import (
	"bytes"
	"encoding/json"
	"testing"

	qt "github.com/frankban/quicktest"

	"github.com/stokaro/unswell"
	"github.com/stokaro/unswell/document"
	"github.com/stokaro/unswell/report"
)

func markerReport(t *testing.T, include bool) unswell.Result {
	t.Helper()
	c := qt.New(t)
	engine, err := unswell.New(unswell.Options{IncludeSource: include})
	c.Assert(err, qt.IsNil)
	result, err := engine.Analyze(t.Context(), document.Source{Name: "news.txt", Format: document.Plain,
		Bytes: []byte("Renée stated that <script>private</script> and emphasized the cost.")})
	c.Assert(err, qt.IsNil)
	c.Assert(result.Documents[0].StyleMarkers, qt.HasLen, 1)
	return result
}

func TestStyleMarkerPresentation(t *testing.T) {
	for _, test := range []struct{ format, match string }{
		{"html", "<mark>stated that</mark> &lt;script&gt;private&lt;/script&gt; and <mark>emphasized</mark>"},
		{"text", "⟦stated that⟧"},
		{"markdown", "⟦emphasized⟧"},
		{"json", "style_markers"},
	} {
		t.Run(test.format, func(t *testing.T) {
			c := qt.New(t)
			var buf bytes.Buffer
			c.Assert(report.Write(&buf, test.format, markerReport(t, false), report.Options{}), qt.IsNil)
			c.Assert(buf.String(), qt.Not(qt.Contains), "private")
			c.Assert(buf.String(), qt.Contains, "attribution")
			buf.Reset()
			r := markerReport(t, true)
			c.Assert(report.Write(&buf, "json", r, report.Options{}), qt.IsNil)
			saved, err := report.Read(&buf)
			c.Assert(err, qt.IsNil)
			c.Assert(saved, qt.DeepEquals, r)
			buf.Reset()
			c.Assert(report.Write(&buf, test.format, saved, report.Options{}), qt.IsNil)
			c.Assert(buf.String(), qt.Contains, test.match)
			if test.format == "html" {
				c.Assert(buf.String(), qt.Not(qt.Contains), "<script>private</script>")
			}
		})
	}
}

func TestMalformedMarkerRange(t *testing.T) {
	c := qt.New(t)
	result := markerReport(t, true)
	loc := &result.Documents[0].StyleMarkers[0].Location
	loc.Segments[0].End = len(result.Documents[0].Source) + 5
	var buf bytes.Buffer
	c.Assert(report.Write(&buf, "html", result, report.Options{}), qt.ErrorMatches, "invalid style marker.*")
	c.Assert(json.NewEncoder(&buf).Encode(result), qt.IsNil)
	_, err := report.Read(&buf)
	c.Assert(err, qt.ErrorMatches, "invalid style marker.*")
}
