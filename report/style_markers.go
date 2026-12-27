package report

import (
	"fmt"
	"strings"
	"unicode/utf8"

	"github.com/stokaro/unswell"
	"github.com/stokaro/unswell/document"
)

type markerRow struct {
	Marker unswell.StyleMarker
	Pieces []piece
}

type markerSection struct {
	Rows    []markerRow
	Limited bool
}

func styleSection(result unswell.RunResult) markerSection {
	var section markerSection
	for _, doc := range result.Documents {
		section.Limited = section.Limited || doc.StyleMarkersTruncated
		for _, m := range doc.StyleMarkers {
			if len(section.Rows) >= 60 {
				section.Limited = true
				return section
			}
			section.Rows = append(section.Rows, markerRow{m, markerPieces(doc.Source, m.Location)})
		}
	}
	return section
}

func markerPieces(source string, loc unswell.Location) []piece {
	if source == "" {
		return nil
	}
	span := loc.Span
	// Show neighboring words without splitting UTF-8 or pulling in adjacent lines.
	for range 48 {
		if span.Start == 0 || source[span.Start-1] == '\n' {
			break
		}
		_, n := utf8.DecodeLastRuneInString(source[:span.Start])
		span.Start -= n
	}
	for range 48 {
		if span.End == len(source) || source[span.End] == '\n' {
			break
		}
		_, n := utf8.DecodeRuneInString(source[span.End:])
		span.End += n
	}
	return highlightPieces(source, span, loc.Segments)
}

func styleMarkerLines(result unswell.RunResult) []string {
	section := styleSection(result)
	if len(section.Rows) == 0 {
		return nil
	}
	lines := []string{"Style markers (no score or authorship inference)"}
	for _, row := range section.Rows {
		m := row.Marker
		loc := m.Location
		lines = append(lines, fmt.Sprintf("  %s:%d:%d [%s] %s", loc.Path, loc.Start.Line, loc.Start.Column, m.Kind, m.Message))
		if len(row.Pieces) > 0 {
			lines = append(lines, "    "+markerExcerpt(row.Pieces))
		}
	}
	if section.Limited {
		lines = append(lines, "Additional style markers omitted.")
	}
	return lines
}

func markerExcerpt(pieces []piece) string {
	var excerpt strings.Builder
	for _, part := range pieces {
		if part.Highlight {
			excerpt.WriteString("⟦")
		}
		excerpt.WriteString(part.Text)
		if part.Highlight {
			excerpt.WriteString("⟧")
		}
	}
	return strings.Join(strings.Fields(excerpt.String()), " ")
}

func validateStyleMarkers(result unswell.RunResult) error {
	for _, doc := range result.Documents {
		if err := validateWording(doc); err != nil {
			return err
		}
		for _, marker := range doc.StyleMarkers {
			if marker.Kind == "" || marker.Message == "" || !validMarkerLocation(doc, marker.Location) {
				return fmt.Errorf("invalid style marker for %q", doc.Name)
			}
		}
	}
	return nil
}

func validMarkerLocation(doc unswell.DocumentResult, loc unswell.Location) bool {
	if loc.Path != doc.Name || loc.Snippet != "" || !loc.Span.Valid(doc.Bytes) || document.Bounds(loc.Segments) != loc.Span {
		return false
	}
	return validSegments(doc, loc)
}

func validSegments(doc unswell.DocumentResult, loc unswell.Location) bool {
	if doc.Source != "" && len(doc.Source) != doc.Bytes {
		return false
	}
	end := loc.Span.Start
	for _, seg := range loc.Segments {
		if seg.Start < end || !seg.Valid(doc.Bytes) || !markerBoundary(doc.Source, seg) {
			return false
		}
		end = seg.End
	}
	return true
}

func markerBoundary(source string, span document.Span) bool {
	return source == "" || utf8.RuneStart(source[span.Start]) && (span.End == len(source) || utf8.RuneStart(source[span.End]))
}
