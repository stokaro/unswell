"""Reconstruct whole paragraphs against the sentence study's frozen locations."""

import argparse
import bisect
import gzip
import hashlib
import itertools
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
OLD = HERE.parent / "2026-12-28-semantic-repetition"
sys.path.insert(1, str(OLD))

import corpus
from endings import MOTIVATION, ending

METHODS = ("adjacent", "opening", "first", "prefix", "short")
BUDGET = {"prior": 20, "reserved": 10}
BOUNDARY = re.compile(
    rb"(?m)^[ \t]*(?:#{1,6}\s|[-*+]\s|\d+[.)]\s|[>|]|`{3,}|~{3,}|:::)|\n[ \t]*\r?\n"
)


def archive():
    with gzip.open(OLD / "pages.jsonl.gz") as f:
        pages = list(map(json.loads, f))
    for page, entry in zip(pages, corpus.inventory(), strict=True):
        if any(page[k] != v for k, v in entry.items()):
            raise ValueError("archive identity")
    return pages


def exposure():
    seen = {}
    cuts = {}
    for name in ("review.tsv", "far-review.tsv", "end-review.tsv"):
        for r in corpus.rows(name):
            i, a, b = (int(r[k]) for k in ("page", "a", "b"))
            seen.setdefault(i, set()).update((a, b))
            if r["label"] == "cut":
                cuts[i] = b
    for i, (a, b) in MOTIVATION.items():
        seen[i].update((a, b))
        cuts[i] = b
    if len(seen) != 116 or len(cuts) != 6:
        raise ValueError("unexpected prior review")
    return seen, cuts


def extract(binary, root, p):
    raw = corpus.source(root, p)
    with tempfile.TemporaryDirectory() as td:
        report = Path(td) / "out.json"
        cp = subprocess.run(
            [
                str(binary.resolve()),
                "check",
                "--profile",
                "technical",
                "--project-root",
                str(root.resolve()),
                "--no-gate",
                "--report",
                "json:" + str(report),
                str((root / p["path"]).resolve()),
            ],
            capture_output=True,
            timeout=100,
            check=False,
        )
        out = json.loads(report.read_bytes())
    if p["status"] != "ok":
        if not (
            p["path"].endswith("/faq.md")
            and out["status"] != "complete"
            and out["errors"]
        ):
            raise ValueError("exclusion changed")
        return raw, []
    if (
        cp.returncode
        or out["errors"]
        or out["status"] != "complete"
        or out["documents"][0]["source_hash"] != p["sha256"]
    ):
        raise ValueError("incomplete or changed page " + p["path"])

    def spans(scope):
        return [
            (s["unit_id"], s["span"]["start"], s["span"]["end"])
            for s in out["assessments"]
            if s["scope"] == scope and s["status"] == "available"
        ]

    if spans("sentence") != [(s["id"], s["a"], s["b"]) for s in p["sentences"]]:
        raise ValueError("sentence coordinates changed")
    return raw, spans("paragraph")


def sentences(raw, ss):
    if any(
        t["id"] != s["id"] + 1 or not raw[s["b"] : t["a"]].isspace()
        for s, t in itertools.pairwise(ss)
    ):
        return None
    if BOUNDARY.search(raw[ss[0]["a"] : ss[-1]["b"]]):
        return None
    result = []
    for s in ss:
        t = corpus.text(raw, s)
        if not corpus.tokens(t) or re.fullmatch(r"<[^>]*>", t) or t.count("|") >= 2:
            return None
        result.append(re.sub(r"!?\[([^\]]+)\]\([^)]*\)", r"\1", t))
    if result[-1].endswith(("?", ":")) or any(
        corpus.tokens(a) == corpus.tokens(result[-1]) for a in result[:-1]
    ):
        return None
    return result


def group(p, raw, spans, seen):
    ss = p.get("sentences", [])
    starts = [s["a"] for s in ss]
    for q, a, b in spans:
        left = bisect.bisect_left(starts, a)
        right = bisect.bisect_left(starts, b)
        seq = ss[left:right]
        rec = {"q": q, "a": a, "b": b, "ids": [s["id"] for s in seq]}
        reason = ""
        if len(seq) < 3:
            reason = "short"
        elif seq[0]["a"] != a or seq[-1]["b"] != b:
            reason = "alignment"
        elif seen.intersection(rec["ids"]):
            reason = "exposed"
        elif not sentences(raw, seq):
            reason = "structure"
        else:
            rec["old"] = ending(raw, *seq[-2:]) is not None
        rec["status"] = reason or "candidate"
        yield rec


def gather(binary, root):
    seen, _ = exposure()
    for p in archive():
        i = p["id"]
        raw, spans = extract(binary, root, p)
        part = p["split"]
        if p["status"] != "ok":
            part = "incomplete"
        elif part == "rank":
            part = "prior" if i in seen else "reserved"
        yield {
            "id": i,
            "part": part,
            "paragraphs": list(group(p, raw, spans, seen.get(i, set())))
            if part in BUDGET
            else [],
        }


def write(path, pages):
    data = b"".join(
        (json.dumps(p, sort_keys=True, separators=(",", ":")) + "\n").encode()
        for p in pages
    )
    with path.open("xb") as f:
        f.write(gzip.compress(data, mtime=0))


def read(path):
    with gzip.open(path) as f:
        return list(map(json.loads, f))


def key(r):
    return r["page"], r["q"]


def order(tag, r):
    return hashlib.sha256(f"{tag}/{r['page']}/{r['q']}".encode()).digest()


def candidates(pages):
    return [
        dict(r, page=p["id"], part=p["part"])
        for p in pages
        for r in p["paragraphs"]
        if r["status"] == "scored"
    ]


def lists(data):
    for part, budget in BUDGET.items():
        for method in METHODS:
            score = method if method != "short" else "adjacent"
            selected = {}
            for r in sorted(data, key=lambda x: (-x[score], *key(x))):
                if r["part"] == part and (method != "short" or r["old"]):
                    selected.setdefault(r["page"], r)
            yield (part, method), list(selected.values())[:budget]
    yield ("sample", "hash"), sorted(data, key=lambda r: order("sample1", r))[:30]


def blind(data):
    pooled = {key(r): r for _, ranking in lists(data) for r in ranking}
    return sorted(pooled.values(), key=lambda r: order("read1", r))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--binary", required=True, type=Path)
    cli.add_argument("--root", required=True, type=Path)
    cli.add_argument("--out", required=True, type=Path)
    args = cli.parse_args()
    write(args.out, gather(args.binary, args.root))
