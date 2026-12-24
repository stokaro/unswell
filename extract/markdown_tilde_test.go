package extract_test

import (
	"strings"
	"testing"

	qt "github.com/frankban/quicktest"
	ts "github.com/odvcencio/gotreesitter"
	"github.com/odvcencio/gotreesitter/grammars"

	"github.com/stokaro/unswell/document"
	"github.com/stokaro/unswell/extract"
)

// A tilde with no tilde beside it is text. The inline scanner opens a
// strikethrough at such a tilde. With nothing to close it, the grammar drops
// the strong emphasis after it without an error, and the asterisks or
// underscores reach the prose. Two tildes on each side still strike through.
func TestMarkdownLoneTildeKeepsLaterStrongEmphasis(t *testing.T) {
	for _, row := range []struct{ name, source, text string }{
		{"approximation before asterisks", "About ~90 skips suppress **all** output.\n", "About ~90 skips suppress all output."},
		{"approximation before underscores", "~90 items and __all__ rows.\n", "~90 items and all rows."},
		{"two approximations", "Between ~5 and ~10 items are **required** here.\n", "Between ~5 and ~10 items are required here."},
		{"home directory", "Copy ~/config and **restart** the service.\n", "Copy ~/config and restart the service."},
		{"inside a word", "Use a~b and **both** values.\n", "Use a~b and both values."},
		{"two strong spans", "~90 rows hold **one** and **two** values.\n", "~90 rows hold one and two values."},
		{"single tildes around a word", "Keep ~one~ word and **two** more.\n", "Keep ~one~ word and two more."},
		{"tilde between spaces", "Read x ~ y and **z** here.\n", "Read x ~ y and z here."},
		{"double tildes strike through", "Keep ~~one~~ word and **two** more.\n", "Keep one word and two more."},
	} {
		t.Run(row.name, func(t *testing.T) {
			c := qt.New(t)
			doc := parseMarkdownRows(t, row.source, extract.Options{})
			c.Assert(blockTexts(*doc), qt.DeepEquals, []string{row.text})
			c.Assert(doc.Excluded, qt.HasLen, 0)
			assertSourceMap(c, *doc, row.source)
			block := doc.Blocks[0]
			for index := range len(block.Text) {
				if block.Text[index] != '~' {
					continue
				}
				spans := block.Spans(index, index+1)
				c.Assert(spans, qt.HasLen, 1)
				c.Assert(row.source[spans[0].Start:spans[0].End], qt.Equals, "~")
			}
			last := strings.LastIndexByte(row.text, ' ') + 1
			c.Assert(document.Bounds(block.Spans(last, len(block.Text))), qt.DeepEquals,
				document.Span{Start: len(row.source) - 1 - len(row.text[last:]), End: len(row.source) - 1})
		})
	}
}

// The adapter belongs to Unswell's own grammar instance. A host application
// that parses with gotreesitter's shared inline grammar keeps its reading.
func TestMarkdownTildeAdapterPreservesSharedGrammar(t *testing.T) {
	c := qt.New(t)
	source := []byte("About ~90 skips suppress **all** output.")
	lang := grammars.MarkdownInlineLanguage()
	before, err := ts.NewParser(lang).ParseStrict(source)
	c.Assert(err, qt.IsNil)
	defer before.Release()
	doc, err := extract.Parse(t.Context(), document.Source{Name: "tilde.md", Format: document.Markdown, Bytes: source}, extract.Options{})
	c.Assert(err, qt.IsNil)
	c.Assert(blockTexts(doc), qt.DeepEquals, []string{"About ~90 skips suppress all output."})
	after, err := ts.NewParser(lang).ParseStrict(source)
	c.Assert(err, qt.IsNil)
	defer after.Release()
	c.Assert(after.RootNode().SExpr(lang), qt.Equals, before.RootNode().SExpr(lang))
}
