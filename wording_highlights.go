package unswell

import (
	"cmp"
	"math"
	"slices"
	"strings"

	"github.com/stokaro/unswell/document"
	"github.com/stokaro/unswell/internal/wording"
)

// WordingHighlight locates a phrase and its enclosing sentence in the original
// bytes. Only the phrase is highlighted. Message suggests a check, never a fix.
type WordingHighlight struct {
	Phrase   Location      `json:"phrase"`
	Sentence document.Span `json:"sentence"`
	Message  string        `json:"message"`
}

const (
	maxWordingHighlights = 3
	minPhraseWords       = 4
	maxPhraseWords       = 18
	wordingContext       = "This phrase contributes above the page average. Read it in context before making an edit."
)

type wordingCandidate struct {
	sentence document.Span
	phrase   document.Span
	strength float64
	advice   string
}

func wordingHighlights(doc *document.Document, reading *wording.Reading) ([]WordingHighlight, error) {
	var candidates []wordingCandidate
	for _, part := range reading.Sentences {
		b := &doc.Blocks[part.Block]
		s := &b.Sentences[part.Index]
		candidate := strongestPhrase(b, s, part, reading.Logit)
		if candidate.strength > 0 {
			candidates = append(candidates, candidate)
		}
	}
	slices.SortStableFunc(candidates, compareWording)
	return selectWording(doc, candidates)
}

// Prefer a concrete review question. Within each tier sort by evidence,
// retaining reading order for ties. Never boost the network score for a cue.
func compareWording(a, b wordingCandidate) int {
	if (a.advice == wordingContext) != (b.advice == wordingContext) {
		if a.advice == wordingContext {
			return 1
		}
		return -1
	}
	return cmp.Compare(b.strength, a.strength)
}

func selectWording(doc *document.Document, candidates []wordingCandidate) ([]WordingHighlight, error) {
	var result []WordingHighlight
	seen := map[string]bool{}
	for _, candidate := range candidates {
		// At most one example when the only evidence is the network itself.
		if candidate.advice == wordingContext && len(result) > 0 {
			break
		}
		span := candidate.phrase
		if !span.Valid(len(doc.Source)) || !candidate.sentence.Valid(len(doc.Source)) {
			continue
		}
		key := strings.ToLower(strings.Join(strings.Fields(string(doc.Source[span.Start:span.End])), " "))
		if seen[key] {
			continue
		}
		seen[key] = true
		loc, err := locate(doc, []document.Span{span}, false)
		if err != nil {
			return nil, err
		}
		result = append(result, WordingHighlight{Phrase: loc, Sentence: candidate.sentence, Message: candidate.advice})
		if len(result) == maxWordingHighlights {
			break
		}
	}
	return result, nil
}

// A group ends at punctuation, code, a skipped token or a coordinating
// conjunction. Never chop an overlong group at an arbitrary activation peak.
func strongestPhrase(b *document.Block, s *document.Sentence, part wording.Sentence, mean float64) wordingCandidate {
	var best wordingCandidate
	for i := 0; i < len(part.Tokens); {
		ti := part.Tokens[i]
		if !wordingWord(s.Tokens[ti]) {
			i++
			continue
		}
		j := i + 1
		for j < len(part.Tokens) && part.Tokens[j] == ti+j-i && wordingWord(s.Tokens[part.Tokens[j]]) {
			j++
		}
		candidate := wordingGroup(b, s, ti, part.Values[i:j], mean)
		if candidate.strength > 0 && (best.strength == 0 || compareWording(candidate, best) < 0) {
			best = candidate
		}
		i = j
	}
	return best
}

func wordingWord(t document.Token) bool {
	return t.Word && !t.Protected && t.Tag != "CC"
}

// Compare exact position outputs with the unrounded mean of this page,
// normalizing the excess by sqrt(length). No second inference or retagging.
func wordingGroup(b *document.Block, s *document.Sentence, start int, values []float32, mean float64) wordingCandidate {
	if len(values) < minPhraseWords || len(values) > maxPhraseWords {
		return wordingCandidate{}
	}
	sum := 0.0
	for _, v := range values {
		sum += float64(v) - mean
	}
	if sum <= 0 {
		return wordingCandidate{}
	}
	words := s.Tokens[start : start+len(values)]
	first, last := words[0].Start, words[len(words)-1].End
	if last-first > 256 {
		return wordingCandidate{}
	}
	spans := b.Spans(first, last)
	if len(spans) != 1 || spans[0].End-spans[0].Start > 256 || spans[0].Start < s.Span.Start || spans[0].End > s.Span.End {
		return wordingCandidate{}
	}
	return wordingCandidate{sentence: s.Span, phrase: spans[0], strength: sum / math.Sqrt(float64(len(values))),
		advice: wordingAdvice(s, words)}
}

func wordingAdvice(s *document.Sentence, words []document.Token) string {
	// Only suggest checking repetition when the related words are close
	// together. A repeated technical name can be essential.
	seen := map[string]bool{}
	for _, w := range words {
		key := strings.TrimSuffix(strings.TrimSuffix(w.Normal, "ed"), "es")
		if len(key) < 5 {
			continue
		}
		if seen[key] {
			return "Check the repeated wording. Keep both mentions if they refer to different things."
		}
		seen[key] = true
	}
	if s.Words >= 30 {
		return "Could you split this sentence without losing a condition or exception?"
	}
	switch words[0].Normal {
	case "this", "that", "it", "these", "those":
		if words[0].Tag == "PRP" || !strings.HasPrefix(words[1].Tag, "NN") {
			return "Is the reference clear? Try naming the subject or starting with the fact it introduces."
		}
	}
	return wordingContext
}
