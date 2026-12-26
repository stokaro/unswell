#!/usr/bin/env python3
"""List the pages of the record with their coordinates, and put the files of this repository into the cache.

usage: pages.py <jobs jsonl> <cache dir>

The coordinates come from the record of November 12, 2026. fetch_raw.py of the
record of December 25, 2026 then fetches the jobs into the same cache.
"""
import gzip, hashlib, json, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
DATA = ROOT / "research/reviews/2026-11-12-human-reference/data"
BASE = "a2d5ae676120787e896cdf6da1d15de1feae16a7"
# A report with every rule on is large, so the bigger files of this repository are left out.
MAX_BYTES = 40_000
FORMATS = {".md", ".mdx", ".txt", ".go", ".js", ".mjs", ".ts", ".tsx", ".py", ".rs", ".java", ".c", ".cpp", ".cs", ".yaml", ".yml", ".sh", ".fish", ".ps1"}


def rows(name):
    with gzip.open(DATA / f"{name}.jsonl.gz", "rt", encoding="utf-8") as handle:
        return [json.loads(line) for line in handle]


def jobs():
    for row in rows("page-index"):
        if row["group"] == "human":
            yield {"set": "readme", "part": "human", "side": "page", "id": row["id"], "repository": row["repository"], "ref": row["commit"], "path": row["path"]}
    for row in rows("sentences"):
        if row["set"] == "prs":
            yield {"set": "documentation", "part": {"dev": "development"}.get(row["split"], row["split"]), "side": "page", "id": row["id"],
                   "repository": row["repository"], "ref": row["base"], "path": row["path"], "sha256": row["text_sha256"]}
    for name, kind in (("deslop-pairs", "cleanup"), ("manual-pairs", "web-edit")):
        for row in rows(name):
            for side, ref in (("before", row["commit"] + "~1"), ("after", row["commit"])):
                job = {"set": kind, "part": row.get("part", "all"), "side": side, "id": row["id"], "repository": row["repository"], "ref": ref, "path": row["path"]}
                yield job | ({"english": row["english"]} if "english" in row else {})


def own_files(cache):
    listed = subprocess.run(["git", "-C", str(ROOT), "ls-tree", "-r", "-l", BASE], capture_output=True, text=True, check=True).stdout
    for line in listed.splitlines():
        (mode, kind, blob, size), path = line.split("\t")[0].split(), line.split("\t")[1]
        if kind != "blob" or mode == "120000" or Path(path).suffix.lower() not in FORMATS or not 0 < int(size) <= MAX_BYTES:
            continue
        job = {"set": "repository", "part": "tracked", "side": "page", "id": hashlib.sha256(path.encode()).hexdigest()[:16], "repository": "stokaro/unswell", "ref": BASE, "path": path}
        name = hashlib.sha256(f"{job['repository']}|{job['ref']}|{path}".encode()).hexdigest()[:24]
        (cache / f"{name}.txt").write_bytes(subprocess.run(["git", "-C", str(ROOT), "cat-file", "blob", blob], capture_output=True, check=True).stdout)
        yield job


with open(sys.argv[1], "w") as out:
    cache = Path(sys.argv[2]); cache.mkdir(parents=True, exist_ok=True)
    for job in [*jobs(), *own_files(cache)]:
        out.write(json.dumps(job) + "\n")
