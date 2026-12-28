"""Reproduce the two review tables and paired comparisons without source bodies."""

import gzip
import json
from collections import Counter, defaultdict
from statistics import mean

from material import HERE, paragraphs, table, task_groups
from prefix import FILE, draw
from select_rows import FAMILIES, RESULT, overlap, sheet


def decision(i, p, m, r):
    ident = [int(r[k]) for k in ("item", "page", "sentence", "a", "b")]
    a, b = m["a"], m["b"]
    if ident != [i, p["id"], m["sid"], a, b] or not r["reason"].strip():
        raise ValueError(f"review identity or reason {i}")
    op = r["decision"]
    if op in ("keep", "uncertain"):
        if r["start"] or r["end"] or r["replacement"]:
            raise ValueError("unexpected repair")
        return False, []
    x, y = int(r["start"]), int(r["end"])
    if op == "drop":
        # The CLI stops before the closing ** on the emphasized words in row 69.
        if x != a or y != b + (2 if i == 69 else 0) or r["replacement"]:
            raise ValueError("incomplete sentence deletion")
    elif op != "trim" or not a <= x < y <= b:
        raise ValueError("invalid edit")
    hit = "lo" in m and overlap(x, y, m["lo"], m["hi"])
    return hit, [rule for lo, hi, rule in m["findings"] if overlap(x, y, lo, hi)]


def judgments(pages):
    changes = {int(row["item"]): row for row in table(HERE / "amendments.tsv")}
    labels = table(HERE / "review.tsv")
    pairs = zip(sheet(pages), labels, strict=True)
    for i, ((p, m), r) in enumerate(pairs, 1):
        hit, old = decision(i, p, m, r)
        if change := changes.pop(i, None):
            # Freeze the original comparison. The amendment also takes the
            # opening pronoun from the following sentence into the repair.
            if (
                r["decision"] != "drop"
                or change["start"] != r["start"]
                or int(change["end"]) <= int(r["end"])
                or not change["reason"]
                or not change["replacement"]
            ):
                raise ValueError(f"invalid amendment {i}")
            r = dict(r, **change, decision="trim")
        yield p, m, r, hit, old
    if changes:
        raise ValueError("unmatched amendments")


def describe(rows):
    edited = {p["id"] for p, _, r, _, _ in rows if r["start"]}
    rules = Counter(rule for *_, old in rows for rule in old)
    print(
        "reviewed",
        len(rows),
        "decisions",
        dict(Counter(r["decision"] for _, _, r, _, _ in rows)),
        "hits",
        sum(hit for *_, hit, _ in rows),
        "edited pages",
        len(edited),
        "existing",
        dict(rules),
    )
    for f in FAMILIES:
        subset = [(r, h, bool(old)) for _, m, r, h, old in rows if m.get("family") == f]
        if subset:
            print(
                " ",
                f,
                len(subset),
                "hits",
                sum(h for _, h, _ in subset),
                "new",
                sum(h and not o for _, h, o in subset),
            )
    if rows:
        ids = {p["id"] for p, *_ in rows}
        if len(ids) > 1:
            rates = [mean(h for p, _, _, h, _ in rows if p["id"] != i) for i in ids]
            print("  omit one page", round(min(rates), 4), round(max(rates), 4))


def compare(pages, arm):
    groups = list(task_groups(pages, arm))
    print(
        arm, len(groups), "pairs or tasks", sum(len(v) for _, v in groups), "versions"
    )
    for f in ("all", "focus", *FAMILIES):

        def rate(p, f=f):
            k = sum(
                f == "all" or m["focus"] and f in ("focus", m["family"])
                for m in p["marks"]
            )
            return k * 1000 / p["words"]

        by = defaultdict(list)
        for ref, versions in groups:
            by[ref["repo"]].append((rate(ref), mean(map(rate, versions))))
        base = [mean(a for a, _ in pairs) for pairs in by.values()]
        other = [mean(b for _, b in pairs) for pairs in by.values()]
        signs = Counter((b > a) - (b < a) for a, b in zip(base, other, strict=True))
        print(
            f,
            round(mean(base), 4),
            round(mean(other), 4),
            "higher/tied/lower",
            signs[1],
            signs[0],
            signs[-1],
        )


def reminders():
    data = json.loads(gzip.decompress(FILE.read_bytes()))
    print(
        "prefix pool",
        data["remaining"],
        Counter(p["status"] for p in data["pages"]),
        "pages reached",
        sum(bool(p["marks"]) for p in data["pages"]),
        "matches",
        sum(len(p["marks"]) for p in data["pages"]),
        "Ptah",
        len(data["ptah"]),
    )
    by = defaultdict(Counter)
    unique = defaultdict(set)
    pairs = zip(draw(data), table(HERE / "prefix.tsv"), strict=True)
    for i, ((p, m), r) in enumerate(pairs, 1):
        key = [int(r[k]) for k in ("item", "page", "sentence", "start", "end")]
        op = r["decision"]
        if (
            key != [i, p["id"], m["sid"], m["a"], m["end"]]
            or r["proposed"] != m["replacement"]
            or op not in ("trim", "keep", "uncertain")
            or not r["reason"].strip()
        ):
            raise ValueError(f"prefix review {i}")
        by[p["repo"]][op] += 1
        unique[m["digest"]].add(op)
    print(
        "prefix totals",
        sum(by.values(), Counter()),
        "unique",
        Counter(tuple(sorted(v)) for v in unique.values()),
    )
    for project, c in sorted(by.items()):
        print(project, c["trim"], c.total())


def main():
    pages = paragraphs.read(RESULT)
    rows = list(judgments(pages))
    print("inputs", Counter((p["part"], p["status"]) for p in pages))
    for part in ("confirm", "audit", "external"):
        eligible = [p for p in pages if p["part"] == part and p["status"] == "ok"]
        print(
            part,
            len(eligible),
            "sentences",
            sum(p["sentences"] for p in eligible),
            "masked",
            sum(p["skipped"] for p in eligible),
        )
        for focus in (True, False):
            marks = [
                (p["id"], m)
                for p in eligible
                for m in p["marks"]
                if m.get("focus") == focus
            ]
            print(
                "focused" if focus else "other",
                len(marks),
                "pages",
                len({i for i, _ in marks}),
                Counter(m["family"] for _, m in marks),
            )
            subset = [
                z for z in rows if z[0]["part"] == part and z[1].get("focus") == focus
            ]
            if subset and part != "audit":
                describe(subset)
            if part == "confirm" and focus:
                print("Sentences with no technical findings")
                fresh = [z for z in subset if not z[1]["findings"]]
                describe(fresh)
                print(
                    "Entire repair clear",
                    sum(
                        hit and r.get("extra", "none") == "none"
                        for _, _, r, hit, _ in fresh
                    ),
                )
        if part == "audit":
            describe([z for z in rows if z[0]["part"] == part])
    for arm in ("generate", "polish", "disclosed"):
        compare([p for p in pages if "arm" in p], arm)
    reminders()


if __name__ == "__main__":
    main()
