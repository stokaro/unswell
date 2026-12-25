"""The network of the wording reading, and how a page becomes its input.

A page is a sequence of tokens. Each token has three channels: a word id from
a fixed list of words that human pages used before November 2022 (a word
outside the list is replaced by its part-of-speech class), a part-of-speech
tag, and a capitalization class. Block and sentence boundaries are tokens of
their own. The network is a small convolutional one: it reads every position
with windows of a few tokens and gives each position one number; the reading
of a page is the mean of those numbers.
"""
import numpy as np
import torch
from torch import nn

from encode_ids import BOUNDARY, N_SPECIAL, SPECIAL  # noqa: F401  (re-exported)


class Reader(nn.Module):
    def __init__(self, vocabulary, tags, caps=4, dim=64, filters=96, kernels=(1, 2, 3, 5), hidden=0, dropout=0.2, pool="mean"):
        super().__init__()
        self.word = nn.Embedding(vocabulary, dim, padding_idx=0)
        self.tag = nn.Embedding(tags, dim, padding_idx=0)
        self.cap = nn.Embedding(caps, dim)
        self.drop = nn.Dropout(dropout)
        self.convs = nn.ModuleList(nn.Conv1d(dim, filters, k, padding=k // 2) for k in kernels)
        width = filters * len(kernels)
        self.gru = nn.GRU(width, hidden, batch_first=True, bidirectional=True) if hidden else None
        width = 2 * hidden if hidden else width
        self.out = nn.Linear(width, 1)
        self.pool = pool
        if pool == "meanmax":
            self.page = nn.Linear(2 * width, 1)

    def features(self, word, tag, cap):
        x = self.word(word) + self.tag(tag) + self.cap(cap)
        x = self.drop(x).transpose(1, 2)
        length = x.shape[2]
        h = torch.cat([torch.relu(conv(x))[:, :, :length] for conv in self.convs], dim=1).transpose(1, 2)
        if self.gru is not None:
            h, _ = self.gru(h)
        return self.drop(h)

    def forward(self, word, tag, cap):
        """Per-position evidence (batch, length) and the page logit (batch)."""
        mask = (word != 0).float()
        h = self.features(word, tag, cap)
        z = self.out(h).squeeze(-1) * mask
        count = mask.sum(1).clamp(min=1)
        if self.pool == "meanmax":
            mean = (h * mask.unsqueeze(-1)).sum(1) / count.unsqueeze(-1)
            high = (h + (mask.unsqueeze(-1) - 1) * 1e4).max(1).values
            return z, self.page(torch.cat([mean, high], dim=1)).squeeze(-1)
        return z, z.sum(1) / count
