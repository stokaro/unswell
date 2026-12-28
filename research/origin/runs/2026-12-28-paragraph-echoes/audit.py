"""Complete the reserved review and replay two known examples separately."""

import argparse
import csv
import json
from collections import Counter
from pathlib import Path

from paragraphs import (
    HERE,
    METHODS,
    archive,
    blind,
    candidates,
    corpus,
    exposure,
    group,
    key,
    lists,
    order,
    read,
)
from recount import decisions, judgments, verify


def remaining(data):
    done = {key(r) for r in blind(data)}
    return sorted(
        (r for r in data if r["part"] == "reserved" and key(r) not in done),
        key=lambda r: order("finish1", r),
    )


def replay(groups, pages, root, models):
    from inference import Model

    from score import score

    embed, nli = Model(models, "embed"), Model(models, "nli")
    seen, cuts = exposure()
    for i, b in cuts.items():
        rr = groups[i]["paragraphs"]
        (target,) = [r for r in rr if b in r["ids"]]
        if len(target["ids"]) < 3:
            continue
        p = pages[i]
        raw = corpus.source(root, p)
        spans = [(r["q"], r["a"], r["b"]) for r in rr]
        page = {
            "paragraphs": list(group(p, raw, spans, seen[i].difference(target["ids"])))
        }
        score(page, p, raw, embed, nli)
        eligible = [r for r in page["paragraphs"] if r["status"] == "scored"]
        (example,) = [r for r in eligible if r["q"] == target["q"]]
        out = {"page": i, "paragraph": target["q"]}
        for method in METHODS:
            field = "adjacent" if method == "short" else method
            ranks = sorted(
                [r for r in eligible if method != "short" or r["old"]],
                key=lambda r: (-r[field], r["q"]),
            )
            out[method] = [
                ranks.index(example) + 1 if example in ranks else None,
                len(ranks),
            ]
        yield out


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--root", type=Path)
    cli.add_argument("--models", type=Path)
    args = cli.parse_args()
    pages = archive()
    groups = read(HERE / "scored.gz")
    verify(groups, pages, args.root)
    if args.models:
        if not args.root:
            cli.error("set --root for model replay")
        print(json.dumps(list(replay(groups, pages, args.root, args.models)), indent=2))
        return
    data = candidates(groups)
    original = judgments(data, pages, decisions())
    with (HERE / "audit.tsv").open(encoding="utf-8", newline="") as f:
        extra = judgments(
            data, pages, list(csv.DictReader(f, delimiter="\t")), selector=remaining
        )
    full = {k: v for k, v in original.items() if groups[k[0]]["part"] == "reserved"}
    print("Previously read", len(full), "added", len(extra))
    full.update(extra)
    if set(full) != {key(r) for r in data if r["part"] == "reserved"}:
        raise ValueError("coverage gap")
    print("Reserved", len(full), dict(Counter(d["label"] for d in full.values())))
    selected = {
        key(r) for (part, _), rs in lists(data) if part == "reserved" for r in rs
    }
    print(
        "Missed cuts",
        [k for k, d in full.items() if d["label"] == "cut" and k not in selected],
    )


if __name__ == "__main__":
    main()
