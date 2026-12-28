"""Rescan complete documents with Unswell's technical profile."""

import argparse
import gzip
import json
import subprocess
import tempfile
from collections import defaultdict
from itertools import islice
from pathlib import Path

from material import inputs


def span(obj):
    s = obj["span"]
    return s["start"], s["end"]


def process(report, bodies):
    sentences = defaultdict(list)
    findings = defaultdict(list)
    for a in report["assessments"]:
        if a["scope"] == "sentence" and a["status"] == "available":
            sentences[a["path"]].append([a["unit_id"], *span(a), a["words"]])
    for f in report["findings"]:
        for s in [f["primary"], *f.get("related", [])]:
            findings[s["path"]].append([*span(s), f["rule_id"]])
    docs = {d["name"]: d for d in report["documents"]}
    if docs.keys() != bodies.keys():
        raise ValueError("missing documents")
    for path, (r, raw, original, seen) in bodies.items():
        d = docs[path]
        if d["source_hash"] != r["sha256"]:
            raise ValueError(r["url"])
        if not d["prose_words"]:
            yield dict(r, status="empty")
            continue
        ss = sentences[path]
        if original and (
            original["status"] != "ok"
            or ss
            != [
                [s[k] for k in ("id", "a", "b", "words")] for s in original["sentences"]
            ]
        ):
            raise ValueError("Ptah assessment changed")
        for _, a, b, _ in ss:
            if not 0 <= a < b <= len(raw):
                raise ValueError("outside source")
            raw[a:b].decode()
        yield dict(
            r,
            status="ok",
            words=d["prose_words"],
            ss=ss,
            old=sorted(seen),
            excluded=sorted(span(x) for x in d.get("excluded", [])),
            findings=sorted(findings[path]),
        )


def collect(binary, items):
    with tempfile.TemporaryDirectory() as td:
        base = Path(td)
        bodies = {}
        for i, item in enumerate(items):
            path = str(i) + (".mdx" if item[0]["url"].endswith(".mdx") else ".md")
            (base / path).write_bytes(item[1])
            bodies[path] = item
        output = base / "out.json"
        cp = subprocess.run(
            [
                str(binary.resolve()),
                "check",
                "--project-root",
                td,
                "--profile",
                "technical",
                "--no-gate",
                "--report",
                "json:" + str(output),
                *(str(base / p) for p in bodies),
            ],
            capture_output=True,
            timeout=180,
            check=False,
        )
        if not output.is_file():
            raise RuntimeError(cp.stderr.decode()[-500:])
        report = json.loads(output.read_bytes())
    if report["errors"]:
        if len(items) == 1:
            yield dict(items[0][0], status="incomplete")
        else:
            mid = len(items) // 2
            yield from collect(binary, items[:mid])
            yield from collect(binary, items[mid:])
    elif cp.returncode or report["status"] != "complete":
        raise RuntimeError(cp.stderr.decode()[-500:])
    else:
        yield from process(report, bodies)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("binary", "ptah", "cache", "out"):
        parser.add_argument("--" + name, required=True, type=Path)
    args = parser.parse_args()
    pages = inputs(args.ptah, args.cache)
    with gzip.open(args.out, "xt", encoding="utf-8") as f:
        while chunk := list(islice(pages, 16)):
            for p in collect(args.binary, chunk):
                print(json.dumps(p, separators=(",", ":")), file=f)


if __name__ == "__main__":
    main()
