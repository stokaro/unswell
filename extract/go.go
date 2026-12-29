package extract

import (
	"bytes"
	"context"
	"go/ast"
	"go/parser"
	"go/token"
	"strings"

	"github.com/stokaro/unswell/document"
	"github.com/stokaro/unswell/internal/mapping"
)

func goSourceSyntax(ctx context.Context, doc *document.Document, options Options) (syntaxTree, error) {
	fset := token.NewFileSet()
	file, err := parser.ParseFile(fset, doc.Name, doc.Source, parser.ParseComments|parser.SkipObjectResolution)
	if err != nil {
		return syntaxTree{}, err
	}
	if ast.IsGenerated(file) {
		doc.Excluded = append(
			doc.Excluded,
			document.Exclusion{Span: document.Span{Start: 0, End: len(doc.Source)}, Reason: "generated-go"},
		)
		return syntaxTree{}, nil
	}
	if err := goComments(ctx, doc, options, file, fset); err != nil {
		return syntaxTree{}, err
	}
	return parseSyntax(ctx, goParserInput(sourceTerminator(doc), file, fset), "go")
}

// The Go grammar bundled with gotreesitter 0.59 only accepts a type inside
// new(). Go 1.26 also accepts an expression. After go/parser validates the
// file, give the syntax parser an ordinary call at that exact position.
// Comments, strings and the source used for extraction retain their bytes.
func goParserInput(source []byte, file *ast.File, fset *token.FileSet) []byte {
	var input []byte
	for call := range ast.Preorder(file) {
		expr, ok := call.(*ast.CallExpr)
		if !ok {
			continue
		}
		fn, ok := expr.Fun.(*ast.Ident)
		if !ok || fn.Name != "new" || !goNewExpression(expr) {
			continue
		}
		if input == nil {
			input = bytes.Clone(source)
		}
		input[fset.PositionFor(fn.Pos(), false).Offset] = 'N'
	}
	if input != nil {
		return input
	}
	return source
}

// A type literal such as []int is legal inside new, but not in an
// ordinary argument list. Keep the grammar's type production for it.
func goNewExpression(call *ast.CallExpr) bool {
	if len(call.Args) != 1 {
		return false
	}
	arg := call.Args[0]
	for {
		switch a := ast.Unparen(arg).(type) {
		case *ast.StarExpr:
			arg = a.X
		case *ast.ArrayType, *ast.MapType, *ast.StructType, *ast.ChanType, *ast.FuncType, *ast.InterfaceType, *ast.Ident:
			return false
		default:
			return true
		}
	}
}

func goComments(ctx context.Context, doc *document.Document, options Options, file *ast.File, fset *token.FileSet) error {
	cgo := cgoGroups(file)
	exceptions, err := compileExceptions(options.Policy)
	if err != nil {
		return err
	}
	selector := sourceReader{doc: doc, exceptions: exceptions}
	for _, group := range file.Comments {
		if err := ctx.Err(); err != nil {
			return err
		}
		if cgo[group] {
			doc.Excluded = append(doc.Excluded, document.Exclusion{
				Span: document.Span{
					Start: fset.Position(group.Pos()).Offset,
					End:   originalCommentEnd(doc.Source, fset.Position(group.List[len(group.List)-1].Pos()).Offset),
				}, Reason: "cgo-preamble",
			})
			continue
		}
		if options.Policy.GoComments != "plain" {
			err = goDocGroup(ctx, doc, group, fset, options, selector.exception("comment", nil))
		} else {
			err = extractCommentGroup(doc, group, fset)
		}
		if err != nil {
			return err
		}
	}
	return nil
}

func cgoGroups(file *ast.File) map[*ast.CommentGroup]bool {
	result := make(map[*ast.CommentGroup]bool)
	for _, decl := range file.Decls {
		general, ok := decl.(*ast.GenDecl)
		if !ok || general.Tok != token.IMPORT {
			continue
		}
		for _, spec := range general.Specs {
			imp, ok := spec.(*ast.ImportSpec)
			if ok && imp.Path.Value == `"C"` {
				result[general.Doc] = true
				result[imp.Doc] = true
			}
		}
	}
	return result
}

func extractCommentGroup(doc *document.Document, group *ast.CommentGroup, fset *token.FileSet) error {
	var builder mapping.Builder
	writer := commentWriter{doc: doc, builder: &builder}
	for _, comment := range group.List {
		start := fset.Position(comment.Pos()).Offset
		end := originalCommentEnd(doc.Source, start)
		span := document.Span{Start: start, End: end}
		found, err := collectDirective(doc, span, directiveText(doc.Source, span))
		if err != nil {
			return err
		}
		if found {
			appendBlock(doc, builder.Build(), "comment")
			builder = mapping.Builder{}
			continue
		}
		if directive(comment.Text) {
			appendBlock(doc, builder.Build(), "comment")
			builder = mapping.Builder{}
			doc.Excluded = append(doc.Excluded, document.Exclusion{Span: document.Span{Start: start, End: end}, Reason: "directive"})
			continue
		}
		contentStart, contentEnd := start+2, end
		opener := commentOpener(comment.Text)
		if opener != "" {
			contentEnd -= 2
		}
		writer.comment(contentStart, contentEnd, opener)
		if end < len(doc.Source) {
			builder.Add(" ", document.Span{Start: end, End: end + 1})
		}
	}
	appendBlock(doc, builder.Build(), "comment")
	return nil
}

func originalCommentEnd(source []byte, start int) int {
	if bytes.HasPrefix(source[start:], []byte("/*")) {
		if end := bytes.Index(source[start+2:], []byte("*/")); end >= 0 {
			return start + end + 4
		}
	}
	if end := bytes.IndexByte(source[start:], '\n'); end >= 0 {
		return start + end
	}
	return len(source)
}

// directive reports whether a Go comment is a build, generate, lint or
// generated-file instruction rather than prose.
func directive(text string) bool {
	text = strings.TrimSpace(strings.TrimPrefix(strings.TrimPrefix(text, "//"), "/*"))
	return toolDirective(document.Go, text)
}
