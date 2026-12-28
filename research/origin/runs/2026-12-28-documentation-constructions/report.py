"""Reproduce the paired documentation tables using only the Python standard library."""

import argparse
import gzip
import json
from collections import Counter, defaultdict
from math import log
from pathlib import Path
from statistics import mean

import disclosures
import transfer
from measure import ROOT, controlled, documents, score, verify_public
from patterns import NAMES, holm, rate, sign_test


def eligible(rows):
    seen = set()
    for r in sorted(rows, key=lambda a: a["url"]):
        if r["prior"] or r["counts"]["words"] < 100 or r["sha256"] in seen:
            continue
        seen.add(r["sha256"])
        yield r


def pairs(records, year):
    new = list(eligible(r for r in records if r["year"] == "2026"))
    old = list(eligible(r for r in records if r["year"] == year))
    for a in sorted(new, key=lambda r: (-r["counts"]["words"], r["url"])):

        def ratio(b):
            x, y = a["counts"]["words"], b["counts"]["words"]
            return max(x, y) / min(x, y)

        options = [
            b
            for b in old
            if a["repo"] == b["repo"]
            and a["genre"] == b["genre"]
            and a["path"] != b["path"]
            and a["sha256"] != b["sha256"]
            and ratio(b) <= 1.25
        ]
        if options:
            best = min(
                options,
                key=lambda b: (
                    abs(log(a["counts"]["words"] / b["counts"]["words"])),
                    b["url"],
                ),
            )
            old.remove(best)
            yield best, a


def families():
    groups = defaultdict(list)
    for r, data in controlled():
        r["counts"] = score(data)
        groups[r["task"]].append(r)
    if len(groups) != 38:
        raise ValueError("unexpected source inventory")
    for group in groups.values():
        (src,) = [r for r in group if r["arm"] == "source"]
        gen = [r for r in group if r["arm"] == "generate"]
        if len(gen) != 6 or len({(r["model"], r["prompt"]) for r in gen}) != 6:
            raise ValueError("missing or duplicate generated document")
        if min(r["counts"]["words"] for r in [src] + gen) < 100:
            continue
        edits = [
            r for r in group if r["arm"] == "polish" and r["counts"]["words"] >= 100
        ]
        yield src, gen, edits


def summary(groups, clustered):
    """Each element is an original document and a list of new versions."""
    results = {}
    for key in NAMES:
        change = defaultdict(list)
        counts = [0, 0]
        for original, versions in groups:
            if not versions:
                continue
            before = original["counts"]
            after = [r["counts"] for r in versions]
            counts[0] += int(before[key] > 0)
            counts[1] += sum(a[key] > 0 for a in after)
            group = original["repo"] if clustered else original["url"]
            change[group].append(mean(rate(a, key) for a in after) - rate(before, key))
        results[key] = (*counts, *sign_test([mean(v) for v in change.values()]))
    return results


def table(label, groups, clustered=False, tests=False):
    results = summary(groups, clustered)
    adj = holm({k: r[-1] for k, r in results.items()})
    sources = sum(bool(g) for a, g in groups)
    versions = sum(len(g) for a, g in groups)
    unit = "repositories" if clustered else "pairs"
    print(f"\n{label} ({sources} originals, {versions} versions, signs by {unit})")
    print(
        "cue         old   new  higher  equal  lower"
        + ("     raw p    Holm p" if tests else "")
    )
    for k, (before, after, w, t, l, p) in results.items():
        print(
            f"{k:10} {before:4} {after:5} {w:7} {t:6} {l:6}"
            + (f" {p:9.5g} {adj[k]:9.5g}" if tests else "")
        )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--cache", type=Path, help="check optional public sources named by SHA-256"
    )
    args = parser.parse_args()
    if args.cache:
        verify_public(args.cache)
        disclosures.verify_cache(args.cache)
    records = documents()
    with gzip.open(ROOT / "pulls.jsonl.gz", "rt", encoding="utf-8") as f:
        prs = [json.loads(line) for line in f]
    if len(prs) != 1007 or len({(r["repo"], r["number"]) for r in prs}) != len(prs):
        raise ValueError("unexpected PR inventory")
    selected = {(r["repo"], r["number"]) for r in prs if r["selected"]}
    if len(selected) != 94 or selected != {
        (r["repo"], r["pr"]) for r in records if r["year"] == "2026"
    }:
        raise ValueError("PR selection differs from the pages")
    print("Inputs", dict(Counter(r["year"] for r in records)))
    print(
        "Eligible new pages",
        len(list(eligible(r for r in records if r["year"] == "2026"))),
    )
    for year in ["2021", "2025"]:
        rows = [(b, [a]) for b, a in pairs(records, year)]
        print(year, sorted(Counter((s["repo"], s["genre"]) for s, _ in rows).items()))
        table(year, rows, tests=True)
        table(
            year + " outside compatibility",
            [(s, g) for s, g in rows if s["genre"] != "compatibility"],
        )
    groups = list(families())
    table("Generated", [(s, g) for s, g, e in groups], True, True)
    table("Edited", [(s, e) for s, g, e in groups], True)
    for model in ["claude", "openai", "qwen"]:
        table(
            model,
            [(s, [x for x in g if x["model"] == model]) for s, g, e in groups],
            True,
        )

    disclosures.results()
    transfer.run()


if __name__ == "__main__":
    main()
