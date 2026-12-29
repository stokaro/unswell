package extract

import (
	"bytes"
	"context"

	ts "github.com/odvcencio/gotreesitter"

	"github.com/stokaro/unswell/document"
)

// In gotreesitter 0.59 a custom scanner selects the legacy parser, which can
// drop emphasis and links. Keep the stock grammar in its own parser pool.
const stockInlineGrammar = "markdown_inline_stock"

// The adapter preserves the rejection of malformed tags.
// An opening bracket inside a code span cannot introduce an HTML tag.
func needsInlineAdapter(source []byte) bool {
	start := 0
	for _, span := range bracketCodeSpans(source) {
		if bytes.IndexByte(source[start:span.Start], '<') >= 0 {
			return true
		}
		start = span.End
	}
	return bytes.IndexByte(source[start:], '<') >= 0
}

// A single tilde is literal punctuation in Unswell. Supply punctuation
// of the same width to the stock parser. The reader copies the original
// bytes, including escapes. Runs of tildes still mark strikethrough.
func maskLoneTildes(source []byte) {
	for i, b := range source {
		if b == '~' && (i == 0 || source[i-1] != '~') && (i+1 == len(source) || source[i+1] != '~') {
			source[i] = ','
		}
	}
}

// A block with tags can also contain emphasis or links. Use the stock
// reading only if it preserves every checked HTML and code boundary.
func readInlineEmphasis(ctx context.Context, checked syntaxTree, source []byte) (syntaxTree, error) {
	expected := make(map[document.Span]string)
	err := walkSyntax(ctx, checked.tree.RootNode(), 0, func(node *ts.Node) (bool, error) {
		kind := node.Type(checked.lang)
		if kind == "html_tag" || kind == "code_span" {
			expected[syntaxSpan(node, 0)] = kind
			return true, nil
		}
		return false, nil
	})
	if err != nil {
		checked.tree.Release()
		return syntaxTree{}, err
	}
	trial := bytes.Clone(source)
	maskLoneTildes(trial)
	parsed, err := parseSyntax(ctx, trial, stockInlineGrammar)
	if err != nil {
		if inlineRejected(err) {
			return checked, nil
		}
		checked.tree.Release()
		return syntaxTree{}, err
	}
	if err := verifyInlineBoundaries(ctx, parsed, expected); err != nil {
		parsed.tree.Release()
		if inlineRejected(err) {
			return checked, nil
		}
		checked.tree.Release()
		return syntaxTree{}, err
	}
	checked.tree.Release()
	return parsed, nil
}
