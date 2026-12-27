// Package wording holds a small convolutional network that reads how a page
// is worded, and gives the page one number.
//
// The network sees a page as tokens: one of 500 frequent words of older human
// documentation, or else the part of speech of the word. It was fitted on pairs
// with the same subject, so that the subject of a page says little to it. The
// weights are data of this package; nothing is loaded at run time. The record
// research/reviews/2026-12-25-wording-network has the training and the test.
package wording

import (
	_ "embed" // The weights and the word list are data files of the package.
	"encoding/binary"
	"errors"
	"math"
	"strings"
	"sync"
)

//go:embed weights.bin
var weightsData []byte

//go:embed vocabulary.txt
var vocabularyData string

// The shape of the network. The files must match it exactly.
const (
	vocabularySize = 500
	tagCount       = 48
	wordIDs        = firstWord + vocabularySize
	tagIDs         = tagCount + 1
	capIDs         = 4
	dimension      = 32
	filters        = 48
)

// kernels are the widths of the convolutions, in tokens.
var kernels = [...]int{1, 3, 5}

// convolution holds the weights of one width: for each filter and each offset
// in the window, one weight per dimension of a token.
type convolution struct {
	width   int
	weights []float32
	bias    []float32
}

// Network is the decoded model. It is immutable and safe for concurrent use.
type Network struct {
	ranks        map[string]int
	word         []float32
	tag          []float32
	capital      []float32
	convolutions [len(kernels)]convolution
	output       []float32
	outputBias   float32
}

// Load decodes the embedded files once and returns the network.
var Load = sync.OnceValues(func() (*Network, error) { return decode(weightsData, vocabularyData) })

// decode reads little-endian float32 tensors in the order of the record's
// model.json, and the word list with one word on each line.
func decode(data []byte, vocabulary string) (*Network, error) {
	words := strings.Split(strings.TrimSuffix(vocabulary, "\n"), "\n")
	if len(words) != vocabularySize {
		return nil, errors.New("wording network has a word list of the wrong size")
	}
	reader := tensorReader{data: data}
	result := &Network{ranks: make(map[string]int, len(words))}
	for index, word := range words {
		result.ranks[word] = index
	}
	result.word = reader.take(wordIDs * dimension)
	result.tag = reader.take(tagIDs * dimension)
	result.capital = reader.take(capIDs * dimension)
	for index, width := range kernels {
		stored := reader.take(filters * dimension * width)
		result.convolutions[index] = convolution{width: width, weights: byOffset(stored, width), bias: reader.take(filters)}
	}
	result.output = reader.take(filters * len(kernels))
	bias := reader.take(1)
	if reader.failed || len(reader.data) != 0 {
		return nil, errors.New("wording network has weights of the wrong size")
	}
	result.outputBias = bias[0]
	return result, nil
}

// byOffset turns the stored order filter, dimension, offset into filter,
// offset, dimension, so that a window reads its weights in sequence.
func byOffset(stored []float32, width int) []float32 {
	result := make([]float32, len(stored))
	if len(stored) == 0 {
		return result
	}
	for filter := range filters {
		for dim := range dimension {
			for offset := range width {
				result[(filter*width+offset)*dimension+dim] = stored[(filter*dimension+dim)*width+offset]
			}
		}
	}
	return result
}

// tensorReader takes tensors from the front of the data. A missing or
// non-finite value marks the whole file as failed.
type tensorReader struct {
	data   []byte
	failed bool
}

func (r *tensorReader) take(count int) []float32 {
	result := make([]float32, count)
	if len(r.data) < 4*count {
		r.failed, r.data = true, nil
		return result
	}
	for index := range result {
		value := math.Float32frombits(binary.LittleEndian.Uint32(r.data[4*index:]))
		if math.IsNaN(float64(value)) || math.IsInf(float64(value), 0) {
			r.failed = true
		}
		result[index] = value
	}
	r.data = r.data[4*count:]
	return result
}

// mean gives the page score: the mean of the evidence over its positions.
func (n *Network) mean(sequence []position, values []float32) float64 {
	inputs := make([]float32, len(sequence)*dimension)
	for index, item := range sequence {
		row := inputs[index*dimension : (index+1)*dimension]
		word, tag, capital := n.word[item.word*dimension:], n.tag[item.tag*dimension:], n.capital[item.capital*dimension:]
		for dim := range row {
			row[dim] = word[dim] + tag[dim] + capital[dim]
		}
	}
	total := 0.0
	for index := range sequence {
		values[index] = n.evidence(inputs, index)
		total += float64(values[index])
	}
	return total / float64(len(sequence))
}

// evidence is the output of the network at one position.
func (n *Network) evidence(inputs []float32, index int) float32 {
	sum := n.outputBias
	for number := range n.convolutions {
		layer := &n.convolutions[number]
		// A window that reaches past an end of the page reads zeros there.
		start := index - layer.width/2
		low, high := max(0, -start), min(layer.width, len(inputs)/dimension-start)
		window := inputs[(start+low)*dimension : (start+high)*dimension]
		for filter := range filters {
			weights := layer.weights[(filter*layer.width+low)*dimension:]
			if value := layer.bias[filter] + dot(window, weights); value > 0 {
				// The conversion keeps the product from being fused with the
				// sum, so every platform gives the same bits.
				sum += float32(value * n.output[number*filters+filter])
			}
		}
	}
	return sum
}

// dot multiplies a window with its weights in four interleaved sums. The
// conversions keep each product from being fused with its sum.
func dot(window, weights []float32) float32 {
	weights = weights[:len(window)]
	var a, b, c, d float32
	for index := 0; index+4 <= len(window); index += 4 {
		x, y := window[index:index+4:index+4], weights[index:index+4:index+4]
		a += float32(x[0] * y[0])
		b += float32(x[1] * y[1])
		c += float32(x[2] * y[2])
		d += float32(x[3] * y[3])
	}
	return (a + b) + (c + d)
}
