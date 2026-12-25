#!/usr/bin/env python3
"""Recount the record of the wording network.

usage: verify.py [--write]

The data hold the three readings of each page and no text. This program recounts results.json and RESULTS.md from
them, reads the bars, and checks the digests of the weights and of the data. With --write it writes the results.
"""
import gzip
import hashlib
import json
import math
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
HUMAN = {"human-fresh": "README texts from PyPI, new", "human-readme": "README files", "human-documents": "historical documents",
         "human-style-guide": "pages under a style guide", "human-blog": "blog posts"}
HIGH, ELEVATED = 70, 40


def load(root=ROOT):
    with gzip.open(root / "data" / "pages.jsonl.gz", "rt") as handle:
        rows = [json.loads(line) for line in handle]
    for row in rows:
        for name in ("marks", "rhythm", "wording"):
            if not isinstance(row.get(name), int) or not 0 <= row[name] <= 100:
                raise ValueError(f"a row has no valid {name}: {row}")
        if row["words"] < 150:
            raise ValueError(f"a row is too short for an index: {row}")
        row["two"] = max(row["marks"], row["rhythm"])
        row["index"] = max(row["two"], row["wording"])
    return rows


def auc(high, low):
    """The chance that a value of the first list is above one of the second; a tie counts one half."""
    return sum((a > b) + (a == b) / 2 for a in high for b in low) / (len(high) * len(low))


def wilson(count, total):
    z, share = 1.959964, count / total
    center, spread = share + z * z / (2 * total), z * math.sqrt(share * (1 - share) / total + z * z / (4 * total * total))
    return [round((center - spread) / (1 + z * z / total), 3), round((center + spread) / (1 + z * z / total), 3)]


def pairs(rows, name, variant, writer=None):
    human = {row["source"]: row for row in rows if row["set"] == name and row["side"] == "human"}
    return [(row, human[row["source"]]) for row in rows if row["set"] == name and row["side"] == "model" and row["variant"] == variant
            and writer in (None, row["writer"]) and row["source"] in human]


def matched(group):
    model, human = [a for a, _ in group], [b for _, b in group]
    value = lambda key: auc([row[key] for row in model], [row[key] for row in human])
    by_source, draws, generator = {}, [], random.Random(17)
    for a, b in group:
        by_source.setdefault(b["source"], []).append((a, b))
    names = sorted(by_source)
    for _ in range(400):
        drawn = [pair for name in generator.choices(names, k=len(names)) for pair in by_source[name]]
        score = lambda key: auc([a[key] for a, _ in drawn], [b[key] for _, b in drawn])
        draws.append(score("wording") - score("two"))
    draws.sort()
    return {"pages": len(model), "sources": len(names), "auc_two_readings": round(value("two"), 3), "auc_wording": round(value("wording"), 3),
            "difference_95": [round(draws[9], 3), round(draws[389], 3)],
            "high_two_readings": sum(row["two"] >= HIGH for row in model), "high_index": sum(row["index"] >= HIGH for row in model),
            "above_low_two_readings": sum(row["two"] >= ELEVATED for row in model), "above_low_index": sum(row["index"] >= ELEVATED for row in model)}


def count(rows):
    result = {"matched": {}, "human": {}, "cleanup": {}}
    for variant in ("plain", "guided"):
        result["matched"][f"blog, {variant}"] = matched(pairs(rows, "blog-pair", variant))
    for writer in sorted({row["writer"] for row in rows if row["set"] == "document-pair" and row["side"] == "model"}):
        for variant in ("generate", "polish"):
            result["matched"][f"document, {variant}, {writer}"] = matched(pairs(rows, "document-pair", variant, writer))
    for name in HUMAN:
        group = [row for row in rows if row["set"] == name]
        high = sum(row["index"] >= HIGH for row in group)
        result["human"][name] = {"pages": len(group), "high_two_readings": sum(row["two"] >= HIGH for row in group), "high_index": high,
                                 "share": round(high / len(group), 3), "share_95": wilson(high, len(group)),
                                 "above_low_two_readings": sum(row["two"] >= ELEVATED for row in group),
                                 "above_low_index": sum(row["index"] >= ELEVATED for row in group)}
    sides = {}
    for row in rows:
        if row["set"] == "cleanup":
            sides.setdefault(row["pair"], {})[row["side"]] = row
    readme = [row for row in rows if row["set"] == "human-readme"]
    for key in ("two", "index"):
        whole = [side for side in sides.values() if len(side) == 2]
        lower = sum(side["after"][key] < side["before"][key] for side in whole)
        higher = sum(side["after"][key] > side["before"][key] for side in whole)
        result["cleanup"][key] = {"pairs": len(whole), "lower": lower, "higher": higher, "share": round(lower / (lower + higher), 3),
                                  "auc": round(auc([side["before"][key] for side in whole], [row[key] for row in readme]), 3)}
    posts = [row for row in rows if row["set"] in ("human-fresh", "human-blog", "human-style-guide")]
    result["caught_at_5_percent"] = {}
    for key in ("two", "wording"):
        bound = sorted(row[key] for row in posts)[math.ceil(0.95 * (len(posts) - 1))]
        result["caught_at_5_percent"][key] = {variant: round(sum(a[key] > bound for a, _ in pairs(rows, "blog-pair", variant))
                                                             / len(pairs(rows, "blog-pair", variant)), 2) for variant in ("plain", "guided")}
    generated = [value for name, value in result["matched"].items() if name.startswith("document, generate")]
    result["bars"] = {
        "1. blog posts": all(result["matched"][f"blog, {v}"]["auc_wording"] >= 0.90 and result["matched"][f"blog, {v}"]["difference_95"][0] > 0
                             for v in ("plain", "guided")),
        "2. documents of each writer": len(generated) == 3 and all(value["auc_wording"] >= 0.85 for value in generated),
        "3. cleanup pairs": result["cleanup"]["index"]["share"] >= 0.70 and result["cleanup"]["index"]["auc"] >= 0.867,
        "4. new human pages, amended": result["human"]["human-fresh"]["share"] <= 0.05,
    }
    return result


def render(result):
    lines = ["# Results", "", "Generated by `verify.py --write` from the data of this record.", "",
             "Two readings are the marks and the rhythm, which the index had before. The index adds the wording.", "",
             "## Pages that a model wrote or edited, against the human page with the same content", "",
             "| Pages | Number | AUC, two readings | AUC, wording | 95% interval of the difference | `high` before | `high` now |",
             "| --- | ---: | ---: | ---: | --- | ---: | ---: |"]
    for name, row in result["matched"].items():
        lines.append(f"| {name} | {row['pages']} | {row['auc_two_readings']:.3f} | {row['auc_wording']:.3f} | {row['difference_95'][0]:.3f} to "
                     f"{row['difference_95'][1]:.3f} | {row['high_two_readings']} | {row['high_index']} |")
    lines += ["", "## Pages that people wrote before November 2022", "",
              "| Pages | Number | `high` before | `high` now | Share now | 95% interval |", "| --- | ---: | ---: | ---: | ---: | --- |"]
    for name, row in result["human"].items():
        lines.append(f"| {HUMAN[name]} | {row['pages']} | {row['high_two_readings']} | {row['high_index']} | {row['share']:.1%} | "
                     f"{row['share_95'][0]:.1%} to {row['share_95'][1]:.1%} |")
    lines += ["", "## Pages before and after a cleanup commit", "",
              "| Reading | Pairs | Lower after | Higher after | Share of those that differ | AUC against the README files |",
              "| --- | ---: | ---: | ---: | ---: | ---: |"]
    for key, name in (("two", "two readings"), ("index", "index with the wording")):
        row = result["cleanup"][key]
        lines.append(f"| {name} | {row['pairs']} | {row['lower']} | {row['higher']} | {row['share']:.1%} | {row['auc']:.3f} |")
    caught = result["caught_at_5_percent"]
    lines += ["", "## Pages of a model found when 5% of the human pages are", "",
              "| Reading | Without a style guide | Under a style guide |", "| --- | ---: | ---: |",
              f"| two readings | {caught['two']['plain']:.0%} | {caught['two']['guided']:.0%} |",
              f"| wording | {caught['wording']['plain']:.0%} | {caught['wording']['guided']:.0%} |",
              "", "## Bars", "", "| Bar | Holds |", "| --- | --- |"]
    lines += [f"| {name} | {'yes' if holds else 'no'} |" for name, holds in result["bars"].items()]
    return "\n".join(lines) + "\n"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check(root=ROOT):
    """Return what differs between the record and its data."""
    problems, model = [], json.loads((root / "model.json").read_text())
    for name, wanted in (("weights.bin", model["weights_sha256"]), ("vocabulary.txt", model["vocabulary_sha256"]),
                         ("data/pages.jsonl.gz", (root / "data.sha256").read_text().strip())):
        if digest(root / name) != wanted:
            problems.append(f"{name} has another digest")
    result = count(load(root))
    if json.loads((root / "results.json").read_text()) != result:
        problems.append("results.json differs from the data")
    if (root / "RESULTS.md").read_text() != render(result):
        problems.append("RESULTS.md differs from the data")
    if not all(result["bars"].values()):
        problems.append("a bar does not hold")
    return problems


def main():
    if sys.argv[1:] == ["--write"]:
        result = count(load())
        (ROOT / "results.json").write_text(json.dumps(result, indent=1) + "\n")
        (ROOT / "RESULTS.md").write_text(render(result))
        (ROOT / "data.sha256").write_text(digest(ROOT / "data" / "pages.jsonl.gz") + "\n")
    problems = check()
    for problem in problems:
        print(problem, file=sys.stderr)
    print("wording network: the record is what its data give" if not problems else "wording network: the record is damaged")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
