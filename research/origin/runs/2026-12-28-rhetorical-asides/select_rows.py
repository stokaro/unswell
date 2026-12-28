"""Measure screens and draw a deterministic review sheet."""

import argparse
import gzip
import json
from hashlib import sha256
from pathlib import Path

from asides import FAMILIES, locate
from material import HERE, inputs, paragraphs, table

RESULT = HERE / "results.gz"


def overlap(a, b, lo, hi):
    return a < hi and lo < b


def measure(p, item):
    r, raw, original, old = item
    if any(p[k] != v for k, v in r.items()):
        raise ValueError("unexpected page")
    if original and original["status"] != p["status"]:
        raise ValueError("Ptah exclusion changed")
    result = dict(r, status=p["status"], marks=[])
    if p["status"] != "ok":
        return result
    if sorted(old) != p["old"] or any(
        a[1] > b[0] for a, b in zip(p["excluded"], p["excluded"][1:])
    ):
        raise ValueError("review or source mask changed")
    result.update(words=p["words"], sentences=len(p["ss"]), skipped=0)
    for sid, a, b, _ in p["ss"]:
        if p["part"] == "confirm" and sid in old:
            result["skipped"] += 1
            continue
        m = locate(raw, a, b, p["excluded"])
        if not m and p["part"] != "audit":
            continue
        findings = [f for f in p["findings"] if overlap(a, b, *f[:2])]
        result["marks"].append(
            dict(
                sid=sid,
                a=a,
                b=b,
                line=raw.count(b"\n", 0, a) + 1,
                findings=findings,
                **(m or {}),
            )
        )
    return result


def sheet(pages):
    pool = [(p, m) for p in pages for m in p["marks"]]

    def order(prefix, entry):
        p, m = entry
        return sha256(f"{prefix}/{p['sha256']}/{m['a']}".encode()).digest()

    def take(part, limit, family=None):
        rows = [
            (p, m)
            for p, m in pool
            if p["part"] == part
            and (
                m["focus"]
                if family is None
                else not m["focus"] and m["family"] == family
            )
        ]
        return sorted(rows, key=lambda x: order("aside1", x))[:limit]

    review = take("confirm", 80) + take("external", 24)
    for family in FAMILIES:
        review += take("confirm", 12, family)
    return sorted(review, key=lambda x: order("review1", x)) + [
        (p, m) for p, m in pool if p["part"] == "audit"
    ]


def context(entry, raw):
    p, m = entry
    if sha256(raw).hexdigest() != p["sha256"]:
        raise ValueError("source changed")
    a, b = m["a"], m["b"]

    def text(s):
        return " ".join(s.decode().split())

    return text(raw[:a])[-190:], text(raw[a:b]), text(raw[b:])[:190]


def check_repairs(pages, stage, bodies):
    review = sheet(pages)
    for r in table(HERE / "amendments.tsv"):
        p, m = review[int(r["item"]) - 1]
        a, b = int(r["start"]), int(r["end"])
        body = bodies[p["id"]]
        if a != m["a"] or not m["b"] < b <= len(body):
            raise ValueError("amended interval")
        body[a:b].decode()
        extra = [
            f"{x} {y} {rule}"
            for x, y, rule in stage[p["id"]]["findings"]
            if overlap(a, b, x, y) and not overlap(m["a"], m["b"], x, y)
        ]
        if (", ".join(extra) or "none") != r["extra"]:
            raise ValueError("amended overlap")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("ptah", "cache", "stage"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--write", action="store_true")
    parser.add_argument("--show", action="store_true")
    args = parser.parse_args()
    pages = []
    bodies = []
    stage = paragraphs.read(args.stage)
    for p, item in zip(stage, inputs(args.ptah, args.cache), strict=True):
        pages.append(measure(p, item))
        bodies.append(item[1])
    if args.write:
        data = b"".join(
            (json.dumps(p, sort_keys=True, separators=(",", ":")) + "\n").encode()
            for p in pages
        )
        with RESULT.open("xb") as f:
            f.write(gzip.compress(data, mtime=0))
    if pages != paragraphs.read(RESULT):
        raise ValueError("results changed")
    check_repairs(pages, stage, bodies)
    if args.show:
        for i, entry in enumerate(sheet(pages), 1):
            left, t, right = context(entry, bodies[entry[0]["id"]])
            print(f"{i} [{left}] {t} [{right}]")


if __name__ == "__main__":
    main()
