"""Score short paragraph endings. Compare all qualifying pairs directly."""

import argparse
import gzip
import itertools
import json
import re
from pathlib import Path

from corpus import HERE, key, overlap, prose, review_order, sha, source, tokens, top
from distant import far_order

MOTIVATION = {168: (106, 107), 136: (39, 40)}
END = re.compile(rb"[ \t]*(?:\Z|\r?\n[ \t]*(?:\Z|\r?\n|(?:[-*+]|\d+[.)])[ \t]))")


def unseen(pages, far):
    seen = {p["id"] for p in review_order(pages) + far_order(far)}
    return [
        p["id"]
        for p in pages
        if p["split"] == "rank" and p["status"] == "ok" and p["id"] not in seen
    ]


def end_lists(pages):
    for field in ("words", "vector", "forward"):
        best = [
            p
            for row in pages
            if row["id"] not in MOTIVATION
            for p in top(row["pool"], field, True, 1)
        ]
        yield field, top(best, field, True, 15)


def end_order(pages):
    distinct = {key(p): p for _, pairs in end_lists(pages) for p in pairs}
    return sorted(
        distinct.values(),
        key=lambda p: sha(("end1/" + "/".join(map(str, key(p)))).encode()),
    )


def ending(raw, s, t):
    gap = raw[s["b"] : t["a"]]
    if (
        t["id"] != s["id"] + 1
        or not gap.isspace()
        or gap.count(b"\n") > 1
        or not END.match(raw, t["b"])
    ):
        return None
    a, b = prose(raw, s), prose(raw, t)
    if not a or not b:
        return None
    x, y = tokens(a), tokens(b)
    if not 0 < len(y) < len(x) or len(y) > 24:
        return None
    for pattern in (r"\d+", r"\x60+([^\x60]+)\x60+"):
        if set(re.findall(pattern, b)) - set(re.findall(pattern, a)):
            return None
    words = round(overlap(x, y), 7)
    if words <= 0.3:
        return a, b, words
    return None


def endings(page, raw, embed, nli):
    from inference import entail

    ss = page["sentences"]
    pool = []
    strings = {}
    for s, t in itertools.pairwise(ss):
        candidate = ending(raw, s, t)
        if candidate is None:
            continue
        a, b, words = candidate
        if any(len(m.tok.encode(x).ids) > 256 for m in (embed, nli) for x in (a, b)):
            continue
        strings[s["id"]] = a
        strings[t["id"]] = b
        pool.append({"id": page["id"], "a": s["id"], "b": t["id"], "words": words})
    ids = sorted(strings)
    vectors = dict(zip(ids, embed.predict([strings[i] for i in ids]), strict=True))
    for p in pool:
        p["vector"] = round(float(vectors[p["a"]] @ vectors[p["b"]]), 7)
    entail(nli, pool, [(strings[p["a"]], strings[p["b"]]) for p in pool])
    return {"id": page["id"], "pool": pool}


def main():
    from inference import Model

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--models", type=Path, required=True)
    parser.add_argument("--run", type=Path, default=HERE)
    args = parser.parse_args()
    with gzip.open(args.run / "pages.jsonl.gz") as f:
        pages = list(map(json.loads, f))
    far = json.loads((args.run / "far.json").read_bytes())
    ids = unseen(pages, far)
    if len(ids) != 77 or set(ids) & MOTIVATION.keys():
        raise ValueError("unexpected follow-up split")
    embed, nli = Model(args.models, "embed"), Model(args.models, "nli")
    out = [
        endings(pages[i], source(args.root, pages[i]), embed, nli)
        for i in sorted(ids + list(MOTIVATION))
    ]
    with (args.run / "endings.json").open("x", encoding="utf-8") as f:
        f.write(json.dumps(out, sort_keys=True, separators=(",", ":")) + "\n")


if __name__ == "__main__":
    main()
