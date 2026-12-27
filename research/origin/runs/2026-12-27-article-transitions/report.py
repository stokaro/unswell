"""Summarize public engine results without keeping article text."""
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import sys

NEW = {"transition-pair", "significance-frame"}
CHAT = {"reply-opening", "follow-up-offer"}


def summarize(rows):
    results = defaultdict(Counter)
    seen = set()
    for row in rows:
        key = (row["group"], row["id"])
        if key in seen:
            raise ValueError(f"duplicate page {key}")
        seen.add(key)
        group = row["group"]
        total = results[group, "all"]
        if row.get("incomplete"):
            total["incomplete"] += 1
            continue
        words = row["words"]
        band = "under 150" if words < 150 else "150-299" if words < 300 else "300+"
        counts = row["counts"]
        present = set(counts) - CHAT
        for counter in (total, results[group, band]):
            counter["pages"] += 1
            counter["truncated"] += int(row.get("truncated", False))
            counter["old"] += bool(present - NEW)
            counter["pairs"] += "transition-pair" in present
            counter["frames"] += "significance-frame" in present
            counter["new"] += bool(present & NEW)
            counter["added"] += bool(present & NEW) and not present - NEW
            counter["union"] += bool(present)
    return results


def table(rows):
    groups = summarize(rows)
    out = ["# Article comparison by page", "",
           "| Source | Words | Complete | Incomplete | Capped | Earlier | Pairs | Frames | New | Added | Union |",
           "| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for (group, band), counts in sorted(groups.items(), key=lambda item: (item[0][1] != "all", item[0])):
        fields = ["pages", "incomplete", "truncated", "old", "pairs", "frames", "new", "added", "union"]
        out.append("| " + " | ".join([group, band, *(str(counts[k]) for k in fields)]) + " |")
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    data = Path(sys.argv[1]).read_bytes()
    print(hashlib.sha256(data).hexdigest())
    print(table(map(json.loads, data.splitlines())), end="")
