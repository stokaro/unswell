"""One suggestion per page on the remaining MicrosoftDocs pages."""

import argparse
import csv
import gzip
import json
from collections import Counter
from hashlib import sha256
from pathlib import Path
from statistics import NormalDist

from contrast import classify, counts
from experiment import order, save
from scan import scan
from sources import HERE, inventory, sources


def remaining():
    seen = {a["sha256"] for dev in [True, False] for a, _ in sources(dev)}
    for project in inventory():
        for r in project["rows"]:
            if r["sha256"] not in seen:
                seen.add(r["sha256"])
                yield {k: r[k] for k in ("url", "sha256", "repo", "label")}


def inputs(cache):
    for r in remaining():
        raw = (cache / r["sha256"]).read_bytes()
        if sha256(raw).hexdigest() != r["sha256"]:
            raise ValueError(r["url"])
        yield r, raw


def measure(binary, cache):
    for (r, raw), status, detail in scan(binary, inputs(cache)):
        item = {**r, **status}
        if detail:
            ss, _, _ = detail
            item["marks"] = classify(raw, *detail)
            for m in item["marks"]:
                i = m["sentence"]
                m["previous"] = ss.get(i - 1)
                m["following"] = ss.get(i + 1)
        yield item


def pick(pages):
    pool = sorted(
        (p for p in pages if p["status"] == "ok"), key=lambda p: order("one1/", p)
    )
    chosen = {}
    for screen in ("normal", "link"):
        hits = 0
        for p in pool:
            m = min(
                (m for m in p["marks"] if m[screen]),
                key=lambda m: m["start"],
                default=None,
            )
            if m:
                key = p["sha256"] + "/" + str(m["start"])
                chosen.setdefault(key, (p, m, []))[2].append(screen)
                hits += 1
                if hits == 24:
                    break
    return [
        chosen[k]
        for k in sorted(
            chosen, key=lambda k: sha256(("one-sheet/" + k).encode()).hexdigest()
        )
    ]


def sheets(pages, cache):
    for i, (p, m, _) in enumerate(pick(pages), 1):
        raw = (cache / p["sha256"]).read_bytes()

        def snippet(span, data=raw):
            return data[span["start"] : span["end"]] if span else b""

        chunk = (
            raw[m["lo"] : m["start"]]
            + b"[["
            + raw[m["start"] : m["end"]]
            + b"]]"
            + raw[m["end"] : m["hi"]]
        )
        text = b" ".join(
            (snippet(m["previous"]), chunk, snippet(m["following"]))
        ).decode()
        if "ai-usage:" in text.lower():
            raise ValueError("unexpected front matter")
        print(f"{i:02}-{m['start']}", " ".join(text.split()))


def sentence_digests(picks, cache):
    for i, (p, m, _) in enumerate(picks, 1):
        raw = (cache / p["sha256"]).read_bytes()
        if sha256(raw).hexdigest() != p["sha256"]:
            raise ValueError(p["url"])
        sentence = b" ".join(raw[m["lo"] : m["hi"]].split())
        yield f"{i:02}-{m['start']}", sha256(sentence).hexdigest()


def fingerprints():
    with (HERE / "sentences.tsv").open(encoding="utf-8", newline="") as f:
        rows = list(csv.reader(f, delimiter="\t"))
    if rows[0] != ["key", "sentence_sha256"]:
        raise ValueError("unexpected digest columns")
    return [tuple(row) for row in rows[1:]]


def interval(k, n):
    if n == 0:
        return None
    z = NormalDist().inv_cdf(0.975)
    mid = (k + z * z / 2) / (n + z * z)
    half = z * (k * (1 - k / n) + z * z / 4) ** 0.5 / (n + z * z)
    return (mid - half, mid + half)


def report():
    with gzip.open(HERE / "remaining.jsonl.gz", "rb") as f:
        pages = [json.loads(line) for line in f]
    for p, r in zip(pages, remaining(), strict=True):
        if any(p[k] != v for k, v in r.items()):
            raise ValueError(r)
    print("Pages", len(pages), Counter(p["status"] for p in pages))
    picks = pick(pages)
    print(
        "Selected locations",
        len(picks),
        "pages",
        len({p["sha256"] for p, _, _ in picks}),
    )
    with (HERE / "one.tsv").open(encoding="utf-8", newline="") as f:
        labels = list(csv.DictReader(f, delimiter="\t"))
    for i, ((p, m, flags), r) in enumerate(zip(picks, labels, strict=True), 1):
        if (
            r["key"] != f"{i:02}-{m['start']}"
            or r["decision"] not in ("keep", "cut", "uncertain")
            or not r["reason"].strip()
            or (r["decision"] == "cut") != bool(r["repair"].strip())
        ):
            raise ValueError(r)
        print(r["key"], r["decision"], flags, p["url"], m["line"])
    hashes = fingerprints()
    if [r["key"] for r in labels] != [key for key, d in hashes]:
        raise ValueError("invalid sentence inventory")
    for k in ("normal", "link"):
        rows = [p for p in pages if p["status"] == "ok" and counts(p)[k]]
        chosen = [r for (_, _, flags), r in zip(picks, labels) if k in flags]
        c = Counter(r["decision"] for r in chosen)
        unique = {}
        for (_, _, flags), (_, digest), r in zip(picks, hashes, labels, strict=True):
            if k in flags:
                unique.setdefault(digest, r["decision"])
        print(k, "after collapsing duplicates", Counter(unique.values()))
        print(
            k,
            len(rows),
            "pages",
            sum(counts(p)[k] for p in rows),
            "markers",
            c,
            interval(c["cut"], len(chosen)),
        )


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--binary", type=Path)
    cli.add_argument("--cache", type=Path)
    cli.add_argument("--write", type=Path)
    cli.add_argument("--sheets", action="store_true")
    args = cli.parse_args()
    if args.binary and args.cache:
        pages = list(measure(args.binary, args.cache))
        raw = save(pages)
        if args.write:
            with args.write.open("xb") as f:
                f.write(gzip.compress(raw, mtime=0))
        elif raw != gzip.decompress((HERE / "remaining.jsonl.gz").read_bytes()):
            raise SystemExit("Measurements differ from the published results.")
        if (
            not args.write
            and list(sentence_digests(pick(pages), args.cache)) != fingerprints()
        ):
            raise SystemExit("Selected sentence digests differ.")
        if args.sheets:
            sheets(pages, args.cache)
    elif any(vars(args).values()):
        cli.error("--binary and --cache must be supplied together")
    else:
        report()
