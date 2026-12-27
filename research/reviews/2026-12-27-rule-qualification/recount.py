#!/usr/bin/env python3
"""Check the frozen editorial record and re-run it with an optional local CLI."""

import argparse
import collections
import hashlib
import json
import math
from pathlib import Path
import subprocess

HERE = Path(__file__).resolve().parent
RULE = "format.em-dash-frequency"
REVISION = "8ad731ff45cb0f2a06c5e92df7e3a9e387a13637"
SOURCE_DIGEST = "86ff81e7845dda07718933cec6c9b6e58e12c926153b073ea00d6b779cad5db2"
REVIEW_DIGEST = "44512aa5f149ed28160b55d7a9da2376280931e1982aa1df5ad03fbf398f1e78"


def read(name, digest=None):
    data = (HERE / name).read_bytes()
    if digest and hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f"{name}: frozen digest differs")
    return json.loads(data)


def ratio(hits, total):
    """Return descriptive Wilson intervals for the observed denominator."""
    if not total:
        return {"hits": hits, "total": total, "percent": None, "wilson95": None}
    p = hits / total
    z = 1.959963984540054
    scale = 1 + z * z / total
    center = (p + z * z / (2 * total)) / scale
    margin = z * math.sqrt(p * (1 - p) / total + z * z / (4 * total * total)) / scale
    return {"hits": hits, "total": total, "percent": round(100 * p, 2),
            "wilson95": [round(100 * (center - margin), 2), round(100 * (center + margin), 2)]}


def tally(records):
    counts = collections.Counter()
    for review, result in records:
        label = review["label"]
        counts[label] += 1
        if not result["complete"]:
            counts["incomplete"] += 1
            continue
        locations = result["locations"]
        reported = bool(locations)
        counts["reports"] += reported
        counts["scored_" + label] += 1
        if label == "positive":
            counts["true_positive"] += reported
            counts["localized_positive"] += all(
                any(item["start"] < span["end"] and item["end"] > span["start"] for item in locations)
                for span in review["opportunities"]
            )
        elif label == "negative":
            counts["false_positive"] += reported
        else:
            counts["uncertain_reports"] += reported
        if review["clean"]:
            start, end = review["clean"]
            counts["clean_blocks"] += 1
            counts["clean_blocks_touched"] += any(start <= item["line"] <= end for item in locations)
    tp, fp = counts["true_positive"], counts["false_positive"]
    return {
        "pages": len(records),
        "positive": counts["positive"],
        "negative": counts["negative"],
        "uncertain": counts["uncertain"],
        "incomplete": counts["incomplete"],
        "reports": counts["reports"],
        "uncertain_reports": counts["uncertain_reports"],
        "precision": ratio(tp, tp + fp),
        "document_recall": ratio(tp, counts["scored_positive"]),
        "localized_recall": ratio(counts["localized_positive"], counts["scored_positive"]),
        "negative_document_reports": ratio(fp, counts["scored_negative"]),
        "clean_block_locations": ratio(counts["clean_blocks_touched"], counts["clean_blocks"]),
    }


def scan(binary, directory, source):
    path = directory / (source["id"] + ".md")
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != source["sha256"]:
        raise ValueError(f"{path}: source hash differs")
    process = subprocess.run(
        [binary, "check", "--project-root", str(directory), "--stdin", "--filename",
         source["path"], "--profile", "technical", "--allow-empty", "--no-gate",
         "--report", "json:-"],
        input=data, capture_output=True, timeout=30, check=False,
    )
    report = json.loads(process.stdout)
    manifest = report["manifest"]
    if manifest["tool_commit"] != REVISION or process.returncode not in (0, 2):
        raise ValueError(f"{path}: unexpected build or exit status")
    findings = [finding for finding in report["findings"] or []
                if finding["rule_id"] == RULE and not finding.get("suppressed")]
    if len(findings) > 1:
        raise ValueError(f"{path}: multiple document findings")
    locations = []
    for finding in findings:
        for location in [finding["primary"], *(finding.get("related") or [])]:
            locations.append({"line": location["start"]["line"], "column": location["start"]["column"],
                              "start": location["span"]["start"], "end": location["span"]["end"]})
    return {"id": source["id"], "complete": manifest["complete"], "locations": locations}


def recount(freeze, reviews, results):
    sources = {row["id"]: row for row in freeze["sources"]}
    if len(sources) != len(freeze["sources"]):
        raise ValueError("duplicate source ID")
    if set(sources) != set(reviews) or set(sources) != set(results):
        raise ValueError("sources, labels and measurements must cover the same IDs")
    cohorts = collections.defaultdict(list)
    for identifier, source in sources.items():
        review, result = reviews[identifier], results[identifier]
        if review["label"] not in ("positive", "negative", "uncertain") or not review["reason"]:
            raise ValueError(f"{identifier}: missing editorial disposition")
        opportunities = review["opportunities"]
        spans = {(span["start"], span["end"]) for span in opportunities}
        if len(spans) != len(opportunities) or any(start < 0 or end <= start for start, end in spans):
            raise ValueError(f"{identifier}: invalid source spans")
        if review["label"] == "positive" and len(spans) < 2:
            raise ValueError(f"{identifier}: positive needs two distinct source spans")
        group = source["cohort"]
        cohorts[group].append((review, result))
        cohorts["combined"].append((review, result))
    return {name: tally(rows) for name, rows in sorted(cohorts.items())}


def indexed(rows):
    by_id = {row["id"]: row for row in rows}
    if len(by_id) != len(rows):
        raise ValueError("duplicate result or review ID")
    return by_id


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cli", type=Path)
    parser.add_argument("--sources", type=Path, help="directory with SHA-verified <id>.md files")
    args = parser.parse_args()
    if bool(args.cli) != bool(args.sources):
        parser.error("--cli and --sources are required together")
    freeze = read("sources.json", SOURCE_DIGEST)
    if freeze["engine_commit"] != REVISION or freeze["profile"] != "technical":
        raise ValueError("unexpected engine revision or profile in the frozen sources")
    read("candidates.json", freeze["candidate_sha256"])
    reviews = indexed(read("review.json", REVIEW_DIGEST))
    findings = read("findings.json")
    if args.cli:
        measured = [scan(str(args.cli.resolve()), args.sources.resolve(), row)
                    for row in freeze["sources"]]
        if measured != findings:
            raise ValueError("replayed locations or completion differ from the record")
    summary = recount(freeze, reviews, indexed(findings))
    if summary != read("summary.json"):
        raise ValueError("summary differs from the frozen review and findings")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
