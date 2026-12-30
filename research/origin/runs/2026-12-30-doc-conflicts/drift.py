"""Exploratory search for old wording that survived an edit on a different page."""

import argparse
import json
import re
from collections import defaultdict
from dataclasses import asdict
from difflib import SequenceMatcher
from pathlib import Path

from compare_pages import BASE, HERE, KNOWN, TOKEN, digest, features, passages
from examples import check
from screen import read

FACT = re.compile(
    r"--|\d|[._]|^(?:only|never|cannot|not|refuse\w*|support\w*|default\w*)$"
)


def updated(root):
    pages = {}
    for entry in read(HERE / "newer.tsv"):
        path = entry["page"]
        raw = (root / BASE / path).read_bytes()
        if digest(raw) != entry["sha256"]:
            raise ValueError(f"wrong revision {path}")
        pages[path] = raw
    return pages


def grams(p):
    ts = TOKEN.findall(p.text.casefold())
    return {tuple(ts[i : i + 3]) for i in range(len(ts) - 2)}


def neighbors(before, after, *, omit=KNOWN):
    if before.keys() != after.keys():
        raise ValueError("page sets differ")
    index = defaultdict(list)
    retained = set()
    for path, raw in after.items():
        for p in passages(path, raw):
            retained.add((p.page, p.text))
            for g in grams(p):
                index[g].append(p)
    for path, raw in before.items():
        if raw == after[path]:
            continue
        for p in passages(path, raw):
            if (path, p.text) in retained:
                continue
            old = grams(p)
            if len(old) < 7:
                continue
            local = {q for g in old for q in index[g] if q.page == path}
            if not local:
                continue

            def sim(other, source=p):
                return SequenceMatcher(
                    None, source.text, other.text, autojunk=False
                ).ratio()

            new = max(local, key=lambda q: (sim(q), -q.line))
            if sim(new) < 0.42:
                continue
            lost = old - grams(new)
            if len(lost) < 2:
                continue
            candidates = {
                q
                for g in lost
                if len(index[g]) <= 50
                for q in index[g]
                if q.page != p.page
            }
            for q in candidates:
                if frozenset((p.page, q.page)) == omit:
                    continue
                match = grams(q)
                overlap = match & lost
                if len(overlap) < 2:
                    continue
                distinctive = features(q.text) & (features(p.text) - features(new.text))
                weight = 1 + int(
                    any(FACT.search(w) for w in distinctive if " " not in w)
                )
                score = (
                    len(overlap)
                    * weight
                    * len(match & old)
                    / (len(match | old) * len(lost))
                )
                yield round(score, 7), p, new, q


def ranked(before, after, limit=20, *, omit=KNOWN):
    kept = set()

    def order(row):
        return (-row[0], *(p.position() for p in row[1:]))

    for score, p, new, q in sorted(neighbors(before, after, omit=omit), key=order):
        key = frozenset((p.page, q.page))
        if key in kept:
            continue
        kept.add(key)
        yield score, p, new, q
        if len(kept) == limit:
            break


def scan(old_dir, new_dir, limit, flags=False):
    """Report candidates for editors. Use only files present at both paths."""

    def files(directory):
        if not directory.is_dir():
            raise ValueError(f"missing directory {directory}")
        return {
            p.relative_to(directory).as_posix()
            for p in directory.rglob("*")
            if p.suffix.lower() in {".md", ".mdx"}
            and p.is_file()
            and not p.is_symlink()
        }

    old, new = files(old_dir), files(new_dir)
    shared = sorted(old & new)
    if len(shared) < 2 or limit < 1:
        raise ValueError("need two shared Markdown paths and a positive limit")
    before = {name: (old_dir / name).read_bytes() for name in shared}
    after = {name: (new_dir / name).read_bytes() for name in shared}
    yield {
        "kind": "inventory",
        "shared": len(shared),
        "old_only": len(old - new),
        "new_only": len(new - old),
    }
    if flags:
        counts, alerts = check(after)
        yield {"kind": "flags", "counts": dict(counts), "unlisted": alerts}
    for score, p, n, q in ranked(before, after, limit, omit=None):
        yield {
            "kind": "review",
            "score": score,
            "old": asdict(p),
            "new": asdict(n),
            "other": asdict(q),
        }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("old", type=Path)
    parser.add_argument("new", type=Path)
    parser.add_argument("--limit", type=int, default=20)
    parser.add_argument("--ptah-flags", action="store_true")
    args = parser.parse_args()
    for row in scan(args.old, args.new, args.limit, args.ptah_flags):
        print(json.dumps(row, ensure_ascii=False))
