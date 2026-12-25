#!/usr/bin/env python3
"""Build the document manifest: every page of every set with its role and labels.

usage: manifest.py <unswell clone> <work dir> <out jsonl>

A row names a prepared page by its cache key and says which set it belongs to,
whether it is training or test material, and what is known about it. No text.
"""
import gzip, hashlib, json, sys
from pathlib import Path

REPO, WORK, OUT = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
R = REPO / "research"
HR = R / "reviews/2026-11-12-human-reference/data"
SG = R / "reviews/2026-11-15-style-guide-text/data"


def key(repo, ref, path):
    return hashlib.sha256(f"{repo}|{ref}|{path}".encode()).hexdigest()[:24]


def rows(path):
    with gzip.open(path, "rt") as handle:
        return [json.loads(line) for line in handle]


def bucket(k):
    """The fitting/measured rule of the style-guide record: fitting when below one half."""
    return "fitting" if int(hashlib.sha256(("split:" + k).encode()).hexdigest()[:8], 16) / 0xFFFFFFFF < 0.5 else "measured"


out = []
page_index = rows(HR / "page-index.jsonl.gz")
heldout = {r["id"] for r in page_index if r["group"] in ("reserve", "web") and r["outside_main"]}
main = {r["id"] for r in page_index if r["group"] == "main"}
test_part = set()
test_repos = {r["repository"].lower() for r in page_index if r["group"] in ("human", "main") or r["id"] in heldout}
# De-slop pairs, development and test parts.
seen_pairs = set()
for r in rows(HR / "deslop-pairs.jsonl.gz"):
    seen_pairs.add(r["id"])
    role = "train" if r["part"] == "development" else "test"
    if role == "test":
        test_part.add(r["repository"].lower())
    for side, ref in (("before", r["commit"] + "~1"), ("after", r["commit"])):
        out.append({"doc": f"deslop:{r['id']}:{side}", "key": key(r["repository"], ref, r["path"]), "dir": "cache",
                    "set": "deslop", "role": role, "pair": r["id"], "side": side, "repository": r["repository"],
                    "english": r["english"], "web_edit": r["web_edit"], "main": r["id"] in main})
# Pairs of the page index that are not in the pairs file: the reserve and the web-flow layer.
for r in page_index:
    if r["group"] == "human":
        out.append({"doc": f"readme:{r['id']}", "key": key(r["repository"], r["commit"], r["path"]), "dir": "cache",
                    "set": "readme", "role": "test", "repository": r["repository"], "record_index": r["index"]})
        continue
    if r["id"] in seen_pairs:
        continue
    ref = r["commit"] + ("~1" if r["side"] == "before" else "")
    out.append({"doc": f"deslop:{r['id']}:{r['side']}", "key": key(r["repository"], ref, r["path"]), "dir": "cache",
                "set": "deslop", "role": "test" if r["id"] in heldout else "extra", "pair": r["id"], "side": r["side"],
                "repository": r["repository"],
                "english": True, "web_edit": r["group"] == "web", "group": r["group"], "heldout": r["id"] in heldout,
                "record_index": r["index"]})
for row in out:
    if row["set"] == "deslop" and "heldout" not in row:
        row["heldout"] = row["pair"] in heldout
have = {row["doc"] for row in out}
# Fix-run pages: the page before a de-slop commit, from later searches. Training material.
for name in ("fix-fresh", "fix-third", "fix-fourth"):
    for r in rows(HR / f"{name}.jsonl.gz"):
        out.append({"doc": f"fix:{r['page']}", "key": key(r["repository"], r["commit"] + "~1", r["path"]), "dir": "cache",
                    "set": "fixrun", "role": "train", "side": "before", "repository": r["repository"], "run": name,
                    "record_index": r["index"]})
# Historical technical documents: one frame for training, one for calibration and control.
for r in json.load(open(R / "origin/runs/2026-11-10-editlens-historical-controls/frame.json"))["selected"]:
    out.append({"doc": f"hist:{r['source_id'][:16]}", "key": key(r["repository"], r["commit"], r["path"]), "dir": "cache",
                "set": "hist", "role": "train", "repository": r["repository"]})
for r in json.load(open(R / "origin/runs/2026-11-10-editlens-new-controls/frame.json"))["selected"]:
    out.append({"doc": f"new:{r['source_id'][:16]}", "key": key(r["repository"], r["commit"], r["path"]), "dir": "cache",
                "set": "newcontrol", "role": "calibration" if r["arm"] == "calibration" else "test", "repository": r["repository"]})
for r in rows(SG / "pages.jsonl.gz"):
    if r.get("repository"):
        out.append({"doc": f"blog:{r['id']}", "key": key(r["repository"], r["commit"], r["path"]), "dir": "cache",
                    "set": "blog", "role": "test" if r["half"] == "measured" else "fitting", "repository": r["repository"],
                    "path": r["path"], "record_index": r["index"], "record_rhythm": r["rhythm"]})
for r in rows(SG / "control.jsonl.gz"):
    out.append({"doc": f"sg:{r['id']}", "key": key(r["repo"], r["commit"], r["path"]), "dir": "cache", "set": "styleguide",
                "role": "test", "repository": r["repo"], "path": r["path"], "kind": r["kind"], "paragraphs": r["paragraphs"],
                "record_index": r["index"], "record_rhythm": r["rhythm"]})
lp_repos = set()
for line in open(WORK / "../lp/manifest.jsonl"):
    m = json.loads(line)
    if m.get("repository"):
        lp_repos.add(m["repository"].lower())
    extra = {("doc_role" if k == "role" else k): v for k, v in m.items() if k != "key"}
    out.append({"doc": f"lp:{m['key']}", "key": m["key"], "dir": "lp", "set": "longprose", "role": "test", **extra})
mirror_rows = []
for name, folder in (("mirror", "mirror"), ("short", "runs-short")):
    path = WORK / ".." / folder / "manifest.jsonl"
    for line in open(path) if path.exists() else []:
        m = json.loads(line)
        mirror_rows.append({"doc": f"{name}:{m['key']}", "dir": folder, "set": name, "role": m.pop("role", "train"), **m})
blocked = test_repos | test_part | lp_repos | {row["repository"].lower() for row in out if row["set"] in ("newcontrol", "blog", "styleguide")}
for line in open(WORK / "../pypi/manifest.jsonl"):
    m = json.loads(line)
    repo = (m.get("repository") or "").lower()
    out.append({"doc": f"pypi:{m['name']}", "key": m["sha256"][:24], "dir": "pypi", "set": "pypi",
                "role": "skip" if repo in blocked else "train", "repository": m.get("repository") or f"pypi/{m['name']}",
                "last_upload": m["last_upload"][:10]})
out += mirror_rows
# A training page of a repository that any test set holds leaves training.
dropped = 0
for row in out:
    if row["role"] == "train" and row["repository"].lower() in blocked:
        row["role"] = "skip"
        dropped += 1
OUT.write_text("".join(json.dumps(row) + "\n" for row in out))
import collections
print(len(out), "rows;", dropped, "training rows dropped for a shared repository")
for k, v in sorted(collections.Counter((r["set"], r["role"], r.get("side", "")) for r in out).items()):
    print(" ", k, v)
