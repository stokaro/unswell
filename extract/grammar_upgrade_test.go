package extract_test

import (
	"strings"
	"testing"

	qt "github.com/frankban/quicktest"

	"github.com/stokaro/unswell/document"
	"github.com/stokaro/unswell/extract"
)

func TestGrammarBoundariesPreserveOriginalProse(t *testing.T) {
	for _, tc := range []struct {
		name   string
		format document.Format
		source string
		want   []string
	}{
		{
			"new expressions and types at EOF", document.Go,
			"package sample\nvar _ = new(12.0)\nvar _ = new([]int)\nvar _ = new(\"A new(1) value.\")",
			[]string{"A new(1) value."},
		},
		{
			"raw and continued strings", document.CPP,
			"const auto empty = R\"()\";\r\nconst auto s = \"A café \\\r\ncontinues.\";\r\n",
			[]string{"A café continues."},
		},
		{
			"strong label and link", document.Markdown,
			"- **First**: [apply the change](../start/).\n",
			[]string{"First: apply the change."},
		},
		{
			"emphasis inside a link", document.Markdown,
			"[*Read this*, then that](url).\n",
			[]string{"Read this, then that."},
		},
		{
			"emphasis with a tilde", document.Markdown,
			"Keep ~one~ and **another**.\n",
			[]string{"Keep ~one~ and another."},
		},
		{
			"emphasis beside tags", document.Markdown,
			"**First**: <em>text</em> and **bold**.\n",
			[]string{"First:  \x00 text \x00  and bold."},
		},
		{
			"markup inside code", document.Markdown,
			"**Keep** the `a <> b` example.\n",
			[]string{"Keep the  \x00  example."},
		},
	} {
		t.Run(tc.name, func(t *testing.T) {
			c := qt.New(t)
			source := []byte(tc.source)
			doc, err := extract.Parse(t.Context(), document.Source{Name: "guide", Format: tc.format, Bytes: source}, extract.Options{})
			c.Assert(err, qt.IsNil)
			c.Assert(string(source), qt.Equals, tc.source)
			c.Assert(proseTexts(doc), qt.DeepEquals, tc.want)
			assertSourceMap(c, doc, tc.source)
			for _, block := range doc.Blocks {
				for _, token := range []string{"new(1)", "continues", "apply", "Read", "example"} {
					if start := strings.Index(block.Text, token); start >= 0 {
						span := document.Bounds(block.Spans(start, start+len(token)))
						c.Assert(tc.source[span.Start:span.End], qt.Equals, token)
					}
				}
			}
		})
	}
}
