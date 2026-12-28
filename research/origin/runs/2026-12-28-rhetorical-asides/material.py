"""Frozen partitions, sources and previous review locations."""

import csv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PREV = HERE.parent / "2026-12-28-paragraph-echoes"
CONTRAST = HERE.parent / "2026-12-28-contextual-contrasts"
sys.path[1:1] = [str(PREV), str(CONTRAST)]

import paragraphs
from experiment import draw
from followup import inputs as remaining_inputs
from followup import pick as prior_draw
from paragraphs import corpus
from sources import sources
from summarize import groups as task_groups

__all__ = [
    "CONTRAST",
    "HERE",
    "inputs",
    "paragraphs",
    "prior_draw",
    "remaining_inputs",
    "table",
    "task_groups",
]

AUDIT = {65, 123, 142, 151, 160}


def table(path):
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def partition():
    contrasts = paragraphs.read(CONTRAST / "pages.jsonl.gz")
    old = {r["sha256"] for r in draw(contrasts)}
    old.update(
        r["sha256"] for r in contrasts if any(m["focus"] for m in r.get("marks", []))
    )
    seen, cuts = paragraphs.exposure()
    edited = set(cuts) | {int(r["page"]) for r in table(PREV / "edits.tsv")}
    groups = {
        (p["id"], a["q"]): a["ids"]
        for p in paragraphs.read(PREV / "scored.gz")
        for a in p["paragraphs"]
    }
    for name in ("review.tsv", "audit.tsv"):
        for r in table(PREV / name):
            i = int(r["page"])
            seen.setdefault(i, set()).update(groups[i, int(r["paragraph"])])
    pages = paragraphs.archive()
    for p in pages:
        i = p["id"]
        if p["status"] != "ok":
            p["part"] = "incomplete"
        elif p["split"] != "rank" or i in edited or p["sha256"] in old:
            p["part"] = "dev"
        elif i in seen:
            p["part"] = "confirm"
        else:
            p["part"] = "audit"
    if {p["id"] for p in pages if p["part"] == "audit"} != AUDIT:
        raise ValueError("reserved pages changed")
    return pages, seen, old


def inputs(root, cache):
    pages, seen, old = partition()
    for p in pages:
        item = {k: p[k] for k in ("id", "url", "sha256", "part")}
        yield item, corpus.source(root, p), p, seen.get(p["id"], set())
    n = len(pages)
    for r, data in sources():
        if r["arm"] == "ptah":
            continue
        if data is None:
            data = (cache / r["sha256"]).read_bytes()
        if corpus.sha(data) != r["sha256"]:
            raise ValueError(r["url"])
        part = "task" if "model" in r else "external"
        if part == "external" and r["sha256"] in old:
            part = "prior"
        yield dict(r, part=part, id=n), data, None, set()
        n += 1
