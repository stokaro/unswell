"""Look beyond the nearby window. Keep this exploration separate."""

import argparse
import gzip
import json
from pathlib import Path

from corpus import HERE, key, overlap, prose, sha, source, tokens, top


def far_lists(pages):
    for field in ("vector", "forward", "both"):
        best = [p for row in pages for p in top(row["pool"], field, True, 1)]
        yield field, top(best, field, True, 20)


def far_order(pages):
    distinct = {key(p): p for _, pairs in far_lists(pages) for p in pairs}
    return sorted(
        distinct.values(),
        key=lambda p: sha(("far1/" + "/".join(map(str, key(p)))).encode()),
    )


def distant(page, raw, embed, nli):
    import numpy as np

    from inference import entail

    strings = {}
    for s in page["sentences"]:
        t = prose(raw, s)
        if (
            t
            and tokens(t)
            and len(embed.tok.encode(t).ids) <= 256
            and len(nli.tok.encode(t).ids) <= 256
        ):
            strings[s["id"]] = t
    if len(strings) != page["eligible"]:
        raise ValueError("sentence inventory changed")
    ids = list(strings)
    pool = []
    if len(ids) > 1:
        vectors = np.asarray(embed.predict(list(strings.values())))
        earlier, later = np.triu_indices(len(ids), 1)
        positions = np.asarray(ids)
        ok = positions[later] - positions[earlier] >= 7
        earlier, later = earlier[ok], later[ok]
        scores = (vectors @ vectors.T)[earlier, later].round(7)
        # Descending cosine, then IDs. Evaluate the lexical filter lazily.
        for i in np.argsort(-scores, kind="stable"):
            a, b = ids[earlier[i]], ids[later[i]]
            words = round(overlap(tokens(strings[a]), tokens(strings[b])), 7)
            if words > 0.30:
                continue
            pool.append(
                {
                    "id": page["id"],
                    "a": a,
                    "b": b,
                    "words": words,
                    "vector": float(scores[i]),
                }
            )
            if len(pool) == 6:
                break
        entail(nli, pool, [(strings[p["a"]], strings[p["b"]]) for p in pool])
    return {"id": page["id"], "pool": pool}


def main():
    from inference import Model

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--models", type=Path, required=True)
    parser.add_argument("--run", type=Path, default=HERE)
    args = parser.parse_args()
    embed, nli = Model(args.models, "embed"), Model(args.models, "nli")
    with gzip.open(args.run / "pages.jsonl.gz") as f:
        out = [
            distant(p, source(args.root, p), embed, nli)
            for p in map(json.loads, f)
            if p["split"] == "rank" and p["status"] == "ok"
        ]
    with (args.run / "far.json").open("x", encoding="utf-8") as f:
        f.write(json.dumps(out, sort_keys=True, separators=(",", ":")) + "\n")


if __name__ == "__main__":
    main()
