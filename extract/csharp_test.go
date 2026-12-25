package extract_test

import (
	"testing"

	qt "github.com/frankban/quicktest"

	"github.com/stokaro/unswell/document"
	"github.com/stokaro/unswell/extract"
)

func TestCSharpStrings(t *testing.T) {
	cases := []struct{ name, literal, text string }{
		{"quoted", `"Let\x2019s read \"the manual\"."`, "Let’s read \"the manual\"."},
		{"verbatim", `@"Let's read ""the manual"" at C:\docs."`, `Let's read "the manual" at C:\docs.`},
		{"verbatim leading quote", `@"""Read the manual."""`, `"Read the manual."`},
		{"interpolated", `$"It is {name} to note that."`, "It is  \x00  to note that."},
		{"verbatim interpolated", `$@"Read {name} at C:\docs."`, "Read  \x00  at C:\\docs."},
		{"interpolated escaped braces", `$"Read {{literal}}."`, "Read {literal}."},
		{"verbatim interpolated escaped braces", `$@"Read ""{{literal}}"" at C:\docs."`, `Read "{literal}" at C:\docs.`},
		{"escaped brace after an interpolation", `$"Read {name}}} and {{{{twice}}}}."`, "Read  \x00 } and {{twice}}."},
		{"raw", `"""Let's read "the manual"."""`, `Let's read "the manual".`},
		{"four delimiters", `""""Read """the manual""".""""`, `Read """the manual""".`},
		{"raw interpolated", `$$"""It is {{name}} to note that {literal}."""`, "It is  \x00  to note that {literal}."},
		{
			"raw multiline",
			"\"\"\"\n    First line.\n      Extra indent.\n    Last line.\n    \"\"\"",
			"First line.\n  Extra indent.\nLast line.",
		},
		{"raw blank line", "\"\"\"\n    First line.\n\n    Last line.\n    \"\"\"", "First line.\n\nLast line."},
	}
	for _, tc := range cases {
		t.Run(tc.name, func(t *testing.T) {
			c := qt.New(t)
			source := "class Sample { string message = " + tc.literal + "; }"
			doc, err := extract.Parse(t.Context(), document.Source{Name: "sample.cs", Format: document.CSharp, Bytes: []byte(source)},
				extract.Options{})
			c.Assert(err, qt.IsNil)
			c.Assert(doc.Blocks, qt.HasLen, 1)
			c.Assert(doc.Blocks[0].Text, qt.Equals, tc.text)
			assertSourceMap(c, doc, source)
		})
	}
}

// A doubled brace of an interpolated string is one character of the prose and
// maps to both of its bytes.
func TestCSharpEscapedBraceMapsToBothBytes(t *testing.T) {
	c := qt.New(t)
	source := `class Sample { string message = $"Read {{literal}}."; }`
	doc, err := extract.Parse(t.Context(), document.Source{Name: "sample.cs", Format: document.CSharp, Bytes: []byte(source)},
		extract.Options{})
	c.Assert(err, qt.IsNil)
	c.Assert(doc.Blocks, qt.HasLen, 1)
	block := doc.Blocks[0]
	c.Assert(block.Text, qt.Equals, "Read {literal}.")
	for index, brace := range map[int]string{5: "{{", 13: "}}"} {
		spans := block.Spans(index, index+1)
		c.Assert(spans, qt.HasLen, 1)
		c.Assert(source[spans[0].Start:spans[0].End], qt.Equals, brace)
	}
}

// The grammar reads an interpolation that follows a doubled brace as text, and
// a single closing brace is no valid text. Neither may reach the rules as
// prose, so the string fails with the position of the brace.
func TestCSharpUnpairedInterpolationBraceFailsExtraction(t *testing.T) {
	for _, row := range []struct{ name, literal, want string }{
		{"interpolation inside doubled braces", `$"Read {{{name}}}."`, "csharp interpolated string has an unpaired brace at byte 41"},
		{"single closing brace", `$"Read } here."`, "csharp interpolated string has an unpaired brace at byte 39"},
		{"verbatim", `$@"Read {{{name}}}."`, "csharp interpolated string has an unpaired brace at byte 42"},
	} {
		t.Run(row.name, func(t *testing.T) {
			c := qt.New(t)
			source := "class Sample { string message = " + row.literal + "; }"
			doc, err := extract.Parse(t.Context(), document.Source{Name: "sample.cs", Format: document.CSharp, Bytes: []byte(source)},
				extract.Options{})
			c.Assert(err, qt.ErrorMatches, row.want)
			c.Assert(doc.Blocks, qt.HasLen, 0)
		})
	}
}

func TestCSharpNestedInterpolationString(t *testing.T) {
	c := qt.New(t)
	source := `class Sample { string message = $"Read {format("manual")}."; }`
	doc, err := extract.Parse(t.Context(), document.Source{Name: "sample.cs", Format: document.CSharp, Bytes: []byte(source)},
		extract.Options{})
	c.Assert(err, qt.IsNil)
	c.Assert(doc.Blocks, qt.HasLen, 2)
	c.Assert(doc.Blocks[0].Text, qt.Equals, "Read  \x00 .")
	c.Assert(doc.Blocks[1].Text, qt.Equals, "manual")
	assertSourceMap(c, doc, source)
}
