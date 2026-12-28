"""Reproduce the two paired tests and the complete marker-level review."""

import csv
import gzip
import json
from collections import Counter, defaultdict
from statistics import mean

from contrast import counts, selected
from experiment import corpus, draw, stratum
from sources import HERE, holm, sign_test, sources

KEYS = ("all", "normal", "near", "link", "echo", "focus")


def archive():
    with gzip.open(HERE / "pages.jsonl.gz", "rb") as f:
        rows = [json.loads(line) for line in f]
    for p, (expected, _) in zip(rows, sources(), strict=True):
        if any(p[k] != v for k, v in expected.items()):
            raise ValueError(f"source mismatch {p['url']}")
        if p["status"] != "ok":
            if "marks" in p or "words" in p:
                raise ValueError("excluded page has measurements")
            continue
        if p["words"] <= 0 or p["notes"] * 2 > counts(p)["normal"]:
            raise ValueError("invalid denominators")
        seen = set()
        for m in p["marks"]:
            if (
                not (0 <= m["lo"] <= m["start"] < m["end"] <= m["hi"])
                or m["start"] in seen
            ):
                raise ValueError("invalid or duplicate range")
            seen.add(m["start"])
            if m["focus"] != (
                (m["near"] and m["link"] or m["overlap"] >= 2) and not m["guarded"]
            ):
                raise ValueError("screen mismatch")
    return rows


def groups(pages, arm):
    by = defaultdict(list)
    for p in pages:
        if p["status"] == "ok":
            by[p["group"]].append(p)
    for rows in by.values():
        refs = [
            p
            for p in rows
            if p["arm"] == ("unmarked" if arm == "disclosed" else "source")
        ]
        versions = [
            p
            for p in rows
            if (p["arm"].startswith("ai-") if arm == "disclosed" else p["arm"] == arm)
        ]
        if len(refs) == 1 and versions and (arm != "generate" or len(versions) == 6):
            if any(p["repo"] != refs[0]["repo"] for p in versions):
                raise ValueError("mixed repositories")
            yield refs[0], versions


def paired(pairs, key):
    def rate(p):
        return counts(p)[key] * 1000 / p["words"]

    by = defaultdict(list)
    for ref, versions in pairs:
        by[ref["repo"]].append(mean(rate(v) for v in versions) - rate(ref))
    return {repo: mean(delta) for repo, delta in by.items()}


def show_pairs(pages, arm):
    pairs = list(groups(pages, arm))
    print(arm, len(pairs), "groups", sum(len(v) for _, v in pairs), "versions")
    tests = {}
    differences = {}
    for key in KEYS:
        diff = paired(pairs, key)
        differences[key] = diff
        tests[key] = sign_test(list(diff.values()))
    adj = holm({k: t[-1] for k, t in tests.items()})
    for k, t in tests.items():
        print(k, *t, "adjusted", adj[k], "mean", mean(differences[k].values()))
    print("Repository | " + " | ".join(KEYS))
    for repo in sorted(differences["all"]):
        print(repo, *(round(differences[k][repo], 5) for k in KEYS))


def evaluations(pages, labels):
    answers = {}
    for r in labels:
        if (
            r["key"] in answers
            or r["decision"] not in ("keep", "cut", "uncertain")
            or not r["reason"].strip()
            or (r["decision"] == "cut") != bool(r["repair"].strip())
        ):
            raise ValueError(r)
        answers[r["key"]] = r
    for i, p in enumerate(draw(pages), 1):
        for m in p["marks"]:
            k = f"{i:02}-{m['start']}"
            if k not in answers:
                raise ValueError(f"missing judgment {k}")
            yield i, p, m, answers.pop(k)
    if answers:
        raise ValueError("unexpected judgments")


def summary(rows, key):
    results = Counter(r["decision"] for _, _, m, r in rows if selected(m)[key])
    total = sum(results.values())
    cuts = sum(r["decision"] == "cut" for _, _, _, r in rows)
    return (
        results["cut"],
        results["keep"],
        results["uncertain"],
        results["cut"] / total if total else None,
        results["cut"] / cuts if cuts else None,
    )


def variation(rows, key):
    scores = [
        summary([r for r in rows if r[0] != i], key) for i in {r[0] for r in rows}
    ]
    for pos in (3, 4):
        values = [s[pos] for s in scores if s[pos] is not None]
        yield (min(values), max(values), len(scores) - len(values)) if values else None


def extra_locations(pages):
    seen = {(p["sha256"], m["start"]) for p in draw(pages) for m in p["marks"]}
    for i, p in enumerate(pages, 1):
        for m in p.get("marks", []):
            if m["focus"] and (p["sha256"], m["start"]) not in seen:
                yield i, p, m


def census(pages, rows):
    with (HERE / "census.tsv").open(encoding="utf-8", newline="") as f:
        labels = csv.DictReader(f, delimiter="\t")
        extra = []
        for (i, p, m), r in zip(extra_locations(pages), labels, strict=True):
            if (
                r["key"] != f"{i:02}-{m['start']}"
                or r["decision"] not in ("keep", "cut", "uncertain")
                or not r["reason"].strip()
                or (r["decision"] == "cut") != bool(r["repair"].strip())
            ):
                raise ValueError(r)
            extra.append((i, p, m, r))
    return [t for t in rows if t[2]["focus"]] + extra


def show_review(pages):
    with (HERE / "review.tsv").open(encoding="utf-8", newline="") as f:
        rows = list(evaluations(pages, csv.DictReader(f, delimiter="\t")))
    print("Sample", Counter((corpus(p), stratum(p)) for p in draw(pages)))
    print("Sampled markers", Counter((corpus(p), r["decision"]) for i, p, m, r in rows))
    for key in KEYS:
        print(key, summary(rows, key), "leave one page out", *variation(rows, key))
    print(
        "Without page 09",
        [(key, summary([t for t in rows if t[0] != 9], key)) for key in KEYS],
    )
    print(
        "Focus x normal",
        Counter((m["focus"], m["normal"], r["decision"]) for _, _, m, r in rows),
    )
    for _, p, m, r in rows:
        print(
            "Review",
            r["key"],
            r["decision"],
            p["url"],
            m["line"],
            [k for k, v in selected(m).items() if v],
        )
    full = census(pages, rows)
    print(
        "All focus locations",
        Counter((corpus(p), r["decision"]) for _, p, _, r in full),
    )
    for i, p, m, r in full:
        if not any(p is page for _, page, _, _ in rows):
            print("Additional review", r["key"], r["decision"], p["url"], m["line"])
    for name in ("Ptah", "controlled", "MicrosoftDocs"):
        section = [r for r in rows if corpus(r[1]) == name]
        print(name, [(k, summary(section, k)[:3]) for k in ("all", "normal", "focus")])


def report():
    pages = archive()
    print("Screen order", KEYS)
    print(
        "Exclusions",
        Counter((p["arm"], p["status"]) for p in pages if p["status"] != "ok"),
    )
    ok = [p for p in pages if p["status"] == "ok"]
    for arm in sorted({p["arm"] for p in pages}):
        rows = [p for p in ok if p["arm"] == arm]
        print(
            arm,
            len(rows),
            "pages",
            sum(p["words"] for p in rows),
            "words",
            sum(p["notes"] for p in rows),
            "notes",
        )
        print("markers", *(sum(counts(p)[k] for p in rows) for k in KEYS))
        print("pages", *(sum(counts(p)[k] > 0 for p in rows) for k in KEYS))
    for arm in ("generate", "polish", "disclosed"):
        show_pairs(ok, arm)
    show_review(pages)


if __name__ == "__main__":
    report()
