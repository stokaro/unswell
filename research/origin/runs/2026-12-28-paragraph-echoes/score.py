"""Score paragraphs locally using the earlier pinned ONNX models."""

import argparse
import sys
from pathlib import Path

from paragraphs import archive, corpus, read, sentences, write


def score(page, src, raw, embed, nli):
    by_id = {s["id"]: s for s in src.get("sentences", [])}
    ready = []
    triples = []
    pairs = []
    for r in page["paragraphs"]:
        if r["status"] != "candidate":
            continue
        seq = [by_id[i] for i in r["ids"]]
        texts = sentences(raw, seq)
        first, previous, last = texts[0], texts[-2], texts[-1]
        triple = [first, previous, last]
        pair = [(first, last), (" ".join(texts[:-1]), last)]
        if any(len(embed.tok.encode(x).ids) > 256 for x in triple) or any(
            len(nli.tok.encode(a, b).ids) > 512 for a, b in pair
        ):
            r["status"] = "length"
            continue
        ready.append(r)
        triples.extend(triple)
        pairs.extend(pair)
    vecs = embed.predict(triples)
    inference = nli.predict(pairs)
    for i, r in enumerate(ready):
        f, prev, last = vecs[3 * i : 3 * i + 3]
        r.update(
            status="scored",
            adjacent=round(float(prev @ last), 7),
            opening=round(float(f @ last), 7),
            first=round(float(inference[2 * i]), 7),
            prefix=round(float(inference[2 * i + 1]), 7),
        )
    return page


def main():
    from inference import Model

    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--root", required=True, type=Path)
    cli.add_argument("--models", required=True, type=Path)
    cli.add_argument("--groups", required=True, type=Path)
    cli.add_argument("--out", required=True, type=Path)
    args = cli.parse_args()
    pages = read(args.groups)
    embed, nli = Model(args.models, "embed"), Model(args.models, "nli")
    for page, src in zip(pages, archive(), strict=True):
        if page["id"] != src["id"]:
            raise ValueError("page mismatch")
        score(page, src, corpus.source(args.root, src), embed, nli)
        print(page["id"], file=sys.stderr, flush=True)
    write(args.out, pages)


if __name__ == "__main__":
    main()
