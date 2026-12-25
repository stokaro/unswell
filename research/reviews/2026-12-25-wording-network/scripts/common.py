"""Shared loading, splits and measures for the neural-reading experiments."""
import hashlib, pickle
import numpy as np

MIN_WORDS = 150


def load(path):
    with open(path, "rb") as handle:
        corpus = pickle.load(handle)
    corpus["rows"] = {row["doc"]: row for row in corpus["manifest"]}
    return corpus


def usable(corpus, doc):
    """A page that the index covers: 150 prose words or more, in English."""
    arrays, row = corpus["docs"][doc], corpus["rows"][doc]
    if arrays["words"] < MIN_WORDS or len(arrays["tok"]) == 0:
        return False
    if row["set"] == "deslop" and "english" in row:
        return bool(row["english"])
    return arrays["function_share"] >= 0.10


def fold_of(repository, folds=5):
    return int(hashlib.sha256(("fold:" + repository.lower()).encode()).hexdigest()[:8], 16) % folds


def auc(positive, negative):
    """P(positive > negative), ties one half."""
    positive, negative = np.asarray(positive, float), np.asarray(negative, float)
    order = np.argsort(np.concatenate([positive, negative]), kind="mergesort")
    values = np.concatenate([positive, negative])[order]
    ranks = np.empty(len(values))
    start = 0
    while start < len(values):
        end = start
        while end + 1 < len(values) and values[end + 1] == values[start]:
            end += 1
        ranks[start:end + 1] = (start + end) / 2 + 1
        start = end + 1
    inverse = np.empty(len(values))
    inverse[order] = ranks
    return (inverse[:len(positive)].sum() - len(positive) * (len(positive) + 1) / 2) / (len(positive) * len(negative))


def wilson(successes, total, z=1.959964):
    if total == 0:
        return (0.0, 0.0)
    p = successes / total
    center = (p + z * z / (2 * total)) / (1 + z * z / total)
    half = z * np.sqrt(p * (1 - p) / total + z * z / (4 * total * total)) / (1 + z * z / total)
    return (center - half, center + half)


def pair_counts(before, after):
    before, after = np.asarray(before, float), np.asarray(after, float)
    return int((after < before).sum()), int((after > before).sum()), int((after == before).sum())


def training_sets(corpus):
    """Documents of the training side: positives, human pages, and pairs."""
    rows = corpus["rows"]
    positives, humans, pairs = [], [], {}
    for doc, row in rows.items():
        if row["role"] != "train" or not usable(corpus, doc):
            continue
        if row["set"] in ("pypi", "hist"):
            humans.append(doc)
        elif row["set"] == "fixrun":
            positives.append(doc)
        elif row["set"] == "deslop":
            pairs.setdefault(row["pair"], {})[row["side"]] = doc
            if row["side"] == "before":
                positives.append(doc)
    pairs = {pair: sides for pair, sides in pairs.items() if len(sides) == 2}
    return positives, humans, pairs
