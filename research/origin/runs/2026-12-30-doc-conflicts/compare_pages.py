"""Find short passages that describe the same operation across Markdown pages."""

import argparse
import csv
import hashlib
import itertools
import math
import re
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = "docs/site/src/content/docs/"
SOURCE = HERE.parent / "2026-12-27-wording-highlights" / "pages.csv"
KNOWN = frozenset(("databases/clickhouse.mdx", "versioned/checkpoints.md"))
STOP = {
    "a",
    "about",
    "after",
    "all",
    "also",
    "an",
    "and",
    "any",
    "are",
    "as",
    "at",
    "be",
    "been",
    "before",
    "both",
    "but",
    "by",
    "can",
    "could",
    "did",
    "do",
    "does",
    "during",
    "each",
    "either",
    "every",
    "file",
    "for",
    "from",
    "had",
    "has",
    "have",
    "he",
    "here",
    "how",
    "i",
    "if",
    "in",
    "into",
    "is",
    "it",
    "its",
    "may",
    "more",
    "no",
    "not",
    "of",
    "on",
    "one",
    "only",
    "or",
    "other",
    "out",
    "over",
    "ptah",
    "same",
    "so",
    "some",
    "such",
    "than",
    "that",
    "the",
    "their",
    "them",
    "then",
    "there",
    "these",
    "they",
    "this",
    "those",
    "to",
    "two",
    "under",
    "up",
    "use",
    "used",
    "using",
    "was",
    "were",
    "what",
    "when",
    "where",
    "which",
    "while",
    "will",
    "with",
    "without",
    "would",
    "you",
    "your",
}
POS = re.compile(
    r"\b(?:accepts?|accepted|allows?|allowed|can|supports?|supported|keeps?|writes?|creates?|includes?|available|takes?|succeeds?|continues?|permits?|returns?|reads?|applies|enabled|saves?|works?|may)\b"
)
NEG = re.compile(
    r"\b(?:no|never|not|cannot|refus\w*|reject\w*|skip\w*|fails?|unsupported|forbid\w*|omit\w*|ignores?|ignored|disabled|nothing|unavailable|neither|prohibited)\b"
)
LIMIT = re.compile(
    r"\b(?:always|every|all|any|only|requires?|must|none|cannot|never|exclusively|sole|mandatory)\b"
)
EXCEPTION = re.compile(
    r"\b(?:except|unless|optional|instead|can|even|without|may|but|however|if|when)\b"
)
LINK = re.compile(r"\[([^\]]+)\]\([^)]+\)")
TOKEN = re.compile(r"--?[a-z][\w-]*|[\w]+(?:[./-][\w]+)*")
FENCE = re.compile(r"^\s*([\x60~]{3,})(.*)$")


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def inventory(root):
    with SOURCE.open(encoding="utf8") as f:
        rows = [r for r in csv.DictReader(f) if r["id"].startswith("current/")]
    if len(rows) != 182:
        raise ValueError("incomplete page inventory")
    pages = {}
    for r in rows:
        path = r["id"].removeprefix("current/")
        data = (root / path).read_bytes()
        if digest(data) != r["sha256"]:
            raise ValueError(f"wrong snapshot for {path}")
        pages[path.removeprefix(BASE)] = data
    return pages


def lines(raw):
    """Yield the state of each physical line and its original byte range."""
    start = 0
    front = False
    delimiter = ""
    kind = ""
    for i, chunk in enumerate(raw.splitlines(keepends=True), 1):
        end = start + len(chunk)
        s = chunk.decode().rstrip("\n\r")
        marker = FENCE.match(s)
        if i == 1 and s.strip() == "---":
            front = True
        elif front:
            if s.strip() == "---":
                front = False
        elif delimiter:
            if s.strip().startswith(delimiter) and not s.strip().strip(delimiter[0]):
                delimiter = ""
            else:
                yield i, start, end, kind, s
        elif marker:
            delimiter = marker[1]
            kind = marker[2].strip().split(" ")[0] or "plain"
        else:
            yield i, start, end, None, s
        start = end


@dataclass(frozen=True)
class Passage:
    page: str
    line: int
    last: int
    lo: int
    hi: int
    text: str

    def position(self):
        return f"{self.page}:{self.line}-{self.last}"


def passages(path, raw):
    current = []

    def pack():
        s = " ".join(r[4].strip() for r in current)
        s = LINK.sub(r"\1", s)
        if 6 <= len(s.split()) <= 125 and len(s) <= 820:
            return Passage(
                path, current[0][0], current[-1][0], current[0][1], current[-1][2], s
            )

    for r in lines(raw):
        i, _, _, kind, s = r
        s = s.strip()
        omit = (
            kind is not None
            or not s
            or s.startswith(("#", "|", "<", ":::", "import ", "!["))
        )
        if current and (
            omit or i != current[-1][0] + 1 or re.match(r"^([-*+]|\d+\.)\s", s)
        ):
            p = pack()
            if p:
                yield p
            current = []
        if not omit:
            current.append(r)
    if current:
        p = pack()
        if p:
            yield p


def features(text):
    seq = [w for w in TOKEN.findall(text.casefold()) if w not in STOP and len(w) > 1]
    result = set(seq)
    result.update(a + " " + b for a, b in itertools.pairwise(seq))
    return result


def signals(text):
    s = text.casefold()
    return tuple(bool(r.search(s)) for r in (POS, NEG, LIMIT, EXCEPTION))


def contrast(a, b):
    # Stronger evidence when refusal language occurs on only one side.
    pa, na, la, ea = a
    pb, nb, lb, eb = b
    flip = (na and pb or nb and pa) and na != nb
    qualified = (la and eb or lb and ea) and la != lb
    return 3 * int(flip) + int(qualified)


def scores(blocks):
    feats = [features(p.text) for p in blocks]
    freq = Counter(t for terms in feats for t in terms)
    weights = {
        t: math.log((1 + len(blocks)) / (n + 1)) * (1.6 if t.startswith("--") else 1)
        for t, n in freq.items()
    }
    norm = [sum(weights[t] for t in sorted(f)) for f in feats]
    cues = [signals(p.text) for p in blocks]
    postings = defaultdict(list)
    for j, f in enumerate(feats):
        neighbors = Counter()
        for t in sorted(f):
            if 2 <= freq[t] <= 65:
                neighbors.update(postings[t])
                postings[t].append(j)
        for i, n in neighbors.items():
            if blocks[i].page == blocks[j].page or n < 2:
                continue
            common = f & feats[i]
            if len(common) < 4:
                continue
            raw = 2 * sum(weights[t] for t in sorted(common)) / (norm[i] + norm[j])
            gap = contrast(cues[i], cues[j])
            yield i, j, round(raw, 7), round(raw * (1 + 0.38 * gap), 7)


def shortlist(blocks):
    pairs = list(scores(blocks))
    out = set()
    for col in (2, 3):
        counts = Counter()
        for r in sorted(pairs, key=lambda row: (-row[col], row[:2])):
            group = pair_pages(blocks, r)
            if group == KNOWN or counts[group] >= 4:
                continue
            out.add(r)
            counts[group] += 1
            if counts.total() >= 500:
                break
    known = [r for r in pairs if pair_pages(blocks, r) == KNOWN]
    print(
        "passages",
        len(blocks),
        "retrieved",
        len(pairs),
        "pool",
        len(out),
        "known page pair",
        len(known),
        flush=True,
    )
    return sorted(out.union(known))


def pair_pages(blocks, r):
    return frozenset((blocks[r[0]].page, blocks[r[1]].page))


def infer(modeldir, pairs, blocks):
    import sys

    sys.path.insert(1, str(HERE.parent / "2026-12-28-semantic-repetition"))
    import numpy as np
    from inference import Model

    class Contradiction(Model):
        def raw(self, batch):
            size = max(len(e.ids) for e in batch)
            if size > 512:
                raise ValueError("input would be truncated")
            arrays = {}
            for inp in self.session.get_inputs():
                name = "ids" if inp.name == "input_ids" else inp.name
                if name == "token_type_ids":
                    name = "type_ids"
                arrays[inp.name] = np.asarray(
                    [getattr(e, name) + [0] * (size - len(e.ids)) for e in batch],
                    dtype=np.int64,
                )
            logits = self.session.run(None, arrays)[0].astype(np.float64)
            if not np.isfinite(logits).all():
                raise ValueError("invalid logit")
            weights = np.exp(logits - logits.max(axis=1, keepdims=True))
            return weights[:, 0] / weights.sum(axis=1)

    m = Contradiction(modeldir, "nli")
    for start in range(0, len(pairs), 64):
        group = pairs[start : start + 64]
        samples = [
            (blocks[a].text, blocks[b].text)
            for i, j, _, _ in group
            for a, b in [(i, j), (j, i)]
        ]
        predictions = m.predict(samples)
        for row, f, r in zip(group, predictions[::2], predictions[1::2], strict=True):
            yield (*row, round(float(f), 7), round(float(r), 7))
        print(start + len(group), "scored", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", required=True, type=Path)
    parser.add_argument("--models", type=Path)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    pages = inventory(args.root)
    blocks = [p for path, raw in pages.items() for p in passages(path, raw)]
    pairs = shortlist(blocks)
    if args.models:
        if not args.out:
            parser.error("--models needs --out")
        with args.out.open("x") as f:
            w = csv.writer(f, delimiter="\t", lineterminator="\n")
            w.writerow(["a", "b", "lexical", "contrast", "forward", "reverse"])
            w.writerows(infer(args.models, pairs, blocks))


if __name__ == "__main__":
    main()
