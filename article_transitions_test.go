package unswell_test

import (
	"testing"

	qt "github.com/frankban/quicktest"

	"github.com/stokaro/unswell/document"
)

func TestArticleTransitions(t *testing.T) {
	for _, row := range []struct {
		name, text, kind string
		want             []string
	}{
		{"across paragraphs", "However, Renée stayed.\r\n\r\nIn summary, two people left.", "transition-pair",
			[]string{"However", "In summary"}},
		{"two intervening sentences", "Meanwhile, prices rose. Sales fell. Shops closed. Overall, orders fell.",
			"transition-pair", []string{"Meanwhile", "Overall"}},
		{"nearest distinct", "However, we waited. HOWEVER, it rained. As a result, we stayed home.",
			"transition-pair", []string{"HOWEVER", "As a result"}},
		{"consume pair", "However, it rained. Furthermore, it snowed. Meanwhile, flights resumed.",
			"transition-pair", []string{"However", "Furthermore"}},
		{"interpretation", "Renée said the delay underscores the need for repairs.",
			"significance-frame", []string{"underscores the need for"}},
		{"growing", "The figures highlight the growing demand for seats.",
			"significance-frame", []string{"highlight the growing demand"}},
	} {
		t.Run(row.name, func(t *testing.T) {
			c := qt.New(t)
			doc := markerResult(t, document.Markdown, row.text).Documents[0]
			c.Assert(doc.StyleMarkers, qt.HasLen, 1)
			m := doc.StyleMarkers[0]
			c.Assert(m.Kind, qt.Equals, row.kind)
			var got []string
			for _, segment := range m.Location.Segments {
				got = append(got, row.text[segment.Start:segment.End])
			}
			c.Assert(got, qt.DeepEquals, row.want)
		})
	}
}

func TestArticleTransitionControls(t *testing.T) {
	for _, row := range []struct{ name, text string }{
		{"single", "However, the worker can still return an error."},
		{"mid sentence", "We did, however, pay twice. Overall, prices rose."},
		{"no comma", "Overall demand rose. However, prices fell."},
		{"repeat", "However, prices fell. HOWEVER, orders rose."},
		{"too far", "However, it rained. We waited. They left. We ate. Overall, we had fun."},
		{"heading", "However, it rained.\n\n## Forecast\n\nMeanwhile, the wind rose."},
		{"list", "- However, it rained.\n- In contrast, the coast stayed dry."},
		{"fence", "However, it rained.\n\n```txt\nnotes\n```\n\nMeanwhile, we left."},
		{"inline", "However, run `check` again. Meanwhile, we wait."},
		{"quote", "> However, it rained. Meanwhile, we left."},
		{"literal highlight", "The editor highlights the selected line."},
		{"code", "Run `highlights the importance of` in the test."},
		{"different verb", "The screen backlights the display."},
	} {
		t.Run(row.name, func(t *testing.T) {
			c := qt.New(t)
			doc := markerResult(t, document.Markdown, row.text).Documents[0]
			c.Assert(doc.StyleMarkers, qt.HasLen, 0)
		})
	}
}
