"""Recount PR measurements offline. Reject drift and invalid provenance."""

from collections import Counter, defaultdict
import gzip
import hashlib
import json
from pathlib import Path
import re
from statistics import median
import sys

from collect import REPOS, disclosure_windows, windows
from measure import GROUPS, group, primary

HERE = Path(__file__).resolve().parent
RECORD = "357722c3c52060353ec22e0520f79d60462d778b2471dcb3fc52465c8e613231"
READINGS = ("index", "marks", "rhythm", "wording")


def check_score(score):
    required = {"words", "findings"}
    if type(score.get("words")) is not int:
        raise ValueError("invalid word count")
    if score["words"] >= 150:
        required.update(READINGS)
    if set(score) != required or any(type(v) is not int or v < 0 for v in score.values()):
        raise ValueError("invalid reading or availability")
    if "index" in score and (score["index"] != max(score[k] for k in READINGS[1:]) or score["index"] > 100):
        raise ValueError("invalid index")


def check(rows):
    seen = set()
    searches = {key: (term, pages * 100) for key, term, pages in [*windows(), *disclosure_windows()]}
    totals = Counter()
    for row in rows:
        actors = {"agent", "user", "missing", "other"}
        if row["author"] not in actors or row["editor"] not in actors:
            raise ValueError("invalid account class")
        identity = (row["repo"], row["number"])
        if identity in seen:
            raise ValueError("duplicate PR")
        seen.add(identity)
        keys = row["samples"]
        if not keys or len(set(keys)) != len(keys):
            raise ValueError("invalid sample membership")
        for key in keys:
            term, cap = searches[key]
            start, end = term.split("created:")[1].split()[0].split("..")
            totals[key] += 1
            if (not term.startswith(f"repo:{row['repo']} ") or totals[key] > cap
                    or not start <= row["created"][:10] <= end
                    or row["merged"] < row["created"]
                    or (key.endswith("-agent") and row["author"] != "agent")):
                raise ValueError("invalid search provenance")
        expected = {"repo", "number", "samples", "created", "merged", "edited",
                    "author", "editor", "body_sha256"}
        if group(row) in GROUPS:
            expected.update(("raw", "clean", "clean_sha256", "disclosure"))
            if row["disclosure"] not in (None, "by", "with"):
                raise ValueError("invalid disclosure")
            for version in ("raw", "clean"):
                check_score(row[version])
        if set(row) != expected or any(not re.fullmatch("[0-9a-f]{64}", row[k])
                                       for k in expected if k.endswith("sha256")):
            raise ValueError("invalid record fields")


def select(rows, supplemental=False):
    """Keep the first eligible description in each project by cleaned digest."""
    cohorts, excluded, seen = defaultdict(list), Counter(), set()
    for row in sorted(rows, key=lambda x: (x["created"], x["repo"], x["number"])):
        name = group(row)
        if not primary(row) and not supplemental:
            continue
        if name not in GROUPS:
            excluded[name] += 1
            continue
        if supplemental:
            if name == "2026" and row["disclosure"]:
                name = row["disclosure"]
            elif name == "agent" or not primary(row):
                excluded["outside"] += 1
                continue
        identity = row["repo"], row["clean_sha256"]
        if not row["clean"]["words"]:
            excluded["empty"] += 1
        elif identity in seen:
            excluded["duplicate"] += 1
        else:
            cohorts[name].append(row)
            seen.add(identity)
    return cohorts, excluded


def matched(left, right, tolerance=20):
    def order(row):
        return row["clean"]["words"], row["number"]

    pairs = []
    for repo in REPOS:
        def indexed(rows):
            return sorted((r for r in rows if r["repo"] == repo and "index" in r["clean"]), key=order)

        pool = indexed(right)
        for row in indexed(left):
            a = row["clean"]["words"]
            choices = []
            for other in pool:
                b = other["clean"]["words"]
                if 100 * abs(a - b) <= tolerance * min(a, b):
                    choices.append((abs(a - b), other["number"], other))
            if choices:
                other = min(choices)[2]
                pool.remove(other)
                pairs.append((row, other))
    return pairs


def counts(pairs, field="index"):
    result = Counter()
    for left, right in pairs:
        a, b = left["clean"][field], right["clean"][field]
        result[(a > b) - (a < b)] += 1
    return f"{result[1]}/{result[0]}/{result[-1]}"


def percent(n, d):
    return f"{100 * n / d:.1f}%" if d else "—"


def high(pages, field="index"):
    n = sum(p[field] >= 70 for p in pages)
    return f"{n}/{len(pages)} ({percent(n, len(pages))})" if pages else "—"


def overview(out, groups):
    out.extend([
        "| Group | PRs | Median words | Indexed | High on cleaned | High on raw | With findings |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: |",
    ])
    for name, rows in groups.items():
        clean = [r["clean"] for r in rows]
        pages = [p for p in clean if "index" in p]
        raw = [r["raw"] for r in rows if "index" in r["raw"]]
        flagged = sum(p["findings"] > 0 for p in clean)
        words = f'{median(p["words"] for p in clean):g}' if clean else "—"
        out.append(f"| {name} | {len(rows)} | {words} | {percent(len(pages), len(rows))} | "
                   f"{high(pages)} | {high(raw)} | {flagged} ({percent(flagged, len(rows))}) |")
    out.extend(["", "| Group | Marks ≥70 | Rhythm ≥70 | Wording ≥70 | Findings per 1,000 words |",
                "| --- | ---: | ---: | ---: | ---: |"])
    for name, rows in groups.items():
        pages = [r["clean"] for r in rows if "index" in r["clean"]]
        values = " | ".join(high(pages, k) for k in READINGS[1:])
        words = sum(r["clean"]["words"] for r in rows)
        findings = sum(r["clean"]["findings"] for r in rows)
        rate = f"{1000 * findings / words:.2f}" if words else "—"
        out.append(f"| {name} | {values} | {rate} |")
    out.append("")


def compare(out, comparisons):
    out.extend(["| Left vs right | Pairs | Index | Marks | Rhythm | Wording | Leave one out |",
                "| --- | ---: | ---: | ---: | ---: | ---: | ---: |"])
    results = {}
    for name, left, right in comparisons:
        pairs = matched(left, right)
        results[name] = pairs
        scores = " | ".join(counts(pairs, k) for k in READINGS)
        rates = []
        for repo in {a["repo"] for a, _ in pairs}:
            rest = [(a, b) for a, b in pairs if a["repo"] != repo]
            if rest:
                rates.append(sum((a["clean"]["index"] > b["clean"]["index"]) +
                                 0.5 * (a["clean"]["index"] == b["clean"]["index"])
                                 for a, b in rest) / len(rest))
        sensitivity = f"{min(rates):.1%}–{max(rates):.1%}" if rates else "—"
        out.append(f"| {name} | {len(pairs)} | {scores} | {sensitivity} |")
    out.extend(["", "| Project | " + " | ".join(results) + " |",
                "| --- |" + " ---: |" * len(results)])
    for repo in REPOS:
        by_repo = [[p for p in pairs if p[0]["repo"] == repo] for pairs in results.values()]
        values = " | ".join(counts(p) if p else "—" for p in by_repo)
        out.append(f"| {repo} | {values} |")
    out.extend(["", "| Left vs right | Word gap | Index gap | Pairs at 5% | Index at 5% |",
                "| --- | ---: | ---: | ---: | ---: |"])
    for name, left, right in comparisons:
        pairs = results[name]
        tight = matched(left, right, tolerance=5)
        gap = median(abs(a["clean"]["words"] - b["clean"]["words"]) for a, b in pairs) if pairs else "—"
        delta = median(a["clean"]["index"] - b["clean"]["index"] for a, b in pairs) if pairs else "—"
        out.append(f"| {name} | {gap} | {delta} | {len(tight)} | {counts(tight)} |")
    out.append("")


def render(rows):
    main, excluded = select(rows)
    extra, dropped = select(rows, supplemental=True)
    total = sum(primary(r) for r in rows)
    out = ["# Pull request descriptions", "", "Generated by `report.py` from the saved measurements.", "",
           f"The primary searches returned {sum(not k.endswith('-disclosure') for r in rows for k in r['samples'])} "
           f"rows covering {total} distinct PRs.", "",
           "| Exclusion in order of application | PRs |", "| --- | ---: |",
           f"| Other or missing author, including apparent automation | {excluded['other_author']} |",
           f"| Incompatible or missing editor | {excluded['other_editor']} |",
           f"| Historical PR merged or edited too late | {excluded['late']} |",
           f"| No cleaned prose | {excluded['empty']} |",
           f"| Repeated cleaned body within project | {excluded['duplicate']} |", "",
           "## Primary comparison", "",
           "High counts use indexed pages only. Raw and cleaned columns use the same PRs,",
           "each with its own 150-word eligibility check. Finding counts include short pages.", ""]
    overview(out, {k: main[k] for k in GROUPS})
    out += ["Pair counts read **higher / tied / lower** for the left group. The final column",
            "gives the range of the index win fraction with ties worth half, dropping",
            "each contributing project in turn. A dash means there is no comparison.", "",
            "Both analyses report median gaps for pairs within 20% in length. The word",
            "gap is absolute. The index gap is the left score minus the right score.",
            "After reading the results we also tried a tighter length limit of 5%.", ""]
    compare(out, [(f"{a} vs {b}", main[a], main[b]) for a, b in
                  (("agent", "2021"), ("agent", "2026"), ("2026", "2021"))])
    out += ["## Descriptions with a Copilot disclosure", "",
            f"Supplemental searches returned {sum(any(k.endswith('-disclosure') for k in r['samples']) for r in rows)} "
            f"PRs, adding {len(rows) - total} distinct PRs. The pooled sample contains {len(rows)} PRs.",
            f"Account or date checks excluded {dropped['other_author'] + dropped['other_editor'] + dropped['late']} PRs.",
            f"Another {dropped['outside']} were agent submissions or",
            f"supplement-only rows without a qualifying user disclosure. Finally, {dropped['empty']}",
            f"had no prose and {dropped['duplicate']} repeated an earlier cleaned body.", "",
            "The disclosed group combines *by* and *with*. The contemporary reference",
            "now excludes both forms. The two analyses share PRs. Each subgroup gets",
            "its own matches, so its counts do not add up to the pooled comparison.", ""]
    disclosed = extra["by"] + extra["with"]
    overview(out, {"by": extra["by"], "with": extra["with"], "disclosed": disclosed,
                   "2026 reference": extra["2026"]})
    compare(out, [(f"{name} vs {year}", group_rows, extra[year])
                  for name, group_rows in (("disclosed", disclosed), ("by", extra["by"]), ("with", extra["with"]))
                  for year in ("2021", "2026")])
    out += ["## Sample by project", "", "Counts show indexed pages / retained PRs.", "",
            "| Project | 2021 | 2026 | Agent | Disclosed |",
            "| --- | ---: | ---: | ---: | ---: |"]
    for repo in REPOS:
        cells = []
        for cohort in (main["2021"], main["2026"], main["agent"], disclosed):
            items = [r for r in cohort if r["repo"] == repo]
            cells.append(f"{sum('index' in r['clean'] for r in items)}/{len(items)}")
        out.append(f"| {repo} | " + " | ".join(cells) + " |")
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    data = (HERE / "measurements.jsonl.gz").read_bytes()
    if hashlib.sha256(data).hexdigest() != RECORD:
        raise ValueError("measurement digest changed")
    rows = [json.loads(line) for line in gzip.decompress(data).splitlines()]
    check(rows)
    result = render(rows)
    if sys.argv[1:] == ["--print"]:
        print(result, end="")
    elif result != (HERE / "RESULTS.md").read_text(encoding="utf-8"):
        raise ValueError("published counts changed")
    else:
        print(f"Verified {len(rows)} PR records and all result tables.")
