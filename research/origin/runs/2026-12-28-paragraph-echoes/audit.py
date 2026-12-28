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
from recount import decisions, hit, judgments, verify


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


def review_edits(pages, groups, labels):
    with (HERE / "edits.tsv").open(encoding="utf-8", newline="") as f:
        edits = list(csv.DictReader(f, delimiter="\t"))
    for edit in edits:
        i, q = int(edit["page"]), int(edit["paragraph"])
        d = labels[i, q]
        if d["item"] != edit["item"] or not edit["reason"]:
            raise ValueError("unmatched edit")
        starts = {s["a"] for s in pages[i]["sentences"]}
        stops = {s["b"] for s in pages[i]["sentences"]}
        a, b = int(edit["start"]), int(edit["end"])
        (r,) = [r for r in groups[i]["paragraphs"] if r["q"] == q]
        if a not in starts or b not in stops or not r["a"] <= a < b <= r["b"]:
            raise ValueError("bad edit range")
        if (edit["operation"], bool(edit["replacement"])) not in (
            ("remove", False),
            ("replace", True),
        ):
            raise ValueError("missing replacement")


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
    combined = original | extra
    review_edits(pages, groups, combined)
    print("All readings", len(combined), "on", len({i for i, _ in combined}), "pages")
    print(
        "Matches at the ending", [k for k, d in combined.items() if hit(pages[k[0]], d)]
    )
    for k, d in extra.items():
        if d["label"] != "cut":
            continue
        ranked = sorted(
            (r for r in data if r["part"] == "reserved"),
            key=lambda r: (-r["prefix"], *key(r)),
        )
        print(
            "Audit",
            d["item"],
            "raw prefix rank",
            [key(r) for r in ranked].index(k) + 1,
            "of",
            len(ranked),
        )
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
