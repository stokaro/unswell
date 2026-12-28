"""Reconstruct complete inputs from the two preceding studies."""

import csv
import sys
from pathlib import Path

__all__ = ["HERE", "holm", "inventory", "load", "sign_test", "sources"]

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "2026-12-28-documentation-constructions"))
try:
    from disclosures import collect
    from measure import controlled, sha
    from patterns import holm, sign_test
    from transfer import inventory, transfer_pairs
finally:
    sys.path.pop(0)


def ptah():
    with (HERE.parent / "2026-12-27-wording-highlights/pages.csv").open(
        encoding="utf-8", newline=""
    ) as f:
        for a in csv.DictReader(f):
            if a["id"].startswith("current/"):
                yield {
                    "url": a["source"],
                    "sha256": a["sha256"],
                    "repo": "stokaro/ptah",
                    "group": a["id"],
                    "arm": "ptah",
                }


def sources(development=False):
    for a in ptah():
        if ("/docs/site/src/content/docs/atlas/" in a["url"]) == development:
            yield a, None
    if development:
        for r in collect():
            yield (
                {
                    "url": r["url"],
                    "sha256": r["sha256"],
                    "repo": r["repo"],
                    "arm": "dev",
                    "group": r["path"],
                },
                None,
            )
        return
    for a, raw in controlled():
        yield (
            {
                "url": a["source"],
                "sha256": a["sha256"],
                "repo": a["repo"],
                "arm": a["arm"],
                "group": a["task"],
                "model": a["model"],
                "prompt": a["prompt"],
            },
            raw,
        )
    for b, a in transfer_pairs([r for project in inventory() for r in project["rows"]]):
        for row in (b, a):
            yield (
                {
                    "url": row["url"],
                    "sha256": row["sha256"],
                    "repo": row["repo"],
                    "group": a["url"],
                    "arm": row["label"] or "unmarked",
                },
                None,
            )


def load(cache, development=False):
    for item, raw in sources(development):
        if raw is None:
            raw = (cache / item["sha256"]).read_bytes()
        if sha(raw) != item["sha256"]:
            raise ValueError(item["url"])
        yield item, raw
