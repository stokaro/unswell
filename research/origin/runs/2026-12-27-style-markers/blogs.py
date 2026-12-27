"""Refetch historical engineering articles by their frozen coordinates."""
from concurrent.futures import ThreadPoolExecutor
import gzip
import json
from pathlib import Path
import sys
import urllib.parse
import urllib.request

ROOT = Path(__file__).resolve().parents[4]


def retrieve(item):
    path = dest / item["id"]
    if path.exists():
        return
    url = "https://raw.githubusercontent.com/{}/{}/{}".format(
        item["repository"], item["commit"], urllib.parse.quote(item["path"]))
    try:
        with urllib.request.urlopen(url, timeout=30) as reply:
            path.write_bytes(reply.read())
    except OSError as err:
        print(item["id"], err)


if __name__ == "__main__":
    dest = Path(sys.argv[1]) / "blogs"
    dest.mkdir(exist_ok=True)
    records = ROOT / "research/reviews/2026-11-15-style-guide-text/data/pages.jsonl.gz"
    with gzip.open(records) as data, ThreadPoolExecutor(5) as pool:
        list(pool.map(retrieve, (r for r in map(json.loads, data) if r["set"] == "human-blog")))
