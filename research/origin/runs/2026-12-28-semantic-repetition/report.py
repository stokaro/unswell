"""Recount the archived selections and compare them to the frozen review."""

import gzip
import json
from collections import Counter

from corpus import (
    FIELDS,
    HERE,
    double_hit,
    inventory,
    key,
    review_order,
    rows,
    selections,
)
from distant import far_lists, far_order
from endings import MOTIVATION, end_lists, end_order, unseen

LABELS = ("cut", "useful", "new", "uncertain")


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def archive():
    with gzip.open(HERE / "pages.jsonl.gz") as f:
        pages = list(map(json.loads, f))
    for row, r in zip(pages, inventory(), strict=True):
        check(all(row[k] == v for k, v in r.items()), "inventory mismatch")
        if row["status"] != "ok":
            check(
                row["status"] == "incomplete" and row["path"].endswith("/faq.md"),
                "unexpected missing page",
            )
            continue
        ss = row["sentences"]
        check([s["id"] for s in ss] == sorted({s["id"] for s in ss}), "unordered IDs")
        check(all(0 <= s["a"] < s["b"] and s["line"] > 0 for s in ss), "bad byte range")
        check(
            0 <= row["weak"] <= row["pairs"] and row["eligible"] <= len(ss), "bad count"
        )
        check_pool(row, row["pool"], False)
    far = json.loads((HERE / "far.json").read_bytes())
    ranked = [p for p in pages if p["split"] == "rank" and p["status"] == "ok"]
    for row, f in zip(ranked, far, strict=True):
        check(row["id"] == f["id"], "wrong distant page")
        check_pool(row, f["pool"], True)
    return pages, far


def check_pool(page, pool, far, limit=None):
    check(
        len(pool)
        == len({key(p) for p in pool})
        <= (limit if limit is not None else 6 if far else 48),
        "pool size",
    )
    ids = {s["id"] for s in page["sentences"]}
    for p in pool:
        a, b = p["a"], p["b"]
        check(p["id"] == page["id"] and a in ids and b in ids and b > a, "bad pair")
        check((b - a > 6) == far and (not far or p["words"] <= 0.30), "wrong window")
        check(
            -1.000001 <= p["vector"] <= 1.000001
            and all(0 <= p[k] <= 1 for k in ("forward", "reverse", "words")),
            "score range",
        )
        check(p["both"] == min(p["forward"], p["reverse"]), "directional scores")


def judgments(ordered, decisions):
    labels = {}
    for k, (p, row) in enumerate(zip(ordered, decisions, strict=True), 1):
        check(
            int(row["item"]) == k
            and tuple(int(row[c]) for c in ("page", "a", "b")) == key(p),
            "misaligned judgment",
        )
        label = row["label"]
        check(label in LABELS and bool(row["reason"].strip()), "missing decision")
        check(
            bool(row["repair"].strip()) == (label == "cut"),
            "missing or spurious repair",
        )
        labels[key(p)] = label
    return labels


def results(pages, ordered, decisions, lists):
    labels = judgments(ordered, decisions)
    lex = {k: {key(p) for p in v} for k, v in lists if k.endswith("words")}
    ids = {key(p): i for i, p in enumerate(ordered, 1)}
    print(
        "Distinct pairs",
        len(labels),
        "on",
        len({i for i, _, _ in labels}),
        "pages",
        dict(Counter(labels.values())),
    )
    print("method cut useful new uncertain missed_cuts word_overlap profile_matches")
    for name, pairs in lists:
        group = {key(p) for p in pairs}
        counts = Counter(labels[k] for k in group)
        baseline = lex.get(
            name.rpartition("/")[0] + "/words" if "/" in name else "words"
        )
        print(
            name,
            *(counts[k] for k in LABELS),
            sum(v == "cut" and k not in group for k, v in labels.items()),
            len(group & baseline) if baseline else "-",
            sum(double_hit(pages[p["id"]], p) for p in pairs),
        )
    for p in ordered:
        if labels[key(p)] != "cut":
            continue
        page = pages[p["id"]]
        print("Cut", ids[key(p)], page["path"], p, "profile", double_hit(page, p))
        print("Ranks", [(name, v.index(p) + 1) for name, v in lists if p in v])


def main():
    pages, far = archive()
    for split in ("dev", "read", "rank"):
        group = [p for p in pages if p["split"] == split and p["status"] == "ok"]
        print(
            split,
            len(group),
            "pages",
            sum(len(p["sentences"]) for p in group),
            "sentences",
            sum(len(p["pool"]) for p in group),
            "shortlisted",
            sum(bool(p["pairs"]) for p in group),
            "with candidates",
            {
                k: sum(p[k] for p in group)
                for k in ("words", "eligible", "pairs", "weak", "length_excluded")
            },
        )
    check(
        [int(r["id"]) for r in rows("reading.tsv")]
        == [p["id"] for p in pages if p["split"] == "read"],
        "reading alignment",
    )
    print("Nearby")
    results(
        pages,
        review_order(pages),
        rows("review.tsv"),
        [("/".join(k), v) for k, v in selections(pages)],
    )
    print(
        "Distant",
        sum(len(p["pool"]) for p in far),
        "shortlisted",
        sum(bool(p["pool"]) for p in far),
        "pages",
    )
    results(pages, far_order(far), rows("far-review.tsv"), list(far_lists(far)))
    end = json.loads((HERE / "endings.json").read_bytes())
    ids = unseen(pages, far)
    check(len(ids) == 77 and set(ids).isdisjoint(MOTIVATION), "follow-up split")
    check(
        [r["id"] for r in end] == sorted(ids + list(MOTIVATION)), "follow-up alignment"
    )
    for row in end:
        pool = row["pool"]
        check(
            all(p["words"] <= 0.3 and p["b"] == p["a"] + 1 for p in pool), "bad ending"
        )
        check_pool(pages[row["id"]], pool, False, len(pages[row["id"]]["sentences"]))
        if row["id"] in MOTIVATION:
            selected = [p for p in pool if (p["a"], p["b"]) == MOTIVATION[row["id"]]]
            print("Motivating pair", row["id"], selected)
    counts = [len(r["pool"]) for r in end if r["id"] in ids]
    print("Endings", sum(counts), "pairs on", sum(bool(n) for n in counts), "pages")
    results(pages, end_order(end), rows("end-review.tsv"), list(end_lists(end)))
    probes = json.loads((HERE / "probes.json").read_bytes())
    check(
        [p["id"] for p in probes] == [p["id"] for p in pages if p["split"] == "dev"],
        "probe split",
    )
    for r, p in zip(rows("controls.tsv"), probes, strict=True):
        check(
            (int(r["page"]), int(r["sentence"])) == (p["id"], p["sentence"]),
            "control alignment",
        )
    for field in FIELDS:
        print(
            "Control",
            field,
            dict(
                Counter(
                    "win"
                    if p["same"][field] > p["changed"][field]
                    else "tie"
                    if p["same"][field] == p["changed"][field]
                    else "loss"
                    for p in probes
                )
            ),
        )


if __name__ == "__main__":
    main()
