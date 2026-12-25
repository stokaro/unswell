package wording

// White-box tests: Decode damaged weights and word lists. The public API reads
// only the files embedded in the binary, so it cannot be given a damaged one.

import (
	"encoding/binary"
	"math"
	"slices"
	"strings"
	"testing"

	qt "github.com/frankban/quicktest"
)

func TestDecodeRejectsDamagedFiles(t *testing.T) {
	notANumber := slices.Clone(weightsData)
	binary.LittleEndian.PutUint32(notANumber[len(notANumber)-4:], math.Float32bits(float32(math.NaN())))
	for _, row := range []struct {
		name       string
		data       []byte
		vocabulary string
		want       string
	}{
		{"short weights", weightsData[:len(weightsData)-4], vocabularyData, "wording network has weights of the wrong size"},
		{"long weights", append(slices.Clone(weightsData), 0, 0, 0, 0), vocabularyData, "wording network has weights of the wrong size"},
		{"not a number", notANumber, vocabularyData, "wording network has weights of the wrong size"},
		{"short word list", weightsData, strings.Repeat("a\n", 499), "wording network has a word list of the wrong size"},
	} {
		t.Run(row.name, func(t *testing.T) {
			c := qt.New(t)
			_, err := decode(row.data, row.vocabulary)
			c.Assert(err, qt.ErrorMatches, row.want)
		})
	}
}
