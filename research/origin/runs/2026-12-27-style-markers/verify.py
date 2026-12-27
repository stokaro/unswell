"""Recount the fixed matcher from a bounded, text-free record. Standard library only."""
from collections import defaultdict
import gzip
import hashlib
import json
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
RECORD = HERE / "measurements.jsonl.gz"
OUTPUT = HERE / "RESULTS.md"
SETS = {"articles-dev": 3000, "articles-test": 3644, "news": 3000,
        "dev": 9027, "confirm": 11311, "prs": 12349}
KINDS = ("attribution-cluster", "article-framing", "modifier-cluster", "rhetorical-turn",
         "answer-preview", "counted-preview", "label-run", "reply-opening", "follow-up-offer")
ARTICLE = KINDS[:-2]
LABELS = ("Attribution", "Framing", "Modifiers", "Turn", "Preview", "Count", "List", "Opening", "Offer")
BANDS = [(0, 50), (50, 150), (150, 300), (300, 10**9)]


def vocabulary():
    lines = (HERE.parents[3] / "style_vocabulary.tsv").read_text().splitlines()
    labels = ["attribution"] * 18 + ["framing"] * 17 + ["modifier"] * 17
    audit = (HERE / "selection.tsv").read_text().splitlines()
    terms = [row.split("\t")[0] for row in audit[1:36] + audit[37:]]
    if len(set(terms)) != 52 or lines != [f"{k}\t{v}" for k, v in zip(labels, terms)]:
        raise ValueError("vocabulary differs from selection")
    return terms


def validate(row):
    fields = {"set", "group", "id", "sha"}
    if row.get("incomplete") is True:
        fields.add("incomplete")
    else:
        fields.update(("counts", "words"))
        if row.get("truncated") is True:
            fields.add("truncated")
        counts = row["counts"]
        if not isinstance(counts, dict) or set(counts) - set(KINDS):
            raise ValueError("unrecognized marker")
        if any(type(n) is not int or n < 1 for n in counts.values()) or sum(counts.values()) > 32:
            raise ValueError("invalid counts")
        if type(row["words"]) is not int or row["words"] < 0:
            raise ValueError("invalid length")
    if set(row) != fields or row["set"] not in SETS or not re.fullmatch("[0-9a-f]{64}", row["sha"]):
        raise ValueError("invalid record")


def read(data):
    groups = defaultdict(lambda: defaultdict(list))
    seen = set()
    for line in data.splitlines():
        row = json.loads(line)
        validate(row)
        key = row["set"], row["group"], row["id"]
        if key in seen:
            raise ValueError("duplicate ID")
        seen.add(key)
        groups[row["set"]][row["group"]].append(row)
    for name, n in SETS.items():
        if sum(map(len, groups[name].values())) != n:
            raise ValueError("missing observations " + name)
    for domain in ("owt", "xsum"):
        ids = set()
        for part in ("articles-dev", "articles-test"):
            reference = {r["id"] for r in groups[part][domain + " human"]}
            versions = [v for k, v in groups[part].items() if k.startswith(domain + " ")]
            if len(reference) != 300 or len(versions) != 5 or reference & ids:
                raise ValueError("article split")
            if any({r["id"] for r in rows} != reference for rows in versions):
                raise ValueError("unpaired articles")
            ids.update(reference)
    return groups


def matches(row, kinds):
    return any(k in row["counts"] for k in kinds)


def marked(rows, kinds):
    return sum(matches(r, kinds) for r in rows)


def rate(n, total):
    return f"{100 * n / total:.2f}%" if total else "—"


def table(columns, rows):
    def line(cells):
        return "| " + " | ".join(map(str, cells)) + " |"
    return "\n".join([line(columns), line(["---"] + ["---:"] * (len(columns) - 1)), *map(line, rows)])


def prevalence(groups, kinds):
    counts, bands = [], []
    for group, rows in sorted(groups.items()):
        complete = [r for r in rows if "counts" in r]
        n = len(complete)
        total = marked(complete, kinds)
        by_kind = [sum(k in r["counts"] for r in complete) for k in kinds]
        cut = sum("truncated" in r for r in complete)
        counts.append([group, n, len(rows) - n, cut, total, rate(total, n), *by_kind])
        short = sum(r["words"] < 150 for r in complete)
        cells = [group, rate(short, n)]
        for lo, hi in BANDS:
            subset = [r for r in complete if lo <= r["words"] < hi]
            cells.append(f"{marked(subset, kinds)}/{len(subset)}" if subset else "—")
        bands.append(cells)
    return [table(["Group", "Complete", "Missed", "Capped", "Any", "Share", *LABELS[:len(kinds)]], counts),
            table(["Group", "Below 150", "0–49", "50–149", "150–299", "300+"], bands)]


def changes(groups):
    output = []
    for group, rows in sorted(groups.items()):
        domain = group.split()[0]
        if domain not in ("owt", "xsum") or group.endswith(" human"):
            continue
        refs = {r["id"]: r for r in groups[domain + " human"]}
        pairs = [(matches(refs[r["id"]], ARTICLE), matches(r, ARTICLE)) for r in rows
                 if "counts" in r and "counts" in refs[r["id"]]]
        output.append([group, len(pairs), pairs.count((False, True)), pairs.count((True, False)),
                       pairs.count((True, True)), pairs.count((False, False))])
    return table(["Rewritten version", "Pairs", "Gained", "Lost", "Both", "Neither"], output)


def report(groups):
    parts = ["# Local patterns by source",
             "Each column counts pages. A page may contain several kinds. Missed scans leave the denominator. "
             "Capped means the engine stopped recording after 32. The second table in each section gives pages "
             "marked over pages scanned in four word bands. The article sections omit reply openings and offers. "
             "See the [study](README.md) for sources, labels and limits."]
    for name, title in [("articles-test", "Held-out articles and technical transfer"),
                        ("news", "Independent news collection"), ("confirm", "Replies and paired questions"),
                        ("prs", "Cleaned pull request descriptions"), ("articles-dev", "Article development"),
                        ("dev", "Reply development")]:
        parts.append("## " + title)
        kinds = ARTICLE if name.startswith("articles") or name == "news" else KINDS
        parts.extend(prevalence(groups[name], kinds))
        if name.startswith("articles"):
            parts.extend(["### Changes within each article in " + name, changes(groups[name])])
    return "\n\n".join(parts) + "\n"


def archive(work):
    lines = []
    for name in SETS:
        with (work / (name + ".out")).open() as source:
            for row in map(json.loads, source):
                row["set"] = name
                lines.append(json.dumps(row, sort_keys=True, separators=(",", ":")) + "\n")
    data = "".join(lines).encode()
    output = report(read(data))
    RECORD.write_bytes(gzip.compress(data, mtime=0))
    OUTPUT.write_text(output)
    print(hashlib.sha256(data).hexdigest())


if __name__ == "__main__":
    vocabulary()
    if len(sys.argv) == 3 and sys.argv[1] == "--archive":
        archive(Path(sys.argv[2]))
    else:
        data = gzip.decompress(RECORD.read_bytes())
        if hashlib.sha256(data).hexdigest() != "c4a070307cc3f9b30938ab6aefc7bff938e9a436c28dd0a9b7a54e6aa99dd86f":
            raise ValueError("record changed")
        if report(read(data)) != OUTPUT.read_text():
            raise ValueError("report changed")
