"""Measure each possible single deletion, preserving original coordinates."""

import argparse
import re
import sys
from pathlib import Path

from pages import corpus, inventory, paragraphs

AUDIT = {134, 178, 109, 41, 146, 127, 138, 28}
# Common function words and discourse vocabulary receive no novelty credit.
VOCABULARY = """
a an the and or but so as of to from for with at in by than on into about
that this those these their what which its his her your my our one another
there here where then now it they them he she you we is are was were be been
being makes made make do does did have had has can all whole much more just
also how why when most other thing part point same comes means case fact
question difference reason way result two worth knowing important matters
matter useful real simply really exactly deliberate intended happens
"""
COMMON = frozenset(VOCABULARY.split())
PROTECTED = re.compile(
    rb"""[`_=/\[\]*{}<>0-9]|\b[A-Z]{2,}\b|\b(?:
        (?i:only|unless|never|not|no|cannot|without|must|may|should|might|could|
        if|when|until|except|before|after|because|instead|otherwise|always|
        fails?|refuses?|requires?|returns?|exits?|error|warning|default|avoid)
    )\b""",
    re.VERBOSE,
)
DEPENDENT = re.compile(
    rb"(?i)^(?:it|its|they|them|this|that|these|those|such|both|either|neither|otherwise|then|therefore|also|where one|the (?:former|latter|second|first))\b"
)


def assign(pages, sources):
    pool = [
        p["id"]
        for p in pages
        if p["part"] == "confirm"
        and 10
        <= sum(len(g["ids"]) for g in p["groups"] if g["status"] == "ready")
        <= 25
    ]

    def order(i):
        return corpus.sha(("omit1/" + sources[i]["sha256"]).encode())

    if set(sorted(pool, key=order)[:8]) != AUDIT:
        raise ValueError("audit draw changed")
    for p in pages:
        if p["id"] in AUDIT:
            p["part"] = "audit"


def omission(ss, i):
    a, b = ss[i]["a"], ss[i]["b"]
    # Also remove one inter-sentence separator. Preserve all remaining bytes.
    return (a, ss[i + 1]["a"]) if i + 1 < len(ss) else (ss[i - 1]["b"], b)


def passage(raw, ss, i):
    a, b = omission(ss, i)
    return raw[ss[0]["a"] : a] + raw[b : ss[-1]["b"]]


def guard(text, following):
    if PROTECTED.search(text) or not text.endswith(b"."):
        return "detail"
    if DEPENDENT.match(following):
        return "reference"
    return ""


def measure(p, src, raw, embed, nli):
    by_id = {s["id"]: s for s in src.get("sentences", [])}
    vec = []
    pairs = []
    rows = []
    for g in p["groups"]:
        if g["status"] != "ready":
            continue
        ss = [by_id[j] for j in g["ids"]]
        texts = [corpus.text(raw, s) for s in ss]
        original = " ".join(texts)
        rest = [" ".join(passage(raw, ss, i).decode().split()) for i in range(len(ss))]
        inputs = list(zip(rest, texts, strict=True))
        if any(len(embed.tok.encode(x).ids) > 256 for x in [original, *rest]) or any(
            len(nli.tok.encode(a, b).ids) > 512 for a, b in inputs
        ):
            g["status"] = "length"
            continue
        head = len(vec)
        vec.extend([original, *rest])
        pairs.extend(inputs)
        g["rows"] = []
        for i, s in enumerate(ss):
            words = set(corpus.tokens(texts[i])) - COMMON
            new = words - set(corpus.tokens(rest[i]))
            following = raw[s["b"] :].lstrip()[:64]
            rec = {
                "id": s["id"],
                "words": s["words"],
                "new": len(new),
                "block": guard(raw[s["a"] : s["b"]], following),
            }
            g["rows"].append(rec)
            rows.append((head, i, rec))
    vectors = embed.predict(vec)
    for (head, i, r), support in zip(rows, nli.predict(pairs), strict=True):
        r.update(
            sim=round(float(vectors[head] @ vectors[head + 1 + i]), 7),
            support=round(float(support), 7),
        )


def main():
    from inference import Model

    cli = argparse.ArgumentParser(description=__doc__)
    for name in ("groups", "models", "root", "out"):
        cli.add_argument("--" + name, required=True, type=Path)
    args = cli.parse_args()
    pages = paragraphs.read(args.groups)
    sources = [p for p, _ in inventory()]
    assign(pages, sources)
    embed, nli = Model(args.models, "embed"), Model(args.models, "nli")
    for p, s in zip(pages, sources, strict=True):
        if p["id"] != s["id"]:
            raise ValueError("source order")
        if p["part"] in {"previous", "confirm", "audit"}:
            measure(p, s, corpus.source(args.root, s), embed, nli)
            print(p["id"], file=sys.stderr, flush=True)
    paragraphs.write(args.out, pages)


if __name__ == "__main__":
    main()
