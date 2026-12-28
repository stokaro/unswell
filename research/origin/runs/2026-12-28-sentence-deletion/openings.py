"""Reproduce the two paired checks of openings on development pages."""

import argparse
import json
from collections import Counter
from itertools import product
from pathlib import Path

from omit import COMMON, guard, passage
from outcomes import annotated, check, decisions, position
from pages import HERE, OLD, corpus, inventory, paragraphs, table
from ranking import RESULT, illustrate, key, order

DRAW = HERE / "pairs.json"


def eligible(raw, src, p, marked):
    records = {s["id"]: s for s in src["sentences"]}
    for g in p["groups"]:
        if g["status"] != "ready" or marked.intersection(g["ids"]):
            continue
        ss = [records[j] for j in g["ids"]]
        group = []
        for i, s in enumerate(ss):
            a, b = s["a"], s["b"]
            if s["words"] > 12 or guard(raw[a:b], raw[b:].lstrip()[:64]):
                continue
            words = set(corpus.tokens(corpus.text(raw, s))) - COMMON
            remaining = set(corpus.tokens(passage(raw, ss, i).decode()))
            group.append(
                {
                    "page": p["id"],
                    "q": g["q"],
                    "ids": g["ids"],
                    "id": s["id"],
                    "first": i == 0,
                    "words": s["words"],
                    "new": len(words - remaining),
                }
            )
        if group:
            yield group


def pairs(root, pages):
    contrasts = paragraphs.read(
        OLD.parent / "2026-12-28-contextual-contrasts/pages.jsonl.gz"
    )
    masks = {
        d["sha256"]: {m["sentence"] for m in d.get("marks", [])}
        for d in contrasts
        if d["arm"] == "ptah"
    }
    for p, (src, _) in zip(pages, inventory(), strict=True):
        if p["part"] != "dev" or src["split"] == "read" or src["part"] == "audit":
            continue
        raw = corpus.source(root, src)
        first, later = [], []
        for group in eligible(raw, src, p, masks.get(src["sha256"], set())):
            a = group[0]
            if a["first"] and len(group) > 1:
                b = min(group[1:], key=lambda r: abs(a["words"] - r["words"]))
                yield ["paragraph", a, b]
            elif a["first"]:
                first.append(a)
            else:
                later.extend(group)
        matches = [
            (a, b)
            for a, b in product(first, later)
            if abs(a["words"] - b["words"]) <= 2 and abs(a["new"] - b["new"]) <= 1
        ]
        if matches:

            def distance(pair):
                left, right = pair
                return (
                    left["new"] + right["new"],
                    abs(left["words"] - right["words"]),
                    left["id"],
                    right["id"],
                )

            yield ["page", *min(matches, key=distance)]


def shuffled(data):
    return sorted(
        [r for _, a, b in data for r in (a, b)], key=lambda r: order("position1", r)
    )


def judgments(data, pages=None):
    if pages is None:
        pages = paragraphs.read(RESULT)
    sources = [p for p, _ in inventory()]
    labels = table(HERE / "openings.tsv")
    for n, (r, d) in enumerate(zip(shuffled(data), labels, strict=True), 1):
        p = sources[r["page"]]
        s = check(n, r, d, p)
        yield {**r, "part": "pairs"}, annotated(pages, p, s, d)


def all_reviews(pages, data):
    used = set()
    for r, d in [*decisions(pages), *judgments(data, pages)]:
        if key(r) in used:
            raise ValueError("duplicate review across draws")
        if r["part"] == "pairs" and pages[r["page"]]["part"] != "dev":
            raise ValueError("paired review outside development")
        used.add(key(r))
        yield r, d


def report(data):
    labels = {key(r): d for r, d in judgments(data)}
    if len(labels) != 2 * len(data):
        raise ValueError("duplicate candidate")
    for kind in ("paragraph", "page"):
        subset = [(a, b) for name, a, b in data if name == kind]
        print(
            kind,
            len(subset),
            "pages",
            len({a["page"] for a, _ in subset}),
            Counter(
                (labels[key(a)]["label"] == "cut", labels[key(b)]["label"] == "cut")
                for a, b in subset
            ),
        )
    for k, d in labels.items():
        if d["label"] == "cut":
            print(d["item"], d["url"], k)

    rows = list(all_reviews(paragraphs.read(RESULT), data))
    cuts = [r for r, d in rows if d["label"] == "cut"]
    print("All sheets", len(rows), "pages", len({r["page"] for r, _ in rows}))
    print("labels", Counter(d["label"] for _, d in rows))
    print("cuts", Counter(map(position, cuts)), "pages", len({r["page"] for r in cuts}))
    print(
        "overlaps",
        [(r["part"], d["item"], d["label"], d["old"]) for r, d in rows if d["old"]],
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    if args.root:
        sources = [p for p, _ in inventory()]
        data = list(pairs(args.root, paragraphs.read(RESULT)))
        if args.write:
            with DRAW.open("x") as f:
                print(json.dumps(data, separators=(",", ":")), file=f)
        if data != json.loads(DRAW.read_text()):
            raise ValueError("pair draw changed")
        for i, r in enumerate(shuffled(data), 1):
            p = sources[r["page"]]
            texts, j, after = illustrate(r, p, corpus.source(args.root, p))
            texts[j] = "⟦" + texts[j] + "⟧"
            print(i, " ".join(texts))
            print("  →", after)
    else:
        report(json.loads(DRAW.read_text()))


if __name__ == "__main__":
    main()
