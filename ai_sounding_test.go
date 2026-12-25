package unswell_test

import (
	"encoding/json"
	"math"
	"os"
	"strings"
	"testing"

	qt "github.com/frankban/quicktest"

	"github.com/stokaro/unswell"
	"github.com/stokaro/unswell/document"
	"github.com/stokaro/unswell/rule"
)

// plainProse is documentation that a person wrote, without any mark that the
// index counts. It is from the FAQ of ripgrep by Andrew Gallant, as it stood
// before 2021, which the author placed in the public domain (Unlicense). Two
// of its answers are joined.
var plainProse = "If you installed ripgrep through a different means (like your system's package manager), then please reach out " +
	"to the maintainer of that package to see whether it's possible to enable the PCRE2 feature. If you've given " +
	"ripgrep a particularly large pattern (or a large number of smaller patterns), then it is possible that it will " +
	"fail to compile because it hit a pre-set limit. Increasing the limit to 1GB does not necessarily mean that " +
	"ripgrep will use that much memory. The limit just says that it's allowed to (approximately) use that much memory " +
	"for constructing the regular expression. By default, ripgrep uses parallelism to execute its search because this " +
	"makes the search much faster on most modern systems. This in turn means that ripgrep has a non-deterministic " +
	"aspect to it, since the interleaving of threads during the execution of the program is itself non-deterministic. " +
	"This has the effect of printing results in a somewhat arbitrary order, and this order can change from run to run " +
	"of ripgrep. Most of the releases distributed by the ripgrep project here on GitHub will come bundled with PCRE2 " +
	"enabled. "

// assistantProse has none of the marks either and varies its sentences. An
// assistant wrote it for these tests, and only the wording reading hears that.
var assistantProse = "" +
	"When a request arrives, the server checks the token before anything else, because an expired token is the most common " +
	"reason for a rejection and the check costs almost nothing. Why first? Everything after it needs a read from the database. " +
	"If the token is valid, the handler loads the account, compares its plan with the limits of the endpoint, and only then " +
	"reads the body, which can be several megabytes for an upload. Small bodies stay in memory. A larger one goes to a " +
	"temporary file (the handler removes it once the response is sent), so that a slow client cannot hold the memory of a " +
	"worker for minutes. Does the order matter? It does: on a busy day about one request in fifty fails the first check, and " +
	"none of those reach the database or the disk. After the body is read, the handler validates each field, writes the row " +
	"inside one transaction, and answers with the identifier of the new record together with the time the server stored it. "

// evenProse is the page that the second reading is for: plain statements of
// the same length, one after the other, each opening with its subject.
var evenProse = strings.Repeat("The server reads the request and sends the response to the client. ", 16)

func aiSounding(c *qt.C, t *testing.T, name string, format document.Format, text string) *unswell.AISounding {
	c.Helper()
	engine, err := unswell.New(unswell.Options{})
	c.Assert(err, qt.IsNil)
	result, err := engine.Analyze(t.Context(), document.Source{Name: name, Format: format, Bytes: []byte(text)})
	c.Assert(err, qt.IsNil)
	return result.Documents[0].AISounding
}

// counts returns the count of each signal of the first reading, the marks.
func counts(index *unswell.AISounding) map[string]int {
	return countsOf(index, unswell.AIReadingMarks)
}

func countsOf(index *unswell.AISounding, reading string) map[string]int {
	result := map[string]int{}
	for _, signal := range index.Signals {
		if signal.Reading == reading {
			result[signal.Name] = signal.Count
		}
	}
	return result
}

func TestAISoundingIndexCountsItsMarks(t *testing.T) {
	c := qt.New(t)
	marked := "# \U0001F680 Fast client\n\n" +
		"The client is a powerful tool — it connects — then it waits. It is robust → and it retries.\n\n" +
		"- **Fast**: it starts quickly.\n- ⚡ It keeps one connection.\n- [ ] **Later**: more options.\n- A plain item.\n\n" +
		"```text\na — b → c \U0001F680 **bold**\n```\n\n" + plainProse + "\n"
	index := aiSounding(c, t, "guide.md", document.Markdown, marked)
	c.Assert(index, qt.IsNotNil)
	c.Assert(index.Status, qt.Equals, "available")
	c.Assert(counts(index), qt.DeepEquals, map[string]int{"em-dash": 2, "emoji-in-heading": 1, "emoji-at-list-item": 1,
		"arrow": 1, "stock-word": 2, "bold-label-in-list": 2})
	c.Assert(index.Level, qt.Equals, unswell.AISoundingHigh)
	c.Assert(index.Index >= 70 && index.Index <= 100, qt.IsTrue)
	for _, signal := range index.Signals {
		if signal.Reading == unswell.AIReadingMarks {
			c.Assert(signal.PerThousand, qt.Equals, 1000*float64(signal.Count)/float64(index.Words))
		}
	}
	c.Assert(index.Index, qt.Equals, index.Readings.Marks)
	c.Assert(countsOf(index, unswell.AIReadingRhythm), qt.DeepEquals, map[string]int{"plain-sentence-run": 0, "subject-opener-run": 0})
	// Every counted mark is listed in source order with the bytes it covers.
	var listed []string
	for _, mark := range index.Marks {
		listed = append(listed, mark.Signal+" "+marked[mark.Span.Start:mark.Span.End])
		position, err := document.Locate([]byte(marked), mark.Span.Start)
		c.Assert(err, qt.IsNil)
		c.Assert(mark.Start, qt.Equals, position)
	}
	c.Assert(listed, qt.DeepEquals, []string{"emoji-in-heading \U0001F680", "stock-word powerful", "em-dash —", "em-dash —",
		"stock-word robust", "arrow →", "bold-label-in-list **Fast**", "emoji-at-list-item ⚡", "bold-label-in-list **Later**"})
	c.Assert(index.Marks[1].Word, qt.Equals, "powerful")
	c.Assert(index.Marks[2].Word, qt.Equals, "")
}

func TestAISoundingIndexBoundsTheListedMarks(t *testing.T) {
	c := qt.New(t)
	index := aiSounding(c, t, "guide.md", document.Markdown, "# Client\n\n"+strings.Repeat("It connects — then it waits. ", 260)+"\n")
	c.Assert(counts(index)["em-dash"], qt.Equals, 260)
	c.Assert(index.Marks, qt.HasLen, 200)
}

func TestAISoundingIndexIsLowOnPlainProse(t *testing.T) {
	c := qt.New(t)
	index := aiSounding(c, t, "guide.md", document.Markdown, "# Client\n\n"+plainProse+"\n\n- A plain item.\n- Another item.\n")
	c.Assert(index.Status, qt.Equals, "available")
	c.Assert(index.Level, qt.Equals, unswell.AISoundingLow)
	c.Assert(index.Index, qt.Equals, 23)
	for _, signal := range index.Signals {
		c.Assert(signal.Count, qt.Equals, 0)
	}
}

// The first two readings hear nothing in either page. The third tells the page
// of a person from the page of an assistant.
func TestAISoundingWordingReadsWhatTheMarksDoNot(t *testing.T) {
	c := qt.New(t)
	person := aiSounding(c, t, "guide.md", document.Markdown, "# Client\n\n"+plainProse+"\n")
	assistant := aiSounding(c, t, "guide.md", document.Markdown, "# Client\n\n"+assistantProse+"\n")
	c.Assert(person.Readings.Marks, qt.Equals, assistant.Readings.Marks)
	c.Assert(person.Readings.Rhythm, qt.Equals, assistant.Readings.Rhythm)
	c.Assert(person.Reading(unswell.AIReadingWording) < 10, qt.IsTrue)
	c.Assert(assistant.Reading(unswell.AIReadingWording) >= 70, qt.IsTrue)
	c.Assert(assistant.Index, qt.Equals, assistant.Reading(unswell.AIReadingWording))
	c.Assert(assistant.Level, qt.Equals, unswell.AISoundingHigh)
	// The reading has no marks, so a high page of this kind lists none.
	listed, total := assistant.Listed()
	c.Assert(listed, qt.HasLen, 0)
	c.Assert(total, qt.Equals, 0)
}

// The index of a page does not depend on whether an enabled rule asked for
// part-of-speech tags.
func TestAISoundingWordingDoesNotDependOnTheRules(t *testing.T) {
	c := qt.New(t)
	text := "# Client\n\n" + assistantProse + "\n"
	full := aiSounding(c, t, "guide.md", document.Markdown, text)
	engine, err := unswell.New(unswell.Options{Rules: []rule.Rule{}})
	c.Assert(err, qt.IsNil)
	result, err := engine.Analyze(t.Context(), document.Source{Name: "guide.md", Format: document.Markdown, Bytes: []byte(text)})
	c.Assert(err, qt.IsNil)
	c.Assert(result.Documents[0].AISounding, qt.DeepEquals, full)
}

func TestAISoundingIndexFallsWhenMarksAreRemoved(t *testing.T) {
	c := qt.New(t)
	before := "# Client\n\nIt connects — then it waits — and it closes — on a timeout.\n\n" + plainProse + "\n"
	after := strings.ReplaceAll(before, " —", ",")
	first := aiSounding(c, t, "guide.md", document.Markdown, before)
	second := aiSounding(c, t, "guide.md", document.Markdown, after)
	c.Assert(first.Index > second.Index, qt.IsTrue, qt.Commentf("%d and %d", first.Index, second.Index))
	c.Assert(second.Index, qt.Equals, 23)
	// The wording is read apart from the marks: a dash reads as a comma there.
	c.Assert(first.Readings.Wording, qt.DeepEquals, second.Readings.Wording)
}

func TestAISoundingIndexIsNotGivenWhereItWasNotMeasured(t *testing.T) {
	c := qt.New(t)
	short := aiSounding(c, t, "guide.md", document.Markdown, "# Client\n\nIt connects — then it waits.\n")
	c.Assert(short.Status, qt.Equals, "too_short")
	c.Assert(short.Level, qt.Equals, "")
	c.Assert(short.Signals, qt.HasLen, 0)
	source := "package client\n\n// Start opens the connection — then it waits.\nfunc Start() {}\n"
	c.Assert(aiSounding(c, t, "client.go", document.Go, source), qt.IsNil)
	c.Assert(aiSounding(c, t, "notes.txt", document.Plain, plainProse+plainProse), qt.IsNil)
}

// The record of the index recounts its reading with the weights it publishes.
// This test fails when the product and the record part.
func TestAISoundingIndexUsesTheWeightsOfItsRecord(t *testing.T) {
	c := qt.New(t)
	data, err := os.ReadFile("research/reviews/2026-11-12-human-reference/results.json")
	c.Assert(err, qt.IsNil)
	var record struct {
		PageIndex struct {
			Weights map[string]float64 `json:"weights"`
			Bias    float64            `json:"bias"`
		} `json:"page_index"`
	}
	c.Assert(json.Unmarshal(data, &record), qt.IsNil)
	c.Assert(record.PageIndex.Weights, qt.HasLen, 6)
	pages := map[string]string{
		"em-dash":            "It connects — then it waits. It sends — then it reads. It closes — then it stops.",
		"emoji-in-heading":   "## \U0001F680 Start\n\nIt starts.\n\n## \U0001F680 Speed\n\nIt runs.\n\n## \U0001F680 Stop\n\nIt stops.",
		"emoji-at-list-item": "- \U0001F680 It starts.\n- \U0001F680 It runs.\n- \U0001F680 It stops.",
		"arrow":              "The request goes from the client → the proxy → the server → the store.",
		"stock-word":         "It is a seamless client with a robust parser and a powerful cache.",
		"bold-label-in-list": "- **Start**: it starts.\n- **Run**: it runs.\n- **Stop**: it stops.",
	}
	for name, marked := range pages {
		index := aiSounding(c, t, "guide.md", document.Markdown, "# Client\n\n"+marked+"\n\n"+plainProse+"\n")
		c.Assert(counts(index)[name], qt.Equals, 3, qt.Commentf(name))
		score := record.PageIndex.Bias
		for _, signal := range index.Signals {
			if signal.Reading != unswell.AIReadingMarks {
				continue
			}
			weight, known := record.PageIndex.Weights[signal.Name]
			c.Assert(known, qt.IsTrue, qt.Commentf(signal.Name))
			score += weight * math.Log1p(signal.PerThousand)
		}
		expected := int(math.Round(100 / (1 + math.Exp(-score))))
		c.Assert(index.Readings.Marks, qt.Equals, expected, qt.Commentf(name))
		c.Assert(index.Index, qt.Equals, max(expected, index.Reading(unswell.AIReadingWording)), qt.Commentf(name))
		// The page sits in the middle of the scale, where a changed weight moves the index.
		c.Assert(expected > 40 && expected < 90, qt.IsTrue, qt.Commentf("%s: %d", name, expected))
	}
}
