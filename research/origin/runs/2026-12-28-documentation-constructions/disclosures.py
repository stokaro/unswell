"""Exploratory comparison within 2026 documentation sections."""

import gzip
import json
import re
from collections import Counter, defaultdict
from datetime import datetime
from math import log
from statistics import mean

from measure import ROOT, score, sha
from patterns import rate, sign_test


def fields(data):
    text = data.decode("utf-8-sig").replace("\r\n", "\n")
    header = re.match(r"\A---[ \t]*\n(.*?)\n---[ \t]*(?:\n|$)", text, re.S)
    if not header:
        return None, None

    def value(key):
        hit = re.search(
            "^" + re.escape(key) + r":[ \t]*([^\n]*)", header[1], re.M | re.I
        )
        if not hit:
            return None
        return hit[1].split("#")[0].strip().strip("\"'").lower()

    date = value("ms.date")
    label = value("ai-usage")
    if date:
        for fmt in ("%m/%d/%Y", "%Y-%m-%d"):
            try:
                return datetime.strptime(date, fmt).date().isoformat(), label
            except ValueError:
                continue
    return None, label


def section(a):
    return a["repo"], a["path"].split("/")[1]


def matched(rows, limit=1.25, group_by=None):
    if group_by is None:

        def group_by(page):
            return section(page), page["genre"]

    pools = defaultdict(list)
    for r in rows:
        if r["label"] is None:
            pools[group_by(r)].append(r)
    for a in sorted(
        (p for p in rows if p["label"]), key=lambda p: (-p["counts"]["words"], p["url"])
    ):
        group = pools[group_by(a)]

        def ratio(b):
            x, y = a["counts"]["words"], b["counts"]["words"]
            return max(x, y) / min(x, y)

        opts = [b for b in group if ratio(b) <= limit]
        if opts:
            winner = min(
                opts,
                key=lambda b: (
                    abs(log(a["counts"]["words"] / b["counts"]["words"])),
                    b["url"],
                ),
            )
            group.remove(winner)
            yield winner, a


def collect():
    with gzip.open(ROOT / "disclosures.jsonl.gz", "rt", encoding="utf-8") as f:
        return [json.loads(line) for line in f]


def verify_cache(cache):
    # Both samples use the same metadata rules.
    with gzip.open(ROOT / "transfer.jsonl.gz", "rt", encoding="utf-8") as f:
        panel = [r for line in f for r in json.loads(line)["rows"]]
    for row in collect() + panel:
        data = (cache / row["sha256"]).read_bytes()
        if sha(data) != row["sha256"] or fields(data) != (row["date"], row["label"]):
            raise ValueError(row["url"])
        counts = score(data)
        expected = row.get("counts") or {k: row[k] for k in ("words", "rather")}
        if any(counts[k] != v for k, v in expected.items()):
            raise ValueError(row["url"])


def compare(pairs, key="rather"):
    by_section = defaultdict(list)
    for b, a in pairs:
        by_section[section(a)].append(rate(a["counts"], key) - rate(b["counts"], key))
    return (
        len(pairs),
        sum(b["counts"][key] > 0 for b, a in pairs),
        sum(a["counts"][key] > 0 for b, a in pairs),
        sign_test([d for group in by_section.values() for d in group]),
        sign_test([mean(group) for group in by_section.values()]),
    )


def results():
    rows = collect()
    groups = list(matched(rows))
    print("Eligible", Counter(a["label"] for a in rows))
    print("Matched by repository", Counter(a["repo"] for b, a in groups))
    print(
        "Each row reports pairs, unmarked hits, disclosed hits, signs by page and by section."
    )
    print("Full", compare(groups))
    print("Tighter", compare(list(matched(rows, 1.10))))
    print(
        "Outside compatibility",
        compare([(b, a) for b, a in groups if a["genre"] != "compatibility"]),
    )
    for label in ["ai-assisted", "ai-generated"]:
        print(label, compare([(b, a) for b, a in groups if a["label"] == label]))
    print("Template", compare(groups, "template"))


if __name__ == "__main__":
    results()
