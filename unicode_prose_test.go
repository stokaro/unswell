package unswell_test

import (
	"fmt"
	"strings"
	"testing"

	qt "github.com/frankban/quicktest"

	"github.com/stokaro/unswell"
	"github.com/stokaro/unswell/document"
)

const hiddenRule = "format.hidden-character"

func TestHiddenCharactersCannotSplitAnEditorialPhrase(t *testing.T) {
	engine, err := unswell.New(unswell.Options{Config: []byte("version: 1\nextends: [builtin:strict-v1]\n")})
	qt.New(t).Assert(err, qt.IsNil)
	const tail = " that the client retries a request only after a connection failure.\n"
	cases := []struct {
		name, phrase, word, code string
		matches                  bool
	}{
		{"plain", "It is important to note", "", "", true},
		{"nbsp", "It is important\u00a0to note", "", "", true},
		{"narrow nbsp", "It is important\u202fto note", "", "", true},
		{"thin space", "It is important\u2009to note", "", "", true},
		{"ideographic space", "It is important to\u3000note", "", "", true},
		{"zero-width space", "It is impor\u200btant to note", "impor\u200btant", "U+200B ZERO WIDTH SPACE", true},
		{"word end", "It is important\u200b to note", "important\u200b", "U+200B", true},
		{"joiner", "It is important to no\u200dte", "no\u200dte", "U+200D", true},
		{"word joiner", "It is impor\u2060tant to note", "impor\u2060tant", "U+2060", true},
		{"soft hyphen", "It is impor\u00adtant to note", "impor\u00adtant", "U+00AD", true},
		{"byte order mark inside word", "It is important to no\ufeffte", "no\ufeffte", "U+FEFF", true},
		{"variation selector", "It is important to no\ufe0fte", "no\ufe0fte", "U+FE0F", true},
		{"tag", "It is important to no\U000e0061te", "no\U000e0061te", "U+E0061", true},
		{"bidi override", "It is \u202eimportant to note", "\u202eimportant", "U+202E", true},
		{"direction mark", "It\u200e is important to note", "It\u200e", "U+200E", true},
		{"Cyrillic o", "It is imp\u043ertant to note", "imp\u043ertant", "U+043E", false},
		{"Cyrillic e", "It is important to not\u0435", "not\u0435", "U+0435", false},
		{"Greek omicron", "It is important to n\u03bfte", "n\u03bfte", "U+03BF", false},
		{"fullwidth", "It is important to \uff4e\uff4f\uff54\uff45", "\uff4e\uff4f\uff54\uff45", "U+FF4E", false},
		{"protected boundary", "It is impor`\u200b`tant to note", "", "", false},
	}
	for _, tc := range cases {
		t.Run(tc.name, func(t *testing.T) {
			c := qt.New(t)
			text := "# Retry policy\n\n" + tc.phrase + tail
			got, err := engine.Analyze(t.Context(), document.Source{Name: "guide.md", Format: document.Markdown, Bytes: []byte(text)})
			c.Assert(err, qt.IsNil)
			phrase := findingsOf(got, "filler.announced-importance")
			if tc.matches {
				c.Assert(phrase, qt.HasLen, 1)
				c.Assert(got.Gate.Passed, qt.IsFalse)
				span := phrase[0].Primary.Span
				c.Assert(text[span.Start:span.End], qt.Equals, tc.phrase+" that")
			} else {
				c.Assert(phrase, qt.HasLen, 0)
			}
			hidden := findingsOf(got, hiddenRule)
			if tc.word == "" {
				c.Assert(hidden, qt.HasLen, 0)
				return
			}
			c.Assert(hidden, qt.HasLen, 1)
			c.Assert(hidden[0].Message, qt.Contains, tc.code)
			location := hidden[0].Primary
			c.Assert(location.Segments, qt.DeepEquals, []document.Span{location.Span})
			c.Assert(text[location.Span.Start:location.Span.End], qt.Equals, tc.word)
			original, err := document.Locate([]byte(text), strings.Index(text, tc.word))
			c.Assert(err, qt.IsNil)
			c.Assert(location.Start, qt.Equals, original)
		})
	}
}

func TestHiddenCharacterRuleRespectsProseBoundariesAndTypography(t *testing.T) {
	engine := singleRuleEngine(t, hiddenRule, "{}", "")
	for _, tc := range []struct {
		name   string
		format document.Format
		text   string
	}{
		{"emoji", document.Markdown, "The client shows ☀️, ↔️, 🀄️, 👨‍👩‍👧‍👦, 👩🏽‍💻, and 1️⃣."},
		{"subdivision flag", document.Markdown, "The region uses " +
			"\U0001f3f4\U000e0067\U000e0062\U000e0065\U000e006e\U000e0067\U000e007f as its flag."},
		{"Persian", document.Markdown, "The Persian word می\u200cروم belongs in this sentence."},
		{"Devanagari", document.Markdown, "The word क्\u200dष uses a joiner in Devanagari."},
		{"right to left", document.Markdown, "The Arabic word \u200fسلام\u200e belongs in this sentence."},
		{"units and ordinary punctuation", document.Markdown,
			"It takes 10\u00a0MB, 6 μs, 2 kΩ, and Δt. Use an end\u2011to\u2010end test\u2015then read it."},
		{"protected material", document.Markdown,
			"Use `impor\u200btant` and https://example.com/impor\u200btant.\n\n~~~text\nimpor\u200btant\n~~~\n"},
		{"Markdown BOM", document.Markdown, "\ufeff# Title\n\nThe client sends a request."},
		{"plain BOM", document.Plain, "\ufeffThe client sends a request."},
		{"Python BOM", document.Python, "\ufeff# The client sends a request.\n"},
	} {
		t.Run(tc.name, func(t *testing.T) {
			c := qt.New(t)
			got, err := engine.Analyze(t.Context(), document.Source{Name: "input", Format: tc.format, Bytes: []byte(tc.text)})
			c.Assert(err, qt.IsNil)
			c.Assert(got.Findings, qt.HasLen, 0)
		})
	}
}

func TestUnicodeProseKeepsPageReadingsAndMappedEntitySpans(t *testing.T) {
	const page = "# Getting started\n\n" +
		"Relay is a seamless queue for background jobs — it keeps each job in one table — and a worker takes the next job when it is free. " +
		"The scheduler is robust under load, and the dashboard gives a comprehensive view of every queue that the service owns today.\n\n" +
		"## How a job moves\n\n" +
		"A client writes a job, the scheduler picks a worker, and the worker reports the result. " +
		"The worker can leverage the same connection for the report, so no second round trip is needed for it. " +
		"When the worker fails, the scheduler waits for the lease to end and gives the job to another worker. " +
		"The powerful part is the lease — no job runs twice at the same time. " +
		"Operators read the state of a queue from the dashboard, and they can pause a queue there while they repair a worker.\n\n" +
		"## Retries\n\n" +
		"A failed job runs again after a delay that grows with each attempt — one second at first, then two, then four. " +
		"A queue with a higher number is read before a queue with a lower one. " +
		"Each worker holds a lease on its job, and the lease ends when the worker stops.\n"
	hidden := strings.NewReplacer("seamless", "seam\u200bless", "robust", "rob\u200bust", "comprehensive", "compre\u200bhensive",
		"leverage", "lever\u200bage", "powerful", "power\u200bful", "—", "\u2015").Replace(page)
	entity := strings.NewReplacer("seamless", "seam&#8203;less", "robust", "rob&shy;ust").Replace(page)
	for _, profile := range []string{"technical", "strict"} {
		t.Run(profile, func(t *testing.T) {
			c := qt.New(t)
			engine, err := unswell.New(unswell.Options{Config: fmt.Appendf(nil, "version: 1\nextends: [builtin:%s-v1]\n", profile)})
			c.Assert(err, qt.IsNil)
			read := func(text string) unswell.DocumentResult {
				return checkUnicodeReadings(c, t, engine, text, page)
			}
			want := read(page)
			for _, text := range []string{hidden, entity} {
				got := read(text)
				c.Assert(got.AISounding.Readings, qt.DeepEquals, want.AISounding.Readings)
				c.Assert(got.AISounding.Index, qt.Equals, want.AISounding.Index)
				c.Assert(got.AISounding.Signals, qt.DeepEquals, want.AISounding.Signals)
			}
		})
	}
	engine := singleRuleEngine(t, hiddenRule, "{}", "")
	result, err := engine.Analyze(t.Context(), document.Source{Name: "guide.md", Format: document.Markdown, Bytes: []byte(entity)})
	c := qt.New(t)
	c.Assert(err, qt.IsNil)
	c.Assert(result.Findings, qt.HasLen, 2)
	for i, word := range []string{"seam&#8203;less", "rob&shy;ust"} {
		span := result.Findings[i].Primary.Span
		c.Assert(entity[span.Start:span.End], qt.Equals, word)
	}
}

func checkUnicodeReadings(c *qt.C, t *testing.T, engine *unswell.Engine, text, page string) unswell.DocumentResult {
	t.Helper()
	analyze := func(src string) unswell.Result {
		result, err := engine.AnalyzeAll(t.Context(), []document.Source{{Name: "guide.md", Format: document.Markdown, Bytes: []byte(src)}})
		c.Assert(err, qt.IsNil)
		return result
	}
	ids := func(result unswell.Result) []string {
		var resultIDs []string
		for _, finding := range result.Findings {
			if finding.RuleID != hiddenRule {
				resultIDs = append(resultIDs, finding.RuleID)
			}
		}
		return resultIDs
	}
	result := analyze(text)
	c.Assert(ids(result), qt.DeepEquals, ids(analyze(page)))
	return result.Documents[0]
}

func TestUnicodeHyphensKeepStockWordsAndEmDashAliasesCount(t *testing.T) {
	engine, err := unswell.New(unswell.Options{Config: []byte("version: 1\nextends: [builtin:strict-v1]\n")})
	c := qt.New(t)
	c.Assert(err, qt.IsNil)
	const aliases = "\u2015\u2e3a\u2e3b\ufe58"
	for _, hyphen := range []string{"-", "\u2010", "\u2011"} {
		text := strings.ReplaceAll("Use a state-of-the-art, cutting-edge, battle-tested client.", "-", hyphen) + " "
		for _, dash := range aliases {
			text += "The client " + string(dash) + " after it gets a reply from the service that stores the data. "
		}
		got, err := engine.AnalyzeAll(t.Context(), []document.Source{{Name: "guide.md", Format: document.Markdown, Bytes: []byte(text)}})
		c.Assert(err, qt.IsNil)
		for _, ruleID := range []string{"format.em-dash-frequency", "format.em-dash-density"} {
			findings := findingsOf(got, ruleID)
			c.Assert(findings, qt.HasLen, 1)
			c.Assert(findings[0].Evidence.Occurrences, qt.HasLen, 4)
		}
		for _, signal := range got.Documents[0].AISounding.Signals {
			switch signal.Name {
			case "stock-word":
				c.Assert(signal.Count, qt.Equals, 3)
			case "em-dash":
				c.Assert(signal.Count, qt.Equals, 4)
			}
		}
	}
}
