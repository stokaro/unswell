"""Audit the archived run, then compare lexical search and reader losses."""

import argparse
import csv
import math
import re
from collections import Counter
from itertools import chain
from pathlib import Path

from rejected_edits import matched
from trial import (
    HERE,
    bank,
    bounds,
    cut_sets,
    load,
    passages,
    previous,
    requests,
    trim,
)

# isort: split
from control import COMMON, matrix, missing


def tokens(text):
    return [t for t in re.findall(r"\w+", text.casefold()) if t not in COMMON]


def search(texts):
    pages = {p: Counter(tokens(s)) for p, s in texts.items()}
    df = Counter(t for terms in pages.values() for t in terms)
    lengths = {p: c.total() for p, c in pages.items()}
    n = len(pages)
    mean = sum(lengths.values()) / n
    idf = {t: math.log1p((n - v + 0.5) / (v + 0.5)) for t, v in df.items()}

    def rank(q):
        terms = sorted(set(tokens(q)))

        def score(p):
            k = 1.2 * (0.25 + 0.75 * lengths[p] / mean)
            return sum(
                idf[t] * 2.2 * pages[p][t] / (pages[p][t] + k)
                for t in terms
                if pages[p][t]
            )

        return sorted(pages, key=lambda p: (-score(p), p))

    return rank


def retrieval(pages):
    plans = {"full": {}, **dict(cut_sets())}
    tasks = bank()
    for name, cuts in plans.items():
        rank = search({p: trim(raw, cuts.get(p, [])) for p, raw in pages.items()})
        for item, q in tasks.items():
            if q["status"] != "full":
                continue
            path = q["page"]
            ranked = rank(q["question"])
            lo, hi = bounds(pages[path], q["lines"])
            touched = any(a < hi and b > lo for a, b in cuts.get(path, []))
            yield {
                "id": item,
                "arm": name,
                "edited_page": path in cuts,
                "edited_passage": touched,
                "rank": ranked.index(path) + 1,
                "top5": " ".join(ranked[:5]),
            }


def saved(path):
    with path.open() as f:
        return list(csv.DictReader(f, delimiter="\t"))


def validate(records, pages=None):
    tasks = bank()
    full = {
        k: q | {"required": q["decision"]}
        for k, q in tasks.items()
        if q["status"] == "full"
    }
    expected = {
        (k, a)
        for k, q in full.items()
        for a in ("full", "empty", "focus", "near")
        if a not in q or q[a] != "-"
    }
    expected.update({("I7513", "R54"), ("I7516", "R154")})
    actual = {(r["id"], r["arm"]) for r in records}
    if expected != actual or len(records) != len(expected):
        raise ValueError("missing or duplicated prompt")
    if pages is not None:
        for record, (k, a, text) in zip(
            records, chain(requests(pages), matched(pages)), strict=True
        ):
            if (record["id"], record["arm"], record["prompt"]) != (
                k,
                a,
                previous.digest(text),
            ):
                raise ValueError("prompt mismatch")
    if any(
        not 0 < r["tokens"] <= previous.LIMIT
        or r["stop"] not in {"eos", "limit", "word"}
        for r in records
    ):
        raise ValueError("unexpected completion")
    return full


def labels(records, full):
    out = {}
    for (key, (_, _, response)), r in zip(
        previous.sheet(records, full), saved(HERE / "grades.tsv"), strict=True
    ):
        if r["key"] != key or r["grade"] not in previous.CHOICES:
            raise ValueError("unmatched answer")
        if response.strip() == "UNKNOWN" and r["grade"] != "unknown":
            raise ValueError("abstention must be unknown")
        out[key] = r["grade"]
    return out


def collect(records, full, grades, pages=None):
    results = previous.join(records, full, grades)
    views = {k: t for k, _, t in passages(pages)} if pages else {}
    for k, q in full.items():
        base, mark = results[k, "full"]
        for arm in ("focus", "near"):
            if q[arm] == "-":
                continue
            after = results[k, arm][1]
            row = {
                "id": k,
                "arm": arm,
                "before": mark,
                "after": after,
                "prior": results[k, "empty"][1],
                "expected": q["expected"] if arm == "focus" else "kept",
            }
            if pages:
                row["words"] = " ".join(
                    missing(q["question"], base, views[k]["full"], views[k][arm])
                )
            yield row


def summary(records, rows, ranking):
    print("Ptah Discussion", bank()["D4400"]["status"])
    print("stop", Counter(r["stop"] for r in records))
    scored = {(r["id"], r["arm"]): r["grade"] for r in records}
    for k, arm in (("I7513", "R54"), ("I7516", "R154")):
        print(arm, k, scored[k, "full"], scored[k, arm])
    for group in ("I", "G"):
        print(
            group,
            Counter(q["status"] for k, q in bank().items() if k.startswith(group)),
        )
        subset = [r for r in rows if r["id"].startswith(group)]
        for arm in ("full", "empty"):
            print(
                arm,
                Counter(
                    r["grade"]
                    for r in records
                    if r["id"].startswith(group) and r["arm"] == arm
                ),
            )
        for arm in ("focus", "near"):
            print(
                arm, Counter(previous.transition(r) for r in subset if r["arm"] == arm)
            )
        for accepted, skip in [
            ({"right"}, False),
            ({"right"}, True),
            ({"right", "partial"}, False),
        ]:
            valid = [
                r
                for r in subset
                if r["before"] in accepted
                and r["expected"] != "unclear"
                and (not skip or r["prior"] not in accepted)
            ]
            print(
                "allow partial",
                "partial" in accepted,
                "exclude guesses",
                skip,
                "TP FN FP TN",
                matrix(valid, lambda r, allowed=accepted: r["after"] not in allowed),
            )
            print("words", matrix(valid, lambda r: bool(r["words"])))
        ranks = [r for r in ranking if r["id"].startswith(group)]
        for arm in ("full", "eleven", "all26"):
            part = [r for r in ranks if r["arm"] == arm]
            print(
                arm,
                "top 5",
                sum(int(r["rank"]) <= 5 for r in part),
                "changed passages",
                sum(r["edited_passage"] for r in part),
            )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path)
    parser.add_argument("--sheet", action="store_true")
    parser.add_argument("--write-tables", action="store_true")
    args = parser.parse_args()
    pages = load(args.root) if args.root else None
    records = previous.read(HERE / "answers.jsonl")
    records.extend(previous.read(HERE / "rejected.jsonl"))
    full = validate(records, pages)
    if args.sheet:
        for k, r in previous.sheet(records, full):
            print(k, *r, sep="\t")
        return
    grades = labels(records, full)
    for r in records:
        r["grade"] = grades[previous.key(r["id"], r["answer"])]
    pairs = list(collect(records, full, grades, pages))
    ranks = list(retrieval(pages)) if pages else []
    if args.write_tables:
        if not pages:
            parser.error("--write-tables needs --root")
        for name, data in [("pairs", pairs), ("ranks", ranks)]:
            with (HERE / (name + ".tsv")).open("w") as f:
                columns = list(data[0])
                if name == "pairs":
                    columns[-2:] = ["words", "expected"]
                out = csv.DictWriter(
                    f, fieldnames=columns, delimiter="\t", lineterminator="\n"
                )
                out.writeheader()
                out.writerows(data)
    if pages:
        for name, data in [("pairs", pairs), ("ranks", ranks)]:
            if [{k: str(v) for k, v in row.items()} for row in data] != saved(
                HERE / (name + ".tsv")
            ):
                raise ValueError(f"{name} mismatch")
    else:
        ranks = saved(HERE / "ranks.tsv")
        for r in ranks:
            r["edited_passage"] = r["edited_passage"] == "True"
        for r, old in zip(pairs, saved(HERE / "pairs.tsv"), strict=True):
            if r != {k: v for k, v in old.items() if k != "words"}:
                raise ValueError("grade transition mismatch")
            r["words"] = old["words"]
    print(len(full), "tasks", len(records), "requests", len(grades), "grades")
    summary(records, pairs, ranks)


if __name__ == "__main__":
    main()
