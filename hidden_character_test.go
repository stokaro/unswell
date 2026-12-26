package unswell_test

import (
	"strings"
	"testing"

	qt "github.com/frankban/quicktest"

	"github.com/stokaro/unswell"
	"github.com/stokaro/unswell/document"
)

const hiddenRule = "format.hidden-character"

// noteProse is the sentence of issue 675, with "important" and "note" cut in two.
const noteProse = "It is important to note that the client retries a request only after a connection failure.\n"

func analyzed(c *qt.C, t *testing.T, config, name string, format document.Format, text string) unswell.RunResult {
	c.Helper()
	engine, err := unswell.New(unswell.Options{Config: []byte(config)})
	c.Assert(err, qt.IsNil)
	result, err := engine.Analyze(t.Context(), document.Source{Name: name, Format: format, Bytes: []byte(text)})
	c.Assert(err, qt.IsNil)
	return result
}

// sourceOf returns the bytes under the findings of one rule.
func sourceOf(result unswell.RunResult, rule, text string) []string {
	found := []string{}
	for _, finding := range result.Findings {
		if finding.RuleID == rule {
			found = append(found, text[finding.Primary.Span.Start:finding.Primary.Span.End])
		}
	}
	return found
}

// hiddenMessages returns the messages of the rule for hidden characters.
func hiddenMessages(result unswell.RunResult) []string {
	found := []string{}
	for _, finding := range result.Findings {
		if finding.RuleID == hiddenRule {
			found = append(found, finding.Message)
		}
	}
	return found
}

func TestAHiddenCharacterDoesNotHideAWord(t *testing.T) {
	const strict = "version: 1\nextends: [builtin:strict-v1]\n"
	for _, tc := range []struct{ name, old, new, named, message string }{
		{"no-break space", "important to", "important\u00a0to", "", ""},
		{"narrow no-break space", "important to", "important\u202fto", "", ""},
		{"thin space", "important to", "important\u2009to", "", ""},
		{"ideographic space", "to note", "to\u3000note", "", ""},
		{"zero-width space", "important", "impor\u200btant", "impor\u200btant",
			`Delete U+200B ZERO WIDTH SPACE in "important"; a reader does not see it.`},
		{"zero-width space after", "important", "important\u200b", "important\u200b",
			`Delete U+200B ZERO WIDTH SPACE after "important"; a reader does not see it.`},
		{"zero-width joiner", "note", "no\u200dte", "no\u200dte", `Delete U+200D ZERO WIDTH JOINER in "note"; a reader does not see it.`},
		{"word joiner", "important", "impor\u2060tant", "impor\u2060tant",
			`Delete U+2060 WORD JOINER in "important"; a reader does not see it.`},
		{"soft hyphen", "important", "impor\u00adtant", "impor\u00adtant",
			`Delete U+00AD SOFT HYPHEN in "important"; a reader does not see it.`},
		{"zero-width no-break space", "note", "no\ufeffte", "no\ufeffte",
			`Delete U+FEFF ZERO WIDTH NO-BREAK SPACE in "note"; a reader does not see it.`},
		{"variation selector", "note", "no\ufe0fte", "no\ufe0fte",
			`Delete U+FE0F VARIATION SELECTOR-16 in "note"; a reader does not see it.`},
		{"tag character", "note", "no\U000E0061te", "no\U000E0061te",
			`Delete U+E0061 TAG LATIN SMALL LETTER A in "note"; a reader does not see it.`},
		{"override before", "important", "\u202eimportant", "\u202eimportant",
			`Delete U+202E RIGHT-TO-LEFT OVERRIDE before "important"; a reader does not see it.`},
		{"direction mark after", "It is", "It\u200e is", "It\u200e", `Delete U+200E LEFT-TO-RIGHT MARK after "It"; a reader does not see it.`},
		{"character reference", "important", "impor&#8203;tant", "impor&#8203;tant",
			`Delete U+200B ZERO WIDTH SPACE in "important"; a reader does not see it.`},
		{"named reference", "note", "no&shy;te", "no&shy;te", `Delete U+00AD SOFT HYPHEN in "note"; a reader does not see it.`},
		{"two characters", "important", "im\u200bpor\u00adtant", "im\u200bpor\u00adtant",
			`Delete U+200B ZERO WIDTH SPACE and U+00AD SOFT HYPHEN in "important"; a reader does not see it.`},
	} {
		t.Run(tc.name, func(t *testing.T) {
			c := qt.New(t)
			text := strings.Replace(noteProse, tc.old, tc.new, 1)
			c.Assert(text, qt.Not(qt.Equals), noteProse)
			result := analyzed(c, t, strict, "draft.md", document.Markdown, text)
			phrase, _, _ := strings.Cut(text, " the client")
			c.Assert(sourceOf(result, "filler.announced-importance", text), qt.DeepEquals, []string{phrase})
			c.Assert(result.Gate.Passed, qt.IsFalse)
			if tc.named == "" {
				c.Assert(sourceOf(result, hiddenRule, text), qt.HasLen, 0)
				return
			}
			c.Assert(sourceOf(result, hiddenRule, text), qt.DeepEquals, []string{tc.named})
			c.Assert(hiddenMessages(result), qt.DeepEquals, []string{tc.message})
		})
	}
}

func TestALookalikeLetterIsNamed(t *testing.T) {
	for _, tc := range []struct{ name, old, new, message string }{
		{"cyrillic o", "important", "imp\u043ertant",
			"Type plain Latin letters in \"imp\u043ertant\"; it holds U+043E CYRILLIC SMALL LETTER O."},
		{"cyrillic ie", "note", "not\u0435", "Type plain Latin letters in \"not\u0435\"; it holds U+0435 CYRILLIC SMALL LETTER IE."},
		{"greek omicron", "note", "n\u03bfte", "Type plain Latin letters in \"n\u03bfte\"; it holds U+03BF GREEK SMALL LETTER OMICRON."},
		{"fullwidth", "note", "\uff4e\uff4f\uff54\uff45", "Type plain Latin letters in \"\uff4e\uff4f\uff54\uff45\"; it holds " +
			"U+FF4E FULLWIDTH LATIN SMALL LETTER N, U+FF4F FULLWIDTH LATIN SMALL LETTER O, U+FF54 FULLWIDTH LATIN SMALL LETTER T and 1 more."},
		{"with a hidden character", "note", "n\u043e\u200bte", "Delete U+200B ZERO WIDTH SPACE in \"n\u043ete\"; a reader does not see it. " +
			"Type plain Latin letters in \"n\u043ete\"; it holds U+043E CYRILLIC SMALL LETTER O."},
	} {
		t.Run(tc.name, func(t *testing.T) {
			c := qt.New(t)
			text := strings.Replace(noteProse, tc.old, tc.new, 1)
			result := analyzed(c, t, "", "draft.md", document.Markdown, text)
			c.Assert(sourceOf(result, hiddenRule, text), qt.DeepEquals, []string{tc.new})
			c.Assert(hiddenMessages(result), qt.DeepEquals, []string{tc.message})
			c.Assert(result.Gate.Passed, qt.IsTrue)
		})
	}
}

func TestACharacterThatBelongsToTheTextIsNotReported(t *testing.T) {
	for _, tc := range []struct {
		name, text string
		found      int
	}{
		{"emoji with a selector", "Close the client \u26a0\ufe0f before the server stops.", 0},
		{"family with joiners", "The \U0001F468\u200d\U0001F469\u200d\U0001F467 icon names an account with members.", 0},
		{"joiner after a selector", "The \u2764\ufe0f\u200d\U0001F525 icon marks a busy host.", 0},
		{"skin tone", "Wave \U0001F44B\U0001F3FD\u200d\u2642\ufe0f at the operator.", 0},
		{"keycap", "Press 1\ufe0f\u20e3 to start the server.", 0},
		{"information sign", "\u2139\ufe0f The server starts first.", 0},
		{"flag of a subdivision", "The \U0001F3F4\U000E0067\U000E0062\U000E0073\U000E0063\U000E0074\U000E007F flag stands for Scotland.", 0},
		{"pirate flag", "The \U0001F3F4\u200d\u2620\ufe0f flag marks a test host.", 0},
		{"persian non-joiner", "The label \u0645\u06cc\u200c\u062e\u0648\u0627\u0647\u0645 opens the form.", 0},
		{"devanagari joiner", "The label \u0915\u094d\u200d\u0937 opens the form of the client.", 0},
		{"direction mark beside hebrew", "The label \u05e9\u05dc\u05d5\u05dd\u200e (client) opens the form.", 0},
		{"ideographic variant", "The name \u845b\U000E0100 stands in the list of clients.", 0},
		{"no-break space", "The cache holds 10\u00a0MB of data for each client.", 0},
		{"units", "The client waits 5 \u03bcs, and the resistor has 3 k\u03a9 at \u0394t.", 0},
		{"name with a greek letter", "The receptor PPAR\u03b3 stands in the list of proteins.", 0},
		{"cyrillic word", "The label \u0441\u0435\u0440\u0432\u0435\u0440 opens the form of the client.", 0},
		{"byte order mark", "\ufeffThe client closes the connection.", 0},
		{"code span and link", "Run `a\u200bb` and open https://example.com/a\u200bb after the client stops.", 0},
		{"paragraph of a hidden character", "The client waits.\n\n\u200b\n\nThe server starts.", 0},

		{"selector left by an emoji", "## \ufe0f Architecture\n\nThe client waits.", 1},
		{"second selector", "Close the client \u26a0\ufe0f\ufe0f before the server stops.", 1},
		{"supplementary selector after an emoji", "Close the client \u26a0\U000E0110 before the server stops.", 1},
		{"unfinished tag sequence", "The \U0001F3F4\U000E0067\U000E0062 flag stands for a country.", 1},
		{"non-joiner between latin letters", "The cli\u200cent waits for the server.", 1},
		{"direction mark in latin text", "The client\u200e waits for the server.", 1},
		{"override beside hebrew", "The label \u05e9\u05dc\u05d5\u05dd\u202e opens the form of the client.", 1},
		{"byte order mark in the middle", "The client waits. \ufeffThe server starts.", 1},
		{"two words", "The cli\u200bent waits for the ser\u200bver.", 2},
	} {
		t.Run(tc.name, func(t *testing.T) {
			c := qt.New(t)
			result := analyzed(c, t, "", "guide.md", document.Markdown, tc.text+"\n")
			c.Assert(hiddenMessages(result), qt.HasLen, tc.found, qt.Commentf("%v", hiddenMessages(result)))
		})
	}
}

func TestAGatedPhraseIsFoundBehindAHiddenCharacter(t *testing.T) {
	const config = "version: 1\nextends: [builtin:technical-v1]\nrules:\n  policy.banned-phrases:\n" +
		"    gate: forbid\n    parameters:\n      phrases: [leverage synergies]\n"
	for _, tc := range []struct {
		name, phrase   string
		passed, hidden bool
	}{
		{"plain", "leverage synergies", false, false},
		{"zero-width space", "lever\u200bage synergies", false, true},
		{"soft hyphen", "leverage syner\u00adgies", false, true},
		{"word joiner", "leverage \u2060synergies", false, true},
		{"cyrillic letter", "l\u0435verage synergies", true, true},
	} {
		t.Run(tc.name, func(t *testing.T) {
			c := qt.New(t)
			text := "The two teams " + tc.phrase + " between the billing service and the ledger.\n"
			result := analyzed(c, t, config, "draft.md", document.Markdown, text)
			c.Assert(result.Gate.Passed, qt.Equals, tc.passed)
			c.Assert(len(sourceOf(result, hiddenRule, text)) == 1, qt.Equals, tc.hidden)
			if !tc.passed {
				c.Assert(sourceOf(result, "policy.banned-phrases", text), qt.DeepEquals, []string{tc.phrase})
			}
		})
	}
}

func TestAConfiguredPhraseCanHoldTheSameCharacters(t *testing.T) {
	c := qt.New(t)
	config := "version: 1\nrules:\n  policy.banned-phrases:\n    parameters:\n      phrases: [\"cutting\u2011edge cli\u200bent\"]\n"
	text := "This is a cutting-edge client.\n"
	c.Assert(sourceOf(analyzed(c, t, config, "draft.md", document.Markdown, text), "policy.banned-phrases", text), qt.DeepEquals,
		[]string{"cutting-edge client"})
	blank := "version: 1\nrules:\n  policy.banned-phrases:\n    parameters:\n      phrases: [\"\\u200b\"]\n"
	_, err := unswell.New(unswell.Options{Config: []byte(blank)})
	c.Assert(err, qt.ErrorMatches, ".*phrases must contain a character that a reader sees.*")
}

func TestHiddenCharactersInSourceCode(t *testing.T) {
	c := qt.New(t)
	text := "package client\n\n// The cli\u200bent waits for the server.\nvar note = \"The ser\\u200bver starts before the client.\"\n" +
		"var code = \"\\xe2\\x80\\x8b The server starts before the client.\"\n"
	result := analyzed(c, t, "", "client.go", document.Go, text)
	c.Assert(sourceOf(result, hiddenRule, text), qt.DeepEquals, []string{"cli\u200bent", `ser\u200bver`, `\xe2\x80\x8b The`})
}

// lookalikePage is the page of issue 675. The copy has a zero-width space in
// each stock word and a horizontal bar for each em dash.
var lookalikePage = strings.Join([]string{
	"# Getting started",
	"Relay is a seamless queue for background jobs — it keeps each job in one table — and a worker takes the next job when it is " +
		"free. The scheduler is robust under load, and the dashboard gives a comprehensive view of every queue that the service owns today.",
	"## How a job moves",
	"A client writes a job, the scheduler picks a worker, and the worker reports the result. The worker can leverage the same " +
		"connection for the report, so no second round trip is needed for it. When the worker fails, the scheduler waits for the lease " +
		"to end and gives the job to another worker. The powerful part is the lease — no job runs twice at the same time. Operators " +
		"read the state of a queue from the dashboard, and they can pause a queue there while they repair a worker.",
	"## Retries",
	"A failed job runs again after a delay that grows with each attempt — one second at first, then two, then four. A queue with " +
		"a higher number is read before a queue with a lower one. Each worker holds a lease on its job, and the lease ends when the " +
		"worker stops.",
}, "\n\n") + "\n"

func TestACopyWithHiddenCharactersHasTheMarksOfItsPage(t *testing.T) {
	copied := strings.NewReplacer("seamless", "seam\u200bless", "robust", "rob\u200bust", "comprehensive", "compre\u200bhensive",
		"leverage", "lever\u200bage", "powerful", "power\u200bful", "—", "\u2015").Replace(lookalikePage)
	for _, profile := range []string{"technical", "strict"} {
		t.Run(profile, func(t *testing.T) {
			c := qt.New(t)
			config := "version: 1\nextends: [builtin:" + profile + "-v1]\n"
			page := analyzed(c, t, config, "page.md", document.Markdown, lookalikePage)
			other := analyzed(c, t, config, "copy.md", document.Markdown, copied)
			c.Assert(other.Documents[0].AISounding.Signals, qt.DeepEquals, page.Documents[0].AISounding.Signals)
			c.Assert(other.Documents[0].AISounding.Readings, qt.DeepEquals, page.Documents[0].AISounding.Readings)
			c.Assert(counts(page.Documents[0].AISounding)["em-dash"], qt.Equals, 4)
			c.Assert(counts(page.Documents[0].AISounding)["stock-word"], qt.Equals, 5)
			c.Assert(rulesOf(other, hiddenRule), qt.DeepEquals, rulesOf(page, hiddenRule))
			c.Assert(sourceOf(other, hiddenRule, copied), qt.HasLen, 5)
			fixed, count := unswell.RemoveAIMarks([]byte(copied), other.Documents[0].AISounding.Marks)
			want, _ := unswell.RemoveAIMarks([]byte(lookalikePage), page.Documents[0].AISounding.Marks)
			c.Assert(count, qt.Equals, 4)
			c.Assert(document.Readable(string(fixed)), qt.Equals, string(want))
		})
	}
}

// rulesOf lists the rules of a result with a finding, without one of them.
func rulesOf(result unswell.RunResult, without string) []string {
	var found []string
	for _, finding := range result.Findings {
		if finding.RuleID != without {
			found = append(found, finding.RuleID)
		}
	}
	return found
}

func TestLookalikeDashesAndHyphensCountAsWhatTheyLookLike(t *testing.T) {
	c := qt.New(t)
	page := "# Client\n\nIt connects @ then waits. It keeps the socket @ for a while.\n\n- It closes @ on a timeout.\n"
	for _, dash := range []string{"\u2014", "\u2015", "\u2e3a", "\u2e3b", "\ufe58", "&#8213;"} {
		text := strings.ReplaceAll(page, "@", dash)
		result := analyzed(c, t, "", "guide.md", document.Markdown, text)
		c.Assert(sourceOf(result, "format.em-dash-frequency", text), qt.DeepEquals, []string{dash})
		c.Assert(sourceOf(result, hiddenRule, text), qt.HasLen, 0)
	}
	for _, hyphen := range []string{"-", "\u2010", "\u2011"} {
		page := plainProse + strings.ReplaceAll("It has a state@of@the@art store, a cutting@edge cache, and a battle@tested queue.", "@", hyphen)
		c.Assert(counts(aiSounding(c, t, "page.md", document.Markdown, page))["stock-word"], qt.Equals, 3)
	}
}

func TestAStockWordIsCountedBehindACharacterReference(t *testing.T) {
	c := qt.New(t)
	for _, words := range []string{"a seamless and robust store", "a seam&#8203;less and rob&shy;ust store"} {
		index := aiSounding(c, t, "page.md", document.Markdown, plainProse+"It has "+words+".\n")
		c.Assert(counts(index)["stock-word"], qt.Equals, 2, qt.Commentf("%s", words))
	}
}

func TestAByteOrderMarkAtTheStartChangesNothing(t *testing.T) {
	for _, tc := range []struct {
		name, text string
		format     document.Format
	}{
		{"guide.md", noteProse, document.Markdown},
		{"notes.txt", noteProse, document.Plain},
		{"app.py", "# " + noteProse, document.Python},
	} {
		t.Run(tc.name, func(t *testing.T) {
			c := qt.New(t)
			plain := analyzed(c, t, "", tc.name, tc.format, tc.text)
			marked := analyzed(c, t, "", tc.name, tc.format, "\ufeff"+tc.text)
			c.Assert(rulesOf(plain, ""), qt.DeepEquals, []string{"filler.announced-importance"})
			c.Assert(rulesOf(marked, ""), qt.DeepEquals, rulesOf(plain, ""))
			c.Assert(marked.Findings[0].Primary.Span.Start, qt.Equals, plain.Findings[0].Primary.Span.Start+len("\ufeff"))
			c.Assert(marked.Documents[0].ProseWords, qt.Equals, plain.Documents[0].ProseWords)
		})
	}
}

func TestMarksAreFoundBesideAHiddenCharacter(t *testing.T) {
	c := qt.New(t)
	for _, item := range []string{"**Fast start:** it opens the socket", "**\ufe0f Fast start:** it opens the socket",
		"\u200b**Fast start:** it opens the socket"} {
		index := aiSounding(c, t, "page.md", document.Markdown, plainProse+"\n\n- "+item+"\n")
		c.Assert(counts(index)["bold-label-in-list"], qt.Equals, 1, qt.Commentf("%q", item))
	}
	for _, item := range []string{"\U0001F680 it opens the socket", "\u200b\U0001F680\ufe0f it opens the socket"} {
		index := aiSounding(c, t, "page.md", document.Markdown, plainProse+"\n\n- "+item+"\n")
		c.Assert(counts(index)["emoji-at-list-item"], qt.Equals, 1, qt.Commentf("%q", item))
	}
	text := plainProse + "The build \u21d2\ufe0e the test.\n"
	index := aiSounding(c, t, "page.md", document.Markdown, text)
	fixed, _ := unswell.RemoveAIMarks([]byte(text), index.Marks)
	c.Assert(string(fixed), qt.Equals, plainProse+"The build => the test.\n")
}

func TestABaselineAcceptsAHiddenCharacter(t *testing.T) {
	c := qt.New(t)
	engine, err := unswell.New(unswell.Options{CollectBaseline: true})
	c.Assert(err, qt.IsNil)
	text := "The cli\u200bent waits.\n\n## \ufe0f Start\n\nThe \u200b server starts.\n"
	result, err := engine.Analyze(t.Context(), document.Source{Name: "guide.md", Format: document.Markdown, Bytes: []byte(text)})
	c.Assert(err, qt.IsNil)
	c.Assert(hiddenMessages(result), qt.HasLen, 3)
}
