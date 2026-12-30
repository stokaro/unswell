"""Build the three queues and export a single masked review sheet."""

import argparse
import csv
from pathlib import Path

from compare_pages import (
    HERE,
    KNOWN,
    digest,
    inventory,
    pair_pages,
    passages,
    shortlist,
)
from examples import check

METHODS = ("lexical", "contrast", "model")


def read(path):
    with path.open(encoding="utf8") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def write(path, header, rows):
    with path.open("w", encoding="utf8") as f:
        out = csv.writer(f, delimiter="\t", lineterminator="\n")
        out.writerow(header)
        out.writerows(rows)


def select(blocks, scored, limit=20):
    choices = {}
    for col, name in enumerate(METHODS, start=2):

        def order(row, i=col):
            signal = row[i] if i < 4 else min(row[4:6])
            return (-signal, row[:2])

        pages = set()
        for row in sorted(scored, key=order):
            group = pair_pages(blocks, row)
            if group == KNOWN or group in pages:
                continue
            pages.add(group)
            choices.setdefault(row[:2], {})[name] = len(pages)
            if len(pages) == limit:
                break
    return choices


def key(pair):
    return digest(f"docs1/{pair[0]}/{pair[1]}".encode())[:12]


def cases(blocks, choices):
    for pair in sorted(choices, key=key):
        a, b = (blocks[i] for i in pair)
        yield (
            key(pair),
            *pair,
            a.position(),
            b.position(),
            *(choices[pair].get(k, "-") for k in METHODS),
        )


def scores_from(scored):
    return [
        (
            int(r["a"]),
            int(r["b"]),
            *(float(r[k]) for k in ("lexical", "contrast", "forward", "reverse")),
        )
        for r in read(scored)
    ]


def rebuild(root, scored, out=None, show=False):
    data = inventory(root)
    blocks = [p for path, raw in data.items() for p in passages(path, raw)]
    saved = scores_from(scored)
    if [r[:4] for r in saved] != shortlist(blocks):
        raise ValueError("source or retrieval changed")
    choices = select(blocks, saved)
    queue = list(cases(blocks, choices))
    counts, alerts = check(data)
    print("queue", len(queue), "examples", dict(counts), "alerts", len(alerts))
    if show:
        for i, (k, a, b, x, y, *_) in enumerate(queue, 1):
            print(i, k, x, y)
            print(blocks[a].text)
            print(blocks[b].text)
    sheets = [
        ("queue.tsv", ["key", "a", "b", "first", "second", *METHODS], queue),
        ("examples.tsv", ["page", "start", "end", "command", "option"], alerts),
    ]
    for name, header, rows in sheets:
        if out:
            write(out / name, header, rows)
        elif read(HERE / name) != [
            dict(zip(header, map(str, r), strict=True)) for r in rows
        ]:
            raise ValueError(f"{name} changed")
    return blocks, saved, choices


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", required=True, type=Path)
    parser.add_argument("--scores", type=Path, default=HERE / "pairs.tsv")
    parser.add_argument("--export", type=Path)
    parser.add_argument("--show", action="store_true")
    args = parser.parse_args()
    rebuild(args.root, args.scores, args.export, args.show)
