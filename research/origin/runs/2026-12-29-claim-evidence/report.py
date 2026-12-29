"""Reconcile scores, candidate sets, decisions and exact supporting passages."""

import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path

from evidence import (
    DRAW,
    HERE,
    METHODS,
    RESULT,
    all_reviews,
    bundle,
    corpus,
    inventory,
    key,
    paragraphs,
    review,
    scored,
    select,
    spans,
)

# isort: split
# Import the previous study after evidence has located its directory.
from outcomes import check
from pages import table
from ranking import candidates
from ranking import select as previous_selection
from replay import replay

PREFIX = {"audit": "N", "review": "S"}


def sheets():
    for name, prefix in PREFIX.items():
        labels = table(HERE / (name + ".tsv"))
        for n, (r, d) in enumerate(zip(review(name), labels, strict=True), 1):
            yield prefix + str(n), r, d


def comparisons():
    previous = paragraphs.read(RESULT)
    earlier = list(all_reviews(previous, json.loads(DRAW.read_text())))
    seen = {key(r): d for r, d in earlier}
    ranked = previous_selection(
        list(candidates(previous, "confirm")), "confirm", "combined"
    )
    controls = [key(r) for r in ranked if seen[key(r)]["label"] != "cut"][:5]
    for r, d in earlier:
        prefix = {"confirm": "R", "previous": "R", "pairs": "P", "audit": "A"}[
            r["part"]
        ]
        name = prefix + d["item"]
        if d["label"] == "cut" or key(r) in controls or name == "R107":
            yield name, r, d


def anchors(row, start, end, size):
    result = []
    for pair in row["anchors"].split():
        left, right = map(int, pair.split("-"))
        if not (0 <= left < right <= size) or (left < end and start < right):
            raise ValueError(f"unavailable evidence {pair}")
        result.append((left, right))
    if not result or row["outcome"] not in {"backed", "gap", "rhetoric"}:
        raise ValueError("invalid review")
    return result


def outline(selected, sources, root=None):
    rows = table(HERE / "claims.tsv")
    if set(selected) != {d["item"] for d in rows}:
        raise ValueError("claim coverage changed")
    for d in rows:
        name = d["item"]
        r, decision = selected[name]
        p = sources[r["page"]]
        ss, i = spans(r, p)
        a, b = int(decision["start"]), int(decision["end"])
        raw = corpus.source(root, p) if root else None
        size = len(raw) if raw else p["sentences"][-1]["b"]
        refs = anchors(d, a, b, size)
        outside = any(x < ss[0]["a"] or y > ss[-1]["b"] for x, y in refs)
        quotes = []
        if raw:
            for x, y in refs:
                # The original bytes must be recoverable in the shortened page.
                shifted = x if y <= a else x - (b - a)
                if (raw[:a] + raw[b:])[shifted : shifted + y - x] != raw[x:y]:
                    raise ValueError("lost witness")
                quotes.append(" ".join(raw[x:y].decode().split()))
        yield {
            **d,
            "original": corpus.text(raw, ss[i]) if raw else "",
            "outside": outside,
            "quotes": quotes,
            "url": p["url"] + "#L" + str(ss[i]["line"]),
        }


def recount(scores, rows):
    labels = {key(r): d for _, r, d in rows}
    if len(labels) != len(rows):
        raise ValueError("duplicate decision")
    for part in ["confirm", "previous"]:
        group = [r for r in scores if r["part"] == part]
        sub = [(r, d) for _, r, d in rows if r["part"] == part]
        print(
            part,
            len(group),
            "pages",
            len({r["page"] for r in group}),
            "paragraphs",
            len({(r["page"], r["q"]) for r in group}),
            "read",
            len(sub),
            Counter(d["label"] for r, d in sub),
        )
        print(
            "split",
            sum(len(r["clauses"]) > 1 for r in group),
            "lowered",
            sum(r["single"] > r["weakest"] for r in group),
            "pair scores",
            sum(len(c["scores"]) for r in group for c in r["clauses"]),
        )
        for method in METHODS:
            items = select(group, method, part == "confirm")
            print(
                method,
                len(items),
                "cuts",
                [
                    labels[key(r)]["item"]
                    for r in items
                    if labels[key(r)]["label"] == "cut"
                ],
                Counter(labels[key(r)]["label"] for r in items),
            )


def verify(root=None, binary=None):
    if binary and not root:
        raise ValueError("replay needs the pinned sources")
    sources = [p for p, _ in inventory()]
    scores = list(scored())
    for r in scores:
        if root:
            p = sources[r["page"]]
            raw = corpus.source(root, p)
            expected, _ = bundle(raw, r, p)
            observed = [{"a": c["a"], "b": c["b"]} for c in r["clauses"]]
            if expected["veto"] != r["veto"] or expected["clauses"] != observed:
                raise ValueError("source features changed")
    rows = list(sheets())
    for name, r, d in rows:
        p = sources[r["page"]]
        check(int(name[1:]), r, d, p)
        if binary:
            replay(binary, root, p, d)
    return scores, rows, sources


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path)
    parser.add_argument("--binary", type=Path)
    args = parser.parse_args()
    scores, rows, sources = verify(args.root, args.binary)
    recount(scores, rows)
    selected = {n: (r, d) for n, r, d in comparisons()}
    selected.update({n: (r, d) for n, r, d in rows if d["label"] == "cut"})
    grouped = defaultdict(list)
    for row in outline(selected, sources, args.root):
        grouped[row["item"]].append(row)
        if args.root:
            if len(grouped[row["item"]]) == 1:
                print(row["item"], row["original"])
            print("  ", row["outcome"], row["claim"], row["quotes"])
    print("claims", Counter(row["outcome"] for rs in grouped.values() for row in rs))
    for k, rs in grouped.items():
        print(
            k,
            selected[k][1]["label"],
            sorted({r["outcome"] for r in rs}),
            "external" if any(r["outside"] for r in rs) else "internal",
            rs[0]["url"],
        )


if __name__ == "__main__":
    main()
