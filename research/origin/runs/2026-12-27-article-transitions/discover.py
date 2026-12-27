"""Explore article openings in the development sample. No source text is saved."""
from collections import Counter
import hashlib
from pathlib import Path
import re
import sys
import tarfile

NEWS_SHA = "65312a43a6a07cbaa9346641281cf695afba4918de4eb7a4fb14f4498a87fe0f"


def news(path, start):
    with path.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != NEWS_SHA:
            raise ValueError("unexpected news archive")
    groups = {name: {} for name in ("human", "claude", "gpt")}
    with tarfile.open(path, mode="r|gz") as archive:
        for entry in archive:
            hit = re.fullmatch(r"[^/]+/reuter/(gpt|claude|human)/([^/]+/[0-9]+)\.txt", entry.name)
            if hit and entry.isfile():
                groups[hit[1]][hit[2]] = archive.extractfile(entry).read().decode()
    keys = set.intersection(*(set(g) for g in groups.values()))
    ordered = sorted(keys, key=lambda k: hashlib.sha256(("news-v1:" + k).encode()).hexdigest())
    if len(ordered) <= start:
        raise ValueError(f"only {len(keys)} common news keys")
    for key in ordered[start:start + 1000]:
        for group, docs in groups.items():
            yield group, key, docs[key]


def candidates(text):
    sentences = re.split(r"(?<=[.!?])\s+|\n+", text.lower())
    words = [re.findall("[a-z]+", s) for s in sentences]
    for n in (1, 2, 3):
        for tokens in words:
            if len(tokens) >= n:
                yield " ".join(tokens[:n])
    for pattern in [r", (?:marking|highlighting|underscoring|reflecting|signaling|raising|emphasizing)\b",
                    r"\b(?:highlights?|underscores?|illustrates?|stresses|highlights) the\b",
                    r"\b(?:it|this|that) (?:remains to be seen|comes as|comes after|comes amid)\b",
                    r"\b(?:in conclusion|overall|in summary|ultimately)\b",
                    r"\b(?:in addition|however|moreover|furthermore|additionally|meanwhile|notably|despite this|in contrast),"]:
        hits = re.findall(pattern, text.lower())
        if hits:
            yield "any " + pattern
        if len(set(hits)) > 1:
            yield "pair " + pattern


if __name__ == "__main__":
    counts = {group: Counter() for group in ("human", "claude", "gpt")}
    for group, _, text in news(Path(sys.argv[1]), 0):
        counts[group].update(set(candidates(text)))
    rows = {k: [c[k] for c in counts.values()] for k in set().union(*counts.values())}
    def excess(k):
        source, claude, gpt = rows[k]
        return (min(claude, gpt) + (claude + gpt) / 5) / (source + 3)

    for k in sorted(rows, key=lambda k: (-excess(k), k))[:65]:
        print(k, rows[k])
    for k in sorted(rows):
        if "\\" in k or k in {"additionally", "however", "moreover", "meanwhile", "notably", "in addition", "as a result", "furthermore"}:
            print(k, rows[k])
