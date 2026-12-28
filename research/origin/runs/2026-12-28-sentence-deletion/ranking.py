"""Fixed review budgets, shuffled decisions and readable deletion pairs."""

import argparse
from pathlib import Path

from omit import omission, passage
from pages import HERE, corpus, inventory, paragraphs

METHODS = ("support", "sim", "combined", "new", "short", "sample")
BUDGET = {"confirm": 18, "previous": 12, "audit": 10}
RESULT = HERE / "scores.gz"


def candidates(pages, part):
    for p in pages:
        if p["part"] == part:
            for g in p["groups"]:
                for r in g.get("rows", []):
                    yield {
                        **r,
                        "page": p["id"],
                        "q": g["q"],
                        "ids": g["ids"],
                        "part": part,
                    }


def key(r):
    return r["page"], r["id"]


def order(tag, r):
    return corpus.sha(f"{tag}/{r['page']}/{r['id']}".encode())


def rank(r, method):
    if method == "sample":
        return order("place1", r)
    if method == "short":
        return r["words"]
    if method == "combined":
        return -(r["support"] + r["sim"]) / (1 + r["new"])
    if method == "new":
        return r["new"]
    return -r[method]


def select(pool, part, method):
    selected = []
    used = set()
    for r in sorted(pool, key=lambda r: (rank(r, method), order("tie1", r))):
        if method == "combined" and r["block"]:
            continue
        if part != "audit" and r["page"] in used:
            continue
        used.add(r["page"])
        selected.append(r)
        if len(selected) == BUDGET[part]:
            break
    return selected


def rankings(pages):
    for part in BUDGET:
        pool = list(candidates(pages, part))
        for method in METHODS:
            yield part, method, select(pool, part, method)


def review(pages):
    rows = {
        key(r): r
        for part, _, items in rankings(pages)
        if part != "audit"
        for r in items
    }
    return sorted(rows.values(), key=lambda r: order("blind1", r)) + list(
        candidates(pages, "audit")
    )


def spans(r, p):
    by_id = {s["id"]: s for s in p["sentences"]}
    ss = [by_id[j] for j in r["ids"]]
    return ss, r["ids"].index(r["id"])


def illustrate(r, p, raw):
    ss, i = spans(r, p)
    a, b = omission(ss, i)
    start, stop = ss[0]["a"], ss[-1]["b"]
    after = passage(raw, ss, i)
    if after != raw[start:a] + raw[b:stop]:
        raise ValueError("deletion changed other bytes")
    return [corpus.text(raw, s) for s in ss], i, " ".join(after.decode().split())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--sheet", choices=["review", "audit"], default="review")
    parser.add_argument("items", type=int, nargs="*")
    args = parser.parse_args()
    pages = paragraphs.read(RESULT)
    sources = [p for p, _ in inventory()]
    seq = (
        r for r in review(pages) if (r["part"] == "audit") == (args.sheet == "audit")
    )
    for n, r in enumerate(seq, 1):
        if args.items and n not in args.items:
            continue
        p = sources[r["page"]]
        raw = corpus.source(args.root, p)
        texts, i, after = illustrate(r, p, raw)
        texts[i] = "⟦" + texts[i] + "⟧"
        print(n, " ".join(texts))
        print("   →", after)


if __name__ == "__main__":
    main()
