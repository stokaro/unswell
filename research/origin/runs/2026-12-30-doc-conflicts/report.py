"""Recount archived decisions or verify both Ptah checkouts."""

import argparse
from collections import Counter
from pathlib import Path

from compare_pages import HERE, KNOWN, Passage, digest, inventory, pair_pages
from drift import ranked, updated
from examples import check
from screen import METHODS, cases, read, rebuild, scores_from, select


def require(ok, message):
    if not ok:
        raise ValueError(message)


def review(rows, decisions, field):
    keys = [r[field] for r in rows]
    require(len(keys) == len(set(keys)), "duplicate candidate")
    require(keys == [r[field] for r in decisions], "review does not match candidates")
    for d in decisions:
        require(
            d["verdict"] in {"same", "scope", "unclear", "conflict"}
            and d["reason"].strip(),
            "missing decision",
        )
    return Counter(r["verdict"] for r in decisions)


def locations():
    blocks = {}
    for r in read(HERE / "locations.tsv"):
        page, interval = r["position"].rsplit(":", 1)
        first, last = map(int, interval.split("-"))
        i = int(r["id"])
        require(i not in blocks and 0 < first <= last, "invalid passage location")
        # Only equality of normalized text is needed for an offline recount.
        blocks[i] = Passage(page, first, last, 0, 0, r["sha256"])
    return blocks


def recount():
    scores = scores_from(HERE / "pairs.tsv")
    blocks = locations()
    require(
        len({r[:2] for r in scores}) == len(scores) == 664,
        "duplicate or missing scores",
    )
    require({i for r in scores for i in r[:2]} == blocks.keys(), "passage set changed")
    for a, b, lex, cue, f, r in scores:
        require(
            a < b
            and blocks[a].page != blocks[b].page
            and 0 <= f <= 1
            and 0 <= r <= 1
            and 0 <= lex <= 1
            and lex <= cue <= 2.52,
            "invalid pair",
        )
    controls = sorted(
        [r for r in scores if pair_pages(blocks, r) == KNOWN],
        key=lambda row: (-min(row[4:]), row[:2]),
    )
    require(len(controls) == 39, "control set changed")
    for rank, row in enumerate(controls, 1):
        a, b = (blocks[i] for i in row[:2])
        if a.line in {3418, 361} and b.line == 150:
            print("known case", rank, "of", len(controls), a.position(), b.position())

    queue = read(HERE / "queue.tsv")
    expected = [list(map(str, row)) for row in cases(blocks, select(blocks, scores))]
    require([list(row.values()) for row in queue] == expected, "queue ranks changed")
    decisions = read(HERE / "review.tsv")
    print("unique", len(queue), dict(review(queue, decisions, "key")))
    for name in METHODS:
        selected = [
            (r, d) for r, d in zip(queue, decisions, strict=True) if r[name] != "-"
        ]
        exact = sum(
            blocks[int(r["a"])].text == blocks[int(r["b"])].text for r, _ in selected
        )
        print(
            name,
            len(selected),
            dict(Counter(d["verdict"] for _, d in selected)),
            "identical",
            exact,
        )

    drift = read(HERE / "drift.tsv")
    print(
        "changed wording",
        len(drift),
        dict(review(drift, read(HERE / "drift-review.tsv"), "other")),
    )
    for name in ("examples.tsv", "newer-examples.tsv"):
        alerts = read(HERE / name)
        print(name, len(alerts), dict(Counter(r["option"] for r in alerts)))
    return blocks


def verify(root, newer, blocks):
    actual, _, _ = rebuild(root, HERE / "pairs.tsv")
    for i, b in blocks.items():
        p = actual[i]
        require(
            p.position() == b.position() and digest(p.text.encode()) == b.text,
            "passage changed",
        )
    before, after = inventory(root), updated(newer)
    require(
        len(after) == len(read(HERE / "newer.tsv")) == 182,
        "incomplete second inventory",
    )
    print("changed pages", sum(raw != after[k] for k, raw in before.items()))
    counts, alerts = check(after)
    print("newer flags", dict(counts))
    require(
        [list(map(str, row)) for row in alerts]
        == [list(r.values()) for r in read(HERE / "newer-examples.tsv")],
        "flag alerts changed",
    )
    rows = [
        [str(s), p.position(), n.position(), q.position()]
        for s, p, n, q in ranked(before, after)
    ]
    require(
        rows == [list(r.values()) for r in read(HERE / "drift.tsv")],
        "changed-wording ranking differs",
    )
    print("both snapshots verified")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path)
    parser.add_argument("--newer", type=Path)
    args = parser.parse_args()
    if bool(args.root) != bool(args.newer):
        parser.error("supply both --root and --newer")
    saved = recount()
    if args.root:
        verify(args.root, args.newer, saved)
