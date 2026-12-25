#!/usr/bin/env python3
"""Linear baseline on the same input: logistic regression on n-grams of the network's id sequences, fitted on pair differences.

usage: linear.py <corpus pickle> [vocabulary] [fold]
"""
import sys
import numpy as np, scipy.sparse as sp
from sklearn.linear_model import LogisticRegression
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from common import auc, fold_of, load, pair_counts, training_sets
from encode_ids import sequence
from fit import mirror_pairs

corpus = load(sys.argv[1]); V = int(sys.argv[2]) if len(sys.argv) > 2 else 2000; held = int(sys.argv[3]) if len(sys.argv) > 3 else 0
ranked = {t: i for i, t in enumerate(corpus["ranked"])}
pos, hum, pairs = training_sets(corpus); mirrors = mirror_pairs(corpus)
pairs = [(s["before"], s["after"]) for s in pairs.values()]
fold = lambda d: fold_of(corpus["rows"][d]["repository"])
SIZE, cache = 1 << 18, {}


def row(doc):
    """Rates of word and tag n-grams, orders 1 to 3, hashed."""
    if doc not in cache:
        w, t, _, _ = sequence(corpus["docs"][doc], V, ranked, True, False, True, 3000)
        cols = [w * 7919 % SIZE]
        cols += [(w[:-1] * 1000003 + w[1:] * 7 + 1) % SIZE, (t[:-2] * 2503 + t[1:-1] * 53 + t[2:] + 77777) % SIZE] if len(w) > 2 else []
        index, count = np.unique(np.concatenate(cols), return_counts=True)
        value = np.log1p(1000.0 * count / max(1, len(w)))
        cache[doc] = sp.csr_matrix((value, (np.zeros(len(index), int), index)), shape=(1, SIZE))
    return cache[doc]


M = lambda docs: sp.vstack([row(d) for d in docs]).tocsr()
train = [p for p in pairs + mirrors["mirror"] + mirrors["short"] if fold(p[1]) != held]
weights = np.concatenate([np.full(sum(fold(p[1]) != held for p in group), 1000.0 / max(1, sum(fold(p[1]) != held for p in group)))
                          for group in (pairs, mirrors["mirror"], mirrors["short"])])
D = M([a for a, _ in train]) - M([b for _, b in train])
model = LogisticRegression(C=0.3, fit_intercept=False, max_iter=300)
model.fit(sp.vstack([D, -D]), np.r_[np.ones(len(train)), np.zeros(len(train))], sample_weight=np.r_[weights, weights])
s = lambda docs: M(docs) @ model.coef_[0]
te = [p for p in pairs if fold(p[0]) == held]
lo, hi, _ = pair_counts(s([a for a, _ in te]), s([b for _, b in te]))
line = f"linear V={V} fold {held} class {auc(s([d for d in pos if fold(d) == held]), s([d for d in hum if fold(d) == held])):.3f} pair {lo / (lo + hi):.3f} ({lo}/{lo + hi})"
for name in ("mirror", "short"):
    group = [p for p in mirrors[name] if fold(p[1]) == held]
    kinds = np.asarray([corpus["rows"][p[0]].get("variant") or corpus["rows"][p[0]].get("operation") for p in group])
    if len(group):
        a, b = s([p[0] for p in group]), s([p[1] for p in group])
        line += "".join(f" {name}:{k} {auc(a[kinds == k], b[kinds == k]):.3f}/{(a > b)[kinds == k].mean():.2f}(n{(kinds == k).sum()})" for k in sorted(set(kinds)))
print(line)
