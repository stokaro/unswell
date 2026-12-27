"""Summarize public engine results without keeping article text."""
from collections import Counter, defaultdict
import gzip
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


def check_prior(rows, earlier):
    """Match the exact earlier pages and counts, allowing only the two new kinds."""
    prior = {(r["group"], r["id"]): r for r in earlier if r["set"] in ("articles-dev", "articles-test")}
    for row in rows:
        old = prior.pop((row["group"], row["id"]), None)
        if old is None:
            raise ValueError("unexpected page")
        existing = dict(row)
        if "counts" in existing:
            existing["counts"] = {k: v for k, v in existing["counts"].items() if k not in NEW}
        if existing != {k: v for k, v in old.items() if k != "set"}:
            raise ValueError("source, coverage or prior matches changed")
    if prior:
        raise ValueError("missing pages")


def paired(rows):
    by_group = defaultdict(dict)
    for row in rows:
        if row["group"].startswith(("owt ", "xsum ")) and "counts" in row:
            by_group[row["group"]][row["id"]] = bool(NEW.intersection(row["counts"]))
    output = ["## Changes on the same source", "",
              "| Rewrite | Pairs | Gained | Lost | Both | Neither |",
              "| --- | ---: | ---: | ---: | ---: | ---: |"]
    for group, variants in sorted(by_group.items()):
        domain, model = group.split()
        if model == "human":
            continue
        reference = by_group[domain + " human"]
        if variants.keys() != reference.keys() or len(reference) != 600:
            raise ValueError("incomplete article pairs")
        counts = Counter((reference[key], marked) for key, marked in variants.items())
        data = [group, len(variants), counts[False, True], counts[True, False], counts[True, True], counts[False, False]]
        output.append("| " + " | ".join(map(str, data)) + " |")
    return "\n".join(output) + "\n"


def report(data):
    rows = list(map(json.loads, data.splitlines()))
    here = Path(__file__).resolve().parent
    with gzip.open(here.parent / "2026-12-27-style-markers" / "measurements.jsonl.gz") as prior:
        check_prior(rows, map(json.loads, prior))
    return table(rows) + "\n" + paired(rows)


if __name__ == "__main__":
    root = Path(__file__).resolve().parent
    if len(sys.argv) == 2:
        print(report(Path(sys.argv[1]).read_bytes()), end="")
    else:
        with gzip.open(root / "measurements.jsonl.gz") as record:
            data = record.read(4 << 20)
        if hashlib.sha256(data).hexdigest() != "eb0780584fca9a6a566722f25153f75411633f1d07c7ad36d6370b945396d74f":
            raise ValueError("measurement record changed")
        if report(data) != (root / "RESULTS.md").read_text():
            raise ValueError("article counts changed")
