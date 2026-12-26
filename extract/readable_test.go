package extract_test

import (
	"testing"

	qt "github.com/frankban/quicktest"

	"github.com/stokaro/unswell/document"
	"github.com/stokaro/unswell/extract"
)

func TestTheTextOfABlockIsWhatAReaderSees(t *testing.T) {
	for _, tc := range []struct {
		name, file, source, text string
		format                   document.Format
		hidden                   []string
	}{
		{"plain text", "a.txt", "\ufeffThe cli\u200bent waits\u2015then stops.", "The client waits—then stops.", document.Plain,
			[]string{"\ufeff", "\u200b"}},
		{"markdown reference", "a.md", "The cli&#8203;ent is a state&#x2011;of&dash;the-art part.", "The client is a state-of-the-art part.",
			document.Markdown, []string{"&#8203;"}},
		{"markup beside the character", "a.md", "The cli**\u200bent** waits.", "The client waits.", document.Markdown, []string{"\u200b"}},
		{"byte order mark before a component", "a.mdx", "\ufeff<Card>The client waits.</Card>\n", "The client waits.", document.MDX,
			[]string{}},
		{"code span", "a.md", "Run `a\u200bb` now\u200b.", "Run  \x00  now.", document.Markdown, []string{"\u200b"}},
		{"go string", "a.go", "package a\n\nvar text = \"The cli\\u200bent waits.\"\n", "The client waits.", document.Go, []string{`\u200b`}},
		{"program in a workflow", ".github/workflows/a.yml", "on: push\njobs:\n  test:\n    runs-on: ubuntu-latest\n    steps:\n" +
			"      - run: |\n          echo \"The cli\u200bent waits for the server\u200b.\"\n", "The client waits for the server.",
			document.YAML, []string{"\u200b", "\u200b"}},
	} {
		t.Run(tc.name, func(t *testing.T) {
			c := qt.New(t)
			doc, err := extract.Parse(t.Context(), document.Source{Name: tc.file, Format: tc.format, Bytes: []byte(tc.source)}, extract.Options{})
			c.Assert(err, qt.IsNil)
			block := doc.Blocks[len(doc.Blocks)-1] // A workflow has its keys' values before the program.
			c.Assert(block.Text, qt.Equals, tc.text)
			c.Assert(block.Map, qt.HasLen, len(block.Text))
			found := []string{}
			for _, hidden := range block.Hidden {
				found = append(found, tc.source[hidden.Span.Start:hidden.Span.End])
				c.Assert(hidden.Span.Start >= block.Span.Start && hidden.Span.End <= block.Span.End, qt.IsTrue)
			}
			c.Assert(found, qt.DeepEquals, tc.hidden)
		})
	}
}

func TestABlockOfHiddenCharactersIsNoProse(t *testing.T) {
	c := qt.New(t)
	doc, err := extract.Parse(t.Context(), document.Source{Name: "a.md", Format: document.Markdown,
		Bytes: []byte("The client waits.\n\n\u200b\n\n&shy;&#8203;\n\nThe server starts.\n")}, extract.Options{})
	c.Assert(err, qt.IsNil)
	c.Assert(doc.Blocks, qt.HasLen, 2)
	c.Assert(doc.Blocks[1].ID, qt.Equals, 1)
}
