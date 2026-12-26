package wording_test

import (
	"crypto/sha256"
	"io/fs"
	"math"
	"os"
	"slices"
	"strings"
	"testing"

	qt "github.com/frankban/quicktest"

	"github.com/stokaro/unswell/document"
	"github.com/stokaro/unswell/extract"
	"github.com/stokaro/unswell/internal/wording"
	"github.com/stokaro/unswell/nlp"
	"github.com/stokaro/unswell/nlp/english"
)

func page(tb testing.TB, source string) document.Document {
	tb.Helper()
	c := qt.New(tb)
	input := document.Source{Name: "guide.md", Format: document.Markdown, Bytes: []byte(source)}
	doc, err := extract.Parse(tb.Context(), input, extract.Options{})
	c.Assert(err, qt.IsNil)
	provider, err := english.New()
	c.Assert(err, qt.IsNil)
	for index := range doc.Blocks {
		block := &doc.Blocks[index]
		block.Sentences, err = provider.Analyze(tb.Context(), block.MappedText, []nlp.Capability{nlp.Tokens, nlp.Sentences, nlp.POS})
		c.Assert(err, qt.IsNil)
	}
	return doc
}

// edges holds the tokens that the network reads in a special way: an emoji, an
// em dash, an arrow, a check mark, code, numbers, mixed capitals, letters
// outside ASCII, and table cells.
const edges = "# \U0001F680 HTTP retries — v2.1\n\nThe `client` waits 30 s → then it retries. iOS and GitHub count 1,000 rows.\n\n" +
	"- **Fast**: McDonald runs it — twice.\n- ✅\n\n| Name | Value |\n| --- | --- |\n| a cell | never read |\n\n" +
	"Café ÉCOLE it’s 5–7 or ~90% of N.\n"

// The expected logits come from the network in PyTorch, where it was fitted.
func TestScoreMatchesTheFittedNetwork(t *testing.T) {
	c := qt.New(t)
	network, err := wording.Load()
	c.Assert(err, qt.IsNil)
	for _, row := range []struct {
		name, source string
		logit        float64
	}{
		{"special tokens", edges, 4.342348},
		{"shorter than a window", "Hi.\n", -1.384861},
	} {
		t.Run(row.name, func(t *testing.T) {
			c := qt.New(t)
			logit, ok := network.Score(page(t, row.source))
			c.Assert(ok, qt.IsTrue)
			c.Assert(math.Abs(logit-row.logit) < 1e-4, qt.IsTrue, qt.Commentf("%f, not %f", logit, row.logit))
		})
	}
}

func TestScoreIsNotGivenWithoutProse(t *testing.T) {
	c := qt.New(t)
	network, err := wording.Load()
	c.Assert(err, qt.IsNil)
	_, ok := network.Score(page(t, "| a cell | only |\n| --- | --- |\n| more | cells |\n"))
	c.Assert(ok, qt.IsFalse)
}

// The marks of the first reading say nothing to the network: a dash reads as a
// comma, and an emoji is not read at all.
func TestScoreIgnoresTheMarksOfTheIndex(t *testing.T) {
	c := qt.New(t)
	network, err := wording.Load()
	c.Assert(err, qt.IsNil)
	doc := page(t, "The client connects — then it waits for the answer.\n")
	dash, _ := network.Score(doc)
	tokens := doc.Blocks[0].Sentences[0].Tokens
	index := slices.IndexFunc(tokens, func(token document.Token) bool { return token.Text == "—" })
	c.Assert(index > 0, qt.IsTrue)
	tokens[index].Text, tokens[index].Tag = ",", ","
	comma, _ := network.Score(doc)
	c.Assert(dash, qt.Equals, comma)
	emoji, _ := network.Score(page(t, "- \U0001F680 It starts quickly.\n"))
	bare, _ := network.Score(page(t, "- It starts quickly.\n"))
	c.Assert(emoji, qt.Equals, bare)
}

// The product ships the files whose measurement the record holds.
func TestNetworkIsTheOneOfItsRecord(t *testing.T) {
	c := qt.New(t)
	record := os.DirFS("../../research/reviews/2026-12-25-wording-network")
	for _, name := range []string{"weights.bin", "vocabulary.txt"} {
		shipped, err := fs.ReadFile(os.DirFS("."), name)
		c.Assert(err, qt.IsNil)
		recorded, err := fs.ReadFile(record, name)
		c.Assert(err, qt.IsNil)
		c.Assert(sha256.Sum256(shipped), qt.Equals, sha256.Sum256(recorded), qt.Commentf(name))
	}
}

func BenchmarkScore(b *testing.B) {
	network, err := wording.Load()
	qt.New(b).Assert(err, qt.IsNil)
	doc := page(b, strings.Repeat("The client connects to the server and waits for the answer of the first request. ", 670))
	b.ResetTimer()
	for range b.N {
		network.Score(doc)
	}
}

// The network was fitted without emoji. The text of a block has no emoji
// selector, so the network reads the hidden characters of the block to tell an
// emoji from the sign or the digit that it starts with.
func TestAnEmojiWithASelectorIsLeftOut(t *testing.T) {
	c := qt.New(t)
	network, err := wording.Load()
	c.Assert(err, qt.IsNil)
	score := func(source string) float64 {
		logit, ok := network.Score(page(t, source))
		c.Assert(ok, qt.IsTrue)
		return logit
	}
	plain := score("The client waits for the server.\n")
	for _, emoji := range []string{"\u2139\ufe0f", "1\ufe0f\u20e3", "\u26a0\ufe0f", "\U0001F468\u200d\U0001F4BB"} {
		c.Assert(math.Abs(score(emoji+" The client waits for the server.\n")-plain) < 1e-9, qt.IsTrue, qt.Commentf("%q", emoji))
	}
	c.Assert(score("The cli\u200dent waits for the ser\ufe0fver.\n"), qt.Equals, plain)
	c.Assert(score("\ufe0f The client waits for the server.\n"), qt.Equals, plain)
}
