package report

import (
	"fmt"

	"github.com/stokaro/unswell"
)

type wordingRow struct {
	Highlight unswell.WordingHighlight
	Pieces    []piece
}

func validateWording(doc unswell.DocumentResult) error {
	if doc.AISounding == nil {
		return nil
	}
	for _, h := range doc.AISounding.WordingHighlights {
		s, p := h.Sentence, h.Phrase
		if h.Message == "" || !validMarkerLocation(doc, p) || !s.Valid(doc.Bytes) ||
			!markerBoundary(doc.Source, s) || p.Span.Start < s.Start || p.Span.End > s.End {
			return fmt.Errorf("invalid wording highlight for %q", doc.Name)
		}
	}
	return nil
}

func wordingRows(result unswell.RunResult) []wordingRow {
	var rows []wordingRow
	for _, doc := range result.Documents {
		if doc.AISounding == nil {
			continue
		}
		for _, h := range doc.AISounding.WordingHighlights {
			row := wordingRow{Highlight: h}
			switch {
			case doc.Source == "":
			case h.Sentence.End-h.Sentence.Start > 2048:
				row.Pieces = markerPieces(doc.Source, h.Phrase)
			default:
				row.Pieces = highlightPieces(doc.Source, h.Sentence, h.Phrase.Segments)
			}
			rows = append(rows, row)
			if len(rows) >= maxAIMarkLines {
				return rows
			}
		}
	}
	return rows
}

func wordingLines(result unswell.RunResult) []string {
	rows := wordingRows(result)
	if len(rows) == 0 {
		return nil
	}
	lines := []string{"Wording highlights (above-average evidence, up to 60 phrases)"}
	for _, row := range rows {
		h := row.Highlight
		loc := h.Phrase
		lines = append(lines, fmt.Sprintf("  %s:%d:%d [wording] %s", loc.Path, loc.Start.Line, loc.Start.Column, h.Message))
		if len(row.Pieces) > 0 {
			lines = append(lines, "    "+markerExcerpt(row.Pieces))
		}
	}
	return lines
}
