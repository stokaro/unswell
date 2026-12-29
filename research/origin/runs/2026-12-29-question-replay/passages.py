"""Reconstruct the two sets and the exact single-sentence interventions."""

import argparse
import hashlib
import json
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
OLD = HERE.parent / "2026-12-29-claim-evidence"
sys.path.insert(1, str(OLD))
from report import (
    DRAW,
    RESULT,
    all_reviews,
    comparisons,
    corpus,
    outline,
    paragraphs,
    spans,
    verify,
)

# isort: split
from omit import omission


def digest(s):
    return hashlib.sha256(s.encode()).hexdigest()


def index():
    _, rows, sources = verify()
    data = paragraphs.read(RESULT)
    earlier = list(all_reviews(data, json.loads(DRAW.read_text())))
    seen = {r["page"] for _, r, _ in rows} | {r["page"] for r, _ in earlier}
    if len(seen) != 139:
        raise ValueError("review history changed")
    was = {k: (r, d) for k, r, d in comparisons()}
    was.update({k: (r, d) for k, r, d in rows if d["label"] == "cut"})
    quotes = defaultdict(list)
    for row in outline(was, sources):
        for span in row["anchors"].split():
            quotes[row["item"]].append(tuple(map(int, span.split("-"))))
    was.update({k: (r, d) for k, r, d in rows if k in {"N90", "S9", "S37"}})
    for item, (r, d) in was.items():
        page = sources[r["page"]]
        ss, i = spans(r, page)
        a, b = omission(ss, i)
        if (a, b) != (int(d["start"]), int(d["end"])):
            raise ValueError("earlier cut moved")
        group = {"P4": "withdrawn", "N169": "style"}.get(
            item, "cut" if d["label"] == "cut" else "keep"
        )
        refs = [(ss[0]["a"], ss[-1]["b"]), *quotes[item]]
        lo, hi = min(x for x, _ in refs), max(y for _, y in refs)
        yield item, group, page, ss, i, (lo, hi)
    count = 0
    for p in data:
        if p["id"] in seen or p["part"] == "incomplete":
            continue
        groups = [g for g in p["groups"] if g["status"] == "ready"]
        if not groups:
            continue
        pick = min(groups, key=lambda g: digest(f"question1/{p['id']}/{g['q']}"))
        page = sources[p["id"]]
        by_id = {s["id"]: s for s in page["sentences"]}
        ss = [by_id[i] for i in pick["ids"]]
        count += 1
        for i in (0, 1):
            yield (
                f"Q{count:02d}{'ab'[i]}",
                "reserved",
                page,
                ss,
                i,
                (
                    ss[0]["a"],
                    ss[-1]["b"],
                ),
            )


def window(raw, lo, hi, old):
    if old:
        # Keep the entire lines of cited fragments, including surrounding
        # words that give the citation its meaning.
        lo = raw.rfind(b"\n", 0, lo) + 1
        hi = raw.find(b"\n", hi)
        if hi == -1:
            hi = len(raw)
    return lo, hi


def excerpt(raw, lo, hi, left, right):
    if not lo <= left <= right <= hi:
        raise ValueError("cut outside context")
    return " ".join((raw[lo:left] + raw[right:hi]).decode().split())


def material(root):
    for item, group, page, ss, i, bounds in index():
        raw = corpus.source(root, page)
        old = group != "reserved"
        lo, hi = window(raw, *bounds, old)
        a, b = omission(ss, i)
        if not lo <= a < b <= hi:
            raise ValueError("cut outside context")

        texts = {
            "full": excerpt(raw, lo, hi, a, a),
            "target": excerpt(raw, lo, hi, a, b),
            "empty": "",
        }
        if not old:
            texts["other"] = excerpt(raw, lo, hi, *omission(ss, 1 - i))
        yield {
            "id": item,
            "group": group,
            "page": page["id"],
            "sentence": ss[i]["id"],
            "line": ss[i]["line"],
            "start": a,
            "end": b,
            "lo": lo,
            "hi": hi,
            "removed": corpus.text(raw, ss[i]),
            "texts": texts,
        }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", required=True, type=Path)
    args = parser.parse_args()
    for r in material(args.root):
        print(r["id"], r["page"], r["removed"])
        if not r["id"].endswith("b"):
            print("  ", r["texts"]["full"])


if __name__ == "__main__":
    main()
