#!/usr/bin/env python3
"""Verify the frozen builtin rule study and recount its dispositions."""

from collections import Counter, defaultdict
import hashlib
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROFILES = ("technical", "strict")
LABELS = ("positive", "negative", "uncertain")
FROZEN = {
    "candidate-order.json": "98624c739237712896987233223a8497ffc0335dce48fe71961fd6c44a243430",
    "sources.json": "4724e7c6b466abc182eaa4e8aaba300c7c352eef19a27775502bd706738e6ce3",
    "reference.json": "ac2b1d1f904635a2192c5a9e2d01b51912a12a5ac8f74029efec32181f003eb9",
    "clean-blocks.json": "828acc3d4fb9a24ce3b3bb00c79c77bfde1db29e0677abef6211782f20ab4d27",
}


def read(name):
    data = (HERE / name).read_bytes()
    if name in FROZEN and hashlib.sha256(data).hexdigest() != FROZEN[name]:
        raise ValueError(f"{name}: prereview digest differs")
    return json.loads(data)


def index(rows, field):
    result = {row[field]: row for row in rows}
    if len(result) != len(rows):
        raise ValueError(f"duplicate {field}")
    return result


def precision(counts):
    hits = counts["positive"]
    total = hits + counts["negative"]
    result = {label: counts[label] for label in LABELS}
    if total == 0:
        return {**result, "percent": None, "wilson95": None}
    p = hits / total
    z = 1.959963984540054
    scale = 1 + z * z / total
    center = (p + z * z / (2 * total)) / scale
    radius = z * math.sqrt(p * (1 - p) / total + z * z / (4 * total * total)) / scale
    return {**result, "percent": round(100 * p, 2),
            "wilson95": [round(100 * (center - radius), 2), round(100 * (center + radius), 2)]}


def locations(finding):
    return (finding["primary"], *finding["related"])


def overlap(item, target):
    return item["start"] < target["end"] and item["end"] > target["start"]


def verify_dispositions(rules, measured, decisions):
    if set(decisions) != set(rules):
        raise ValueError("a disposition is required for every builtin rule under review")
    for rule, row in decisions.items():
        state = row["disposition"]
        if not row["reason"] or state not in ("stable", "experimental", "advisory", "configured-policy"):
            raise ValueError(f"{rule}: invalid disposition")
        if state != "stable":
            continue
        profile = row["profile"]
        data = measured[rule][profile]
        target = 98 if rules[rule][profile] == "forbid" else 85
        reports = data["combined"]
        accepted = reports["positive"]
        judged = accepted + reports["negative"]
        positive = data["reference"]["positive"]
        negative = data["reference"]["negative"] + data["clean_blocks"]["total"]
        if (rules[rule][profile] == "off" or positive < 15 or negative < 15
                or not judged or 100 * accepted < target * judged or data["recent_and_mature"]["positive"] == 0):
            raise ValueError(f"{rule}: stability claim lacks required confirmation evidence")


def recount(sources, runs, reviews, references, clean_blocks, inventory, decisions):
    pages = index(sources, "id")
    labels = index(reviews, "key")
    rules = index(inventory["rules"], "rule")
    if len(rules) != 37 or any(row["executable_examples"] != "pass" for row in rules.values()):
        raise ValueError("expected 37 builtin rules with passing executable examples")
    expected_runs = {(page, profile) for page in pages for profile in PROFILES}
    actual_runs = {(row["id"], row["profile"]) for row in runs}
    if actual_runs != expected_runs or len(actual_runs) != len(runs):
        raise ValueError("measurements do not cover the frozen sources and profiles exactly")
    if {item["key"] for row in runs for item in row["findings"]} != set(labels):
        raise ValueError("recorded findings and reviewed locations differ")
    for row in labels.values():
        if row["label"] not in LABELS or not row["reason"]:
            raise ValueError(f"{row['key']}: missing editorial judgment")

    by_page = defaultdict(list)
    counts = defaultdict(Counter)
    completed = set()
    for row in runs:
        page, profile = row["id"], row["profile"]
        if not row["complete"]:
            continue
        completed.add((page, profile))
        source = pages[page]
        cohort = source.get("cohort", "recent") if source["pool"] == "comparison" else "contextual"
        for finding in row["findings"]:
            rule = finding["rule"]
            if rules[rule][profile] == "off":
                raise ValueError(f"{rule}: finding under a disabled profile")
            label = labels[finding["key"]]["label"]
            counts[rule, profile, cohort][label] += 1
            by_page[rule, profile, page].extend(locations(finding))

    clean = index(clean_blocks, "id")
    comparisons = {source["id"] for source in sources if source["pool"] == "comparison"}
    if not set(clean).issubset(comparisons) or not all(row["reason"] for row in clean.values()):
        raise ValueError("clean blocks must have rationale and belong to comparison pages")
    reference = defaultdict(list)
    for row in references:
        if row["label"] not in LABELS or not row["reason"] or not 0 <= row["start"] < row["end"]:
            raise ValueError("invalid reference label or source span")
        if row["id"] not in pages or row["rule"] not in rules:
            raise ValueError("reference has no corresponding source and rule")
        reference[row["rule"]].append(row)

    measured = {}
    for rule in rules:
        measured[rule] = {}
        for profile in PROFILES:
            recent, mature, contextual = (counts[rule, profile, cohort]
                                          for cohort in ("recent", "mature", "contextual"))
            blocks = [row for page, row in clean.items() if row["label"] == "clean" and (page, profile) in completed]
            applicable = rules[rule][profile] != "off"
            refs = [row for row in reference[rule] if (row["id"], profile) in completed]
            reference_counts = Counter(row["label"] for row in refs)
            localized = Counter(row["label"] for row in refs
                                if any(overlap(loc, row) for loc in by_page[rule, profile, row["id"]]))
            touched = sum(any(loc["first_line"] <= row["lines"][1] and loc["last_line"] >= row["lines"][0]
                              for loc in by_page[rule, profile, row["id"]]) for row in blocks)
            measured[rule][profile] = {
                "recent": precision(recent), "mature": precision(mature), "contextual": precision(contextual),
                "recent_and_mature": precision(recent + mature), "combined": precision(recent + mature + contextual),
                "clean_blocks": {"touched": touched, "total": len(blocks) if applicable else 0},
                "reference": {**{label: reference_counts[label] for label in LABELS},
                              "positive_localized": localized["positive"], "negative_touched": localized["negative"]},
            }
    verify_dispositions(rules, measured, index(decisions, "rule"))
    return {
        "sources": dict(Counter(source["pool"] for source in sources)),
        "complete_measurements": len(completed), "incomplete_measurements": len(runs) - len(completed),
        "distinct_findings": len(labels), "rules": measured,
    }


def main():
    read("candidate-order.json")
    data = [read(name) for name in ("sources.json", "findings.json", "finding-review.json", "reference.json",
                                   "clean-blocks.json", "inventory.json", "decisions.json")]
    summary = recount(*data)
    if summary != read("summary.json"):
        raise ValueError("summary differs from the frozen source, finding, and judgment records")
    print(f"Verified {len(summary['rules'])} rule dispositions and {summary['complete_measurements']} profile measurements")


if __name__ == "__main__":
    main()
