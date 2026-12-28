"""Rebuild full-page technical findings, aligned paragraphs and previous exposure."""

import argparse
import bisect
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
OLD = HERE.parent / "2026-12-28-rhetorical-asides"
sys.path.insert(1, str(OLD))
import itertools

from material import paragraphs, partition, table
from paragraphs import corpus


def inventory():
    pages, seen, _ = partition()
    reviewed = set()
    for r in table(OLD / "review.tsv"):
        i = int(r["page"])
        if i < len(pages):
            seen.setdefault(i, set()).add(int(r["sentence"]))
            reviewed.add(i)
    for p in pages:
        if p["part"] == "confirm":
            p["part"] = "previous" if p["id"] in reviewed else "confirm"
        elif p["part"] == "audit":
            p["part"] = "dev"
        yield p, seen.get(p["id"], set())


def inspect(binary, root, p, seen):
    raw = corpus.source(root, p)
    with tempfile.TemporaryDirectory() as td:
        target = Path(td) / "report.json"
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
                "json:" + str(target),
                str((root / p["path"]).resolve()),
            ],
            capture_output=True,
            timeout=120,
            check=False,
        )
        if not target.is_file():
            raise RuntimeError(cp.stderr.decode()[-500:])
        out = json.loads(target.read_bytes())
    result = {"id": p["id"], "part": p["part"], "groups": [], "findings": []}
    if p["status"] != "ok":
        if not (
            p["path"].endswith("/faq.md")
            and out["errors"]
            and out["status"] != "complete"
        ):
            raise ValueError("FAQ exclusion changed")
        return result
    (doc,) = out["documents"]
    if (
        cp.returncode
        or out["errors"]
        or out["status"] != "complete"
        or doc["source_hash"] != p["sha256"]
    ):
        raise ValueError(p["path"])

    def spans(scope):
        return [
            (s["unit_id"], s["span"]["start"], s["span"]["end"])
            for s in out["assessments"]
            if s["scope"] == scope and s["status"] == "available"
        ]

    if spans("sentence") != [(s["id"], s["a"], s["b"]) for s in p["sentences"]]:
        raise ValueError("sentence coordinates changed")
    result["findings"] = sorted(
        [s["span"]["start"], s["span"]["end"], f["rule_id"]]
        for f in out["findings"]
        for s in [f["primary"], *f.get("related", [])]
    )
    result["groups"] = list(groups(raw, p["sentences"], spans("paragraph"), seen))
    return result


def eligible(raw, ss):
    if not 2 <= len(ss) <= 8:
        return "size"
    if any(
        t["id"] != s["id"] + 1 or not raw[s["b"] : t["a"]].isspace()
        for s, t in itertools.pairwise(ss)
    ):
        return "gap"
    a, b = ss[0]["a"], ss[-1]["b"]
    text = raw[a:b]
    if (
        paragraphs.BOUNDARY.search(text)
        or b"|" in text
        or b"\n\n" in text
        or re.search(rb"<[/!A-Za-z]|!\[|\]\(", text)
        or raw[raw.rfind(b"\n", 0, a) + 1 : a].strip()
        or raw[b:].split(b"\n", 1)[0].strip()
    ):
        return "markup"
    if any(not raw[s["a"] : s["b"]].endswith((b".", b"!", b"?")) for s in ss):
        return "fragment"
    if any(not 2 <= s["words"] <= 60 for s in ss) or sum(s["words"] for s in ss) > 145:
        return "words"
    return "ready"


def groups(raw, ss, spans, seen):
    starts = [s["a"] for s in ss]
    for q, a, b in spans:
        seq = ss[bisect.bisect_left(starts, a) : bisect.bisect_left(starts, b)]
        if len(seq) < 2:
            continue
        ids = [s["id"] for s in seq]
        if seq[0]["a"] != a or seq[-1]["b"] != b:
            status = "alignment"
        elif seen.intersection(ids):
            status = "exposed"
        else:
            status = eligible(raw, seq)
        yield {"q": q, "ids": ids, "status": status}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("root", "binary", "out"):
        parser.add_argument("--" + name, required=True, type=Path)
    args = parser.parse_args()
    pages = [inspect(args.binary, args.root, p, seen) for p, seen in inventory()]
    paragraphs.write(args.out, pages)


if __name__ == "__main__":
    main()
