"""Measure primary, comparison and diagnostic screens, then draw complete pages."""

import argparse
import gzip
import json
import re
from collections import defaultdict
from hashlib import sha256
from pathlib import Path

from contrast import classify, counts
from scan import scan
from sources import HERE, load

BUDGET = {"focus": 10, "normal": 5, "single": 4}


def corpus(p):
    if p["arm"] == "ptah":
        return "Ptah"
    return "controlled" if "model" in p else "MicrosoftDocs"


def stratum(page):
    c = counts(page)
    return "focus" if c["focus"] else "normal" if c["normal"] else "single"


def order(prefix, r):
    return sha256((prefix + r["sha256"]).encode()).hexdigest()


def draw(pages):
    pool = defaultdict(list)
    seen = set()
    for page in pages:
        if (
            page["status"] != "ok"
            or not 1 <= len(page["marks"]) <= 8
            or page["sha256"] in seen
        ):
            continue
        seen.add(page["sha256"])
        pool[corpus(page), stratum(page)].append(page)
    sample = []
    for (_, s), items in pool.items():
        sample += sorted(items, key=lambda p: order("contrast1/", p))[: BUDGET[s]]
    return sorted(sample, key=lambda p: order("sheet1/", p))


def measure(binary, cache):
    for (r, raw), status, detail in scan(binary, load(cache)):
        row = {**r, **status}
        if detail:
            row["marks"] = classify(raw, *detail)
        yield row


def save(pages):
    return b"".join(
        (json.dumps(x, sort_keys=True, separators=(",", ":")) + "\n").encode()
        for x in pages
    )


def sheets(pages, cache):
    byhash = {r["sha256"]: raw for r, raw in load(cache)}
    for i, p in enumerate(draw(pages), 1):
        raw = byhash[p["sha256"]]
        # In the original review a short context window included a label.
        # Keep offsets intact and mask all front matter in future displays.
        header = re.match(
            rb"(?:\xef\xbb\xbf)?---[ \t]*\r?\n.*?\n---[ \t]*(?:\r?\n|$)", raw, re.DOTALL
        )
        if header:
            raw = b" " * header.end() + raw[header.end() :]
        print(f"\nPage {i:02}")
        for m in p["marks"]:
            a, b = m["start"], m["end"]
            before = raw[max(0, m["lo"] - 250) : a].decode(errors="replace").split()
            after = raw[b : m["hi"] + 95].decode(errors="replace").split()
            print(
                f"{i:02}-{a}",
                " ".join(before),
                "【" + raw[a:b].decode() + "】",
                " ".join(after),
            )


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--binary", type=Path, required=True)
    cli.add_argument("--cache", type=Path, required=True)
    cli.add_argument("--write", type=Path)
    cli.add_argument("--sheets", action="store_true")
    args = cli.parse_args()
    pages = list(measure(args.binary, args.cache))
    raw = save(pages)
    if args.write:
        with args.write.open("xb") as out:
            out.write(gzip.compress(raw, mtime=0))
    elif raw != gzip.decompress((HERE / "pages.jsonl.gz").read_bytes()):
        raise SystemExit("Measurements differ from the published results.")
    if args.sheets:
        sheets(pages, args.cache)
