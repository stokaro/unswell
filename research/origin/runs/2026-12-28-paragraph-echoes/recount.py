"""Check the frozen paragraph review and recount the method comparisons offline."""

import argparse
import csv
from collections import Counter
from pathlib import Path

from paragraphs import (
    BUDGET,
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
    read,
)

LABELS = ("cut", "useful", "new", "uncertain")
BASIS = ("opening", "adjacent", "context")


def check(ok, why):
    if not ok:
        raise ValueError(why)


def verify(groups, pages, root=None):
    seen, _ = exposure()
    for row, p in zip(groups, pages, strict=True):
        i = p["id"]
        part = p["split"]
        if p["status"] != "ok":
            part = "incomplete"
        elif part == "rank":
            part = "prior" if i in seen else "reserved"
        check(row["id"] == i and row["part"] == part, "wrong split")
        rr = row["paragraphs"]
        check(part in BUDGET or not rr, "excluded page")
        ids = [r["q"] for r in rr]
        check(ids == sorted(set(ids)), "paragraph IDs")
        if root is not None:
            raw = corpus.source(root, p)
            spans = [(r["q"], r["a"], r["b"]) for r in rr]
            rebuilt = list(group(p, raw, spans, seen.get(i, set())))
            for r, derived in zip(rr, rebuilt, strict=True):
                status = (
                    "candidate" if r["status"] in ("scored", "length") else r["status"]
                )
                check(
                    all(
                        (r[k] if k != "status" else status) == v
                        for k, v in derived.items()
                    ),
                    "source reconstruction",
                )
        loc = {s["id"]: s for s in p.get("sentences", [])}
        for r in rr:
            check(
                r["status"]
                in ("short", "alignment", "structure", "exposed", "length", "scored"),
                "unknown status",
            )
            if r["status"] != "scored":
                continue
            seq = r["ids"]
            check(
                len(seq) >= 3 and seq == list(range(seq[0], seq[-1] + 1)),
                "nonconsecutive passage",
            )
            check(seen.get(i, set()).isdisjoint(seq), "previous review leaked")
            check(
                loc[seq[0]]["a"] == r["a"] and loc[seq[-1]]["b"] == r["b"],
                "paragraph boundaries",
            )
            check(type(r["old"]) is bool, "bad short flag")
            for name in METHODS[:-1]:
                check(
                    (-1 if name in ("adjacent", "opening") else 0) <= r[name] <= 1,
                    "score range",
                )


def judgments(data, pages, rows, selector=blind):
    result = {}
    for item, (r, row) in enumerate(zip(selector(data), rows, strict=True), 1):
        p, q = key(r)
        check(
            (int(row["item"]), int(row["page"]), int(row["paragraph"])) == (item, p, q),
            "review key",
        )
        last = next(s for s in pages[p]["sentences"] if s["id"] == r["ids"][-1])
        check(
            tuple(int(row[k]) for k in ("closing", "start", "end"))
            == (last["id"], last["a"], last["b"]),
            "closing span",
        )
        check(row["label"] in LABELS and row["reason"].strip(), "decision")
        cut = row["label"] == "cut"
        check(
            (row["basis"] in BASIS if cut else not row["basis"])
            and bool(row["repair"].strip()) == cut,
            "cut evidence",
        )
        result[p, q] = row
    return result


def hit(p, row):
    return any(
        max(int(row["start"]), span["start"]) < min(int(row["end"]), span["end"])
        for f in p["repetition"]
        for span in f["ranges"]
    )


def report(groups, pages, rows):
    data = candidates(groups)
    labels = judgments(data, pages, rows)
    selections = dict(lists(data))
    print(
        "All",
        len(labels),
        "on",
        len({i for i, _ in labels}),
        "pages",
        dict(Counter(d["label"] for d in labels.values())),
    )
    print(
        "Profile hits",
        [(d["item"], d["label"]) for (i, _), d in labels.items() if hit(pages[i], d)],
    )
    for part in [*BUDGET, "sample"]:
        if part in BUDGET:
            subset = [r for r in data if r["part"] == part]
            print(
                part,
                len({r["page"] for r in subset}),
                "pages with candidates",
                dict(
                    Counter(
                        r["status"]
                        for p in groups
                        if p["part"] == part
                        for r in p["paragraphs"]
                    )
                ),
            )
            print(
                "Short baseline",
                sum(r["old"] for r in subset),
                "on",
                len({r["page"] for r in subset if r["old"]}),
                "pages",
            )
        rankings = {method: v for (k, method), v in selections.items() if k == part}
        union = {key(r) for v in rankings.values() for r in v}
        total = Counter(labels[k]["label"] for k in union)
        print(part, "union", len(union), dict(total))
        adj = {key(r) for r in rankings.get("adjacent", [])}
        print("method n cut useful new uncertain missed-in-union shared-with-adjacent")
        for method, v in rankings.items():
            selected = {key(r) for r in v}
            c = Counter(labels[k]["label"] for k in selected)
            print(
                method,
                len(v),
                *(c[k] for k in LABELS),
                total["cut"] - c["cut"],
                len(adj & selected),
            )
    for k, d in labels.items():
        if d["label"] == "cut":
            print(
                "Cut",
                d["item"],
                d["basis"],
                pages[k[0]]["path"],
                [
                    (name, n)
                    for name, v in selections.items()
                    for n, r in enumerate(v, 1)
                    if key(r) == k
                ],
            )
    for i, b in exposure()[1].items():
        print(
            "Previous",
            i,
            b,
            [
                (r["status"], len(r["ids"]), r["ids"][-1] == b)
                for r in groups[i]["paragraphs"]
                if b in r["ids"]
            ],
        )


def decisions():
    with (HERE / "review.tsv").open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument(
        "--root",
        type=Path,
        help="Also verify the pinned Ptah sources and reapply the structural filters",
    )
    args = cli.parse_args()
    pages = archive()
    groups = read(HERE / "scored.gz")
    verify(groups, pages, args.root)
    report(groups, pages, decisions())


if __name__ == "__main__":
    main()
