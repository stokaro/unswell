package extract

import (
	"fmt"
	"slices"
	"sync"

	ts "github.com/odvcencio/gotreesitter"
	"github.com/odvcencio/gotreesitter/grammars"
	grammarruntime "github.com/odvcencio/gotreesitter/grammars/runtime"
)

var markdownSyntaxLanguage = sync.OnceValues(func() (*ts.Language, error) {
	lang, err := grammars.LoadLanguage("markdown", grammars.BlobByName("markdown"))
	if err != nil {
		return nil, fmt.Errorf("load markdown grammar: %w", err)
	}
	scanner, ok := lang.ExternalScanner.(grammarruntime.MarkdownExternalScanner)
	if !ok {
		return nil, fmt.Errorf("markdown grammar has an unsupported external scanner")
	}
	line, table := -1, -1
	for index, symbol := range lang.ExternalSymbols {
		if int(symbol) >= len(lang.SymbolNames) {
			continue
		}
		switch lang.SymbolNames[symbol] {
		case "_line_ending":
			line = index
		case "_pipe_table_line_ending":
			table = index
		}
	}
	if line < 0 || table < 0 {
		return nil, fmt.Errorf("markdown grammar lacks table boundary tokens")
	}
	lang.ExternalScanner = markdownBoundaryScanner{MarkdownExternalScanner: scanner, line: line, table: table}
	return lang, nil
})

type markdownBoundaryScanner struct {
	grammarruntime.MarkdownExternalScanner
	line  int
	table int
}

// SupportsIncrementalReuse disables reuse because the copied lookahead cursor
// does not extend the runtime's recorded lookahead frontier. Unswell uses full parses.
func (markdownBoundaryScanner) SupportsIncrementalReuse() bool { return false }

// Scan lets the grammar end a table before a line containing a single pipe.
func (s markdownBoundaryScanner) Scan(payload any, lexer *ts.ExternalLexer, valid []bool) bool {
	if s.line < len(valid) && s.table < len(valid) && valid[s.line] && valid[s.table] && markdownLonePipeAhead(lexer) {
		valid = slices.Clone(valid)
		valid[s.table] = false
	}
	return s.MarkdownExternalScanner.Scan(payload, lexer, valid)
}

func markdownLonePipeAhead(lexer *ts.ExternalLexer) bool {
	// ExternalLexer contains a read-only source slice and scalar cursor state.
	// Look ahead on a value copy without moving the scanner's real cursor.
	probe := *lexer
	if !markdownNextLine(&probe) {
		return false
	}
	markdownBoundarySpaces(&probe)
	for probe.Lookahead() == '>' {
		probe.Advance(false)
		markdownBoundarySpaces(&probe)
	}
	if probe.Lookahead() != '|' {
		return false
	}
	probe.Advance(false)
	markdownBoundarySpaces(&probe)
	return probe.Lookahead() == 0 || probe.Lookahead() == '\r' || probe.Lookahead() == '\n'
}

func markdownNextLine(probe *ts.ExternalLexer) bool {
	markdownBoundarySpaces(probe)
	switch probe.Lookahead() {
	case '\r':
		probe.Advance(false)
		if probe.Lookahead() == '\n' {
			probe.Advance(false)
		}
	case '\n':
		probe.Advance(false)
	default:
		return false
	}
	return true
}

func markdownBoundarySpaces(probe *ts.ExternalLexer) {
	for probe.Lookahead() == ' ' || probe.Lookahead() == '\t' {
		probe.Advance(false)
	}
}

var markdownInlineSyntaxLanguage = sync.OnceValues(func() (*ts.Language, error) {
	// Decode an owned grammar instance so other users of gotreesitter's cached
	// MarkdownInlineLanguage retain their scanner.
	lang, err := grammars.LoadLanguage("markdown_inline", grammars.BlobByName("markdown_inline"))
	if err != nil {
		return nil, fmt.Errorf("load markdown_inline grammar: %w", err)
	}
	scanner, ok := lang.ExternalScanner.(grammarruntime.MarkdownInlineExternalScanner)
	if !ok {
		return nil, fmt.Errorf("markdown_inline grammar has an unsupported external scanner")
	}
	trigger := -1
	for index, symbol := range lang.ExternalSymbols {
		if int(symbol) < len(lang.SymbolNames) && lang.SymbolNames[symbol] == "_trigger_error" {
			trigger = index
		}
	}
	if trigger < 0 {
		return nil, fmt.Errorf("markdown_inline grammar lacks its error trigger token")
	}
	lang.ExternalScanner = markdownLoneTildeScanner{MarkdownInlineExternalScanner: scanner, trigger: trigger}
	return lang, nil
})

// markdownLoneTildeScanner keeps a tilde that stands alone out of the
// strikethrough delimiters, as the scanner did through gotreesitter 0.57.0.
// From 0.58.0 the scanner follows the reference scanner and opens a
// strikethrough at such a tilde. When nothing closes it, as in "~90 rows in
// **all** tables", the grammar loses the strong emphasis after it without an
// error, and the asterisks reach the prose.
type markdownLoneTildeScanner struct {
	grammarruntime.MarkdownInlineExternalScanner
	trigger int
}

// Scan gives a lone tilde no delimiter token, so the grammar reads it as
// text. The error that the grammar requests to end a branch comes first, as in
// the scanner itself.
func (s markdownLoneTildeScanner) Scan(payload any, lexer *ts.ExternalLexer, valid []bool) bool {
	requested := s.trigger < len(valid) && valid[s.trigger]
	if !requested && lexer.Lookahead() == '~' && markdownLoneTilde(lexer) {
		return false
	}
	return s.MarkdownInlineExternalScanner.Scan(payload, lexer, valid)
}

// markdownLoneTilde reports whether the tilde at the cursor has no tilde
// before or after it. It looks ahead on a value copy, as markdownLonePipeAhead
// does, and moves no cursor.
func markdownLoneTilde(lexer *ts.ExternalLexer) bool {
	if lexer.Previous() == '~' {
		return false
	}
	probe := *lexer
	probe.Advance(false)
	return probe.Lookahead() != '~'
}
