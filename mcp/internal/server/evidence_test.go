package server_test

import (
	"encoding/json"
	"testing"

	qt "github.com/frankban/quicktest"
	"github.com/google/jsonschema-go/jsonschema"
	"github.com/modelcontextprotocol/go-sdk/mcp"

	"github.com/stokaro/unswell/mcp/internal/server"
)

// checkOutputSchema resolves the output schema that the server advertises for unswell_check.
func checkOutputSchema(c *qt.C, session *mcp.ClientSession) *jsonschema.Resolved {
	c.Helper()
	tools, err := session.ListTools(c.Context(), nil)
	c.Assert(err, qt.IsNil)
	for _, tool := range tools.Tools {
		if tool.Name != "unswell_check" {
			continue
		}
		encoded, err := json.Marshal(tool.OutputSchema)
		c.Assert(err, qt.IsNil)
		var schema jsonschema.Schema
		c.Assert(json.Unmarshal(encoded, &schema), qt.IsNil)
		resolved, err := schema.Resolve(nil)
		c.Assert(err, qt.IsNil)
		return resolved
	}
	c.Fatal("the server lists no unswell_check tool")
	return nil
}

// Version 1.9.0 of the SDK stopped encoding a typed handler's output for an
// error result. The error outcome must still carry its evidence.
func TestEveryOutcomeCarriesStructuredEvidenceAndItsTextCopy(t *testing.T) {
	for _, row := range []struct{ name, text, outcome string }{
		{"clean.md", "The client opens connections.", "pass"},
		{"bad.md", "Certainly! The client opens connections.", "policy_failure"},
		{"invalid.mdx", "<Panel title={broken>", "error"},
		{"bad.cs", "class Sample { string value = \"unfinished", "error"},
		{"empty.md", "", "error"},
	} {
		t.Run(row.name, func(t *testing.T) {
			c := qt.New(t)
			session := connect(c, t.Context(), server.Options{Config: []byte("version: 1\nextends: [builtin:strict-v1]\n")})
			input := server.CheckInput{Sources: []server.Source{{Name: row.name, Text: row.text}}}
			result, err := session.CallTool(t.Context(), &mcp.CallToolParams{Name: "unswell_check", Arguments: input})
			c.Assert(err, qt.IsNil)
			c.Assert(result.IsError, qt.Equals, row.outcome == "error")
			c.Assert(result.StructuredContent, qt.IsNotNil)
			checked := output[server.CheckOutput](c, result)
			c.Assert(checked.Outcome, qt.Equals, row.outcome)
			c.Assert(len(checked.Result.Errors) > 0, qt.Equals, row.outcome == "error")
			c.Assert(checked.Result.Manifest.ConfigHash, qt.Not(qt.Equals), "")

			structured, err := json.Marshal(result.StructuredContent)
			c.Assert(err, qt.IsNil)
			c.Assert(result.Content, qt.HasLen, 1)
			text, ok := result.Content[0].(*mcp.TextContent)
			c.Assert(ok, qt.IsTrue)
			c.Assert(text.Text, qt.JSONEquals, json.RawMessage(structured))

			var evidence any
			c.Assert(json.Unmarshal(structured, &evidence), qt.IsNil)
			c.Assert(checkOutputSchema(c, session).Validate(evidence), qt.IsNil)
		})
	}
}
