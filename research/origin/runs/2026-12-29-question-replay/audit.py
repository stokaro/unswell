"""Reconcile prompts, answers, grades and per-question changes."""

import argparse
import json
from collections import Counter
from pathlib import Path

from passages import HERE, digest, index, material, omission
from reader import LIMIT, order, questions, table, trials

# isort: split
from replay import replay

CHOICES = {"right", "wrong", "partial", "unknown"}
STATES = {"lost", "kept", "unclear"}
ARM = ("full", "target", "empty")


def locations():
    saved = table(HERE / "locations.tsv")
    bank = questions()
    for location, (item, group, p, ss, i, bounds) in zip(saved, index(), strict=True):
        a, b = omission(ss, i)
        numbers = ("page", "sentence", "line", "start", "end")
        expected = (p["id"], ss[i]["id"], ss[i]["line"], a, b)
        if tuple(int(location[k]) for k in numbers) != expected:
            raise ValueError(f"{item} moved")
        if location["id"] != item or location["group"] != group:
            raise ValueError("ID or group mismatch")
        if not int(location["lo"]) <= bounds[0] < bounds[1] <= int(location["hi"]):
            raise ValueError("cropped source")
        q = bank[item]
        if q["target"] not in STATES or not q["why"].strip():
            raise ValueError("missing judgment")
        if q["other"] not in (STATES if group == "reserved" else {"-"}):
            raise ValueError("unexpected control")
        yield location, p


def check_sources(root, binary=None):
    if binary and not root:
        raise ValueError("rescan needs the pinned corpus")
    loc = {r["id"]: (r, p) for r, p in locations()}
    if not root:
        return
    for row in material(root):
        r, p = loc[row["id"]]
        if any(str(row[k]) != v for k, v in r.items()):
            raise ValueError("source coordinates changed")
        if binary:
            replay(binary, root, p, r)


def read(path):
    return [json.loads(line) for line in path.read_text().splitlines()]


def key(item, answer):
    return digest(f"grade1/{item}/{answer}")[:16]


def validate(records, bank, expected=None):
    pairs = [
        (k, arm)
        for k, q in bank.items()
        for arm in (ARM if q["other"] == "-" else (*ARM, "other"))
    ]
    for row, pair in zip(records, sorted(pairs, key=order), strict=True):
        if (row["id"], row["arm"]) != pair:
            raise ValueError("missing or reordered trial")
        if expected is not None and row["prompt"] != expected[pair]:
            raise ValueError("prompt changed")
        if not 0 < row["tokens"] <= LIMIT or row["stop"] not in {
            "eos",
            "limit",
            "word",
        }:
            raise ValueError("unexpected decoding record")


def sheet(records, bank):
    grouped = {}
    for row in records:
        q = bank[row["id"]]
        pair = (q["question"], q["required"], row["answer"])
        k = key(row["id"], row["answer"])
        if grouped.setdefault(k, pair) != pair:
            raise ValueError("grade ID collision")
    return sorted(grouped.items())


def grades(records, bank):
    labels = table(HERE / "grades.tsv")
    result = {}
    for (k, (_, _, answer)), row in zip(sheet(records, bank), labels, strict=True):
        if row["key"] != k or row["grade"] not in CHOICES:
            raise ValueError(f"grade mismatch {k}")
        if answer.strip() == "UNKNOWN" and row["grade"] != "unknown":
            raise ValueError("abstention counted as an answer")
        result[k] = row["grade"]
    return result


def join(records, bank, labels):
    return {
        (r["id"], r["arm"]): (r["answer"], labels[key(r["id"], r["answer"])])
        for r in records
    }


def comparisons(bank, loc, results):
    for item, q in bank.items():
        for arm in ("target", "other"):
            if q[arm] == "-":
                continue
            cut = item
            if arm == "other":
                cut = item[:-1] + ("b" if item.endswith("a") else "a")
            yield {
                "item": item,
                "arm": arm,
                "cut": cut,
                "group": loc[item]["group"],
                "expected": q[arm],
                "prior": results[item, "empty"][1],
                "before": results[item, "full"][1],
                "after": results[item, arm][1],
            }


def transition(row):
    return "".join("R" if row[k] == "right" else "X" for k in ("before", "after"))


def counts(rows):
    c = Counter(map(transition, rows))
    return [c[s] for s in ("RR", "RX", "XR", "XX")]


def cuts(rows):
    per_cut = {}
    for row in rows:
        per_cut.setdefault(row["cut"], []).append(row)
    summary = Counter()
    for group in per_cut.values():
        loss = any(transition(r) == "RX" for r in group)
        baseline = any(r["before"] == "right" for r in group)
        status = "loss" if loss else "no observed loss" if baseline else "unavailable"
        summary[status] += 1
    return summary


def summarize(rows):
    print("Group / intervention, RR, RX, XR, XX")
    for group in ("cut", "keep", "withdrawn", "style", "reserved"):
        selected = [r for r in rows if r["group"] == group]
        print(group, "by deletion", dict(cuts(selected)))
        for arm in ("target", "other"):
            sub = [r for r in selected if r["arm"] == arm]
            if sub:
                print(group, arm, counts(sub))
                for label in sorted(STATES):
                    part = [r for r in sub if r["expected"] == label]
                    if part:
                        print(" ", label, counts(part))


def survived(rows):
    return [
        r["item"]
        for r in rows
        if r["group"] == "cut" and transition(r) == "RR" and r["prior"] != "right"
    ]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path)
    parser.add_argument("--binary", type=Path)
    parser.add_argument("--answers", type=Path, default=HERE / "answers.jsonl")
    parser.add_argument("--sheet", action="store_true")
    args = parser.parse_args()
    bank = questions()
    records = read(args.answers)
    expected = None
    if args.root:
        expected = {(i, arm): digest(s) for i, arm, s in trials(args.root)}
    validate(records, bank, expected)
    if args.sheet:
        for k, fields in sheet(records, bank):
            print(json.dumps([k, *fields], ensure_ascii=False))
        return
    check_sources(args.root, args.binary)
    loc = {r["id"]: r for r, p in locations()}
    labels = grades(records, bank)
    results = join(records, bank, labels)
    print("questions", len(bank), "responses", len(records), "grades", len(labels))
    print("stop", Counter(r["stop"] for r in records))
    for arm in (*ARM, "other"):
        print(arm, Counter(g for (_, a), (_, g) in results.items() if arm == a))
    rows = list(comparisons(bank, loc, results))
    summarize(rows)
    print("earlier cuts, both right and no correct prior", survived(rows))
    by_grade = Counter(
        (r["expected"], r["after"])
        for r in rows
        if r["before"] == "right" and r["group"] == "reserved"
    )
    print("reserved answers after correct baseline", by_grade)
    relaxed = [
        {k: "right" if v == "partial" else v for k, v in r.items()}
        for r in rows
        if r["group"] == "cut"
    ]
    print("earlier cuts, accepting partial answers", counts(relaxed))
    print("Without correct closed-book answers")
    summarize([r for r in rows if r["prior"] != "right"])


if __name__ == "__main__":
    main()
