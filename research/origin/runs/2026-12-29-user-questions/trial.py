"""Reconstruct the passages, cut sets and isolated reader requests."""

import argparse
import json
import sys
from pathlib import Path
from urllib.request import ProxyHandler, build_opener

HERE = Path(__file__).resolve().parent
OLD = HERE.parent / "2026-12-29-question-replay"
sys.path.insert(1, str(OLD))
import audit as previous
from passages import corpus, digest
from reader import answer, prompt, table


def rows(name):
    entries = table(HERE / (name + ".tsv"))
    result = {r["id"]: r for r in entries}
    if len(result) != len(entries):
        raise ValueError(f"duplicate {name} row")
    return result


def bank():
    questions = rows("questions")
    decisions = rows("evidence")
    edits = rows("edits")
    if questions.keys() != decisions.keys() or set(edits) != {
        k for k, d in decisions.items() if d["status"] == "full"
    }:
        raise ValueError("unaccounted task")
    return {k: q | decisions[k] | edits.get(k, {}) for k, q in questions.items()}


def cut_sets():
    raw = previous.read(OLD / "answers.jsonl")
    q = previous.questions()
    answers = previous.join(raw, q, previous.grades(raw, q))
    loc = {r["id"]: r for r in table(OLD / "locations.tsv")}
    short = previous.survived(previous.comparisons(q, loc, answers))
    long = [k for k, r in loc.items() if r["group"] == "cut"]
    if (len(short), len(long)) != (11, 26) or not set(short) <= set(long):
        raise ValueError("earlier proposals changed")
    pages = list(corpus.inventory())
    for name, ids in [("eleven", short), ("all26", long)]:
        cuts = {}
        for k in ids:
            r = loc[k]
            page = pages[int(r["page"])]["path"].removeprefix(corpus.BASE)
            cuts.setdefault(page, []).append((int(r["start"]), int(r["end"])))
        yield name, cuts


def bounds(raw, lines):
    a, b = map(int, lines.split("-"))
    parts = raw.splitlines(keepends=True)
    if not 1 <= a <= b <= len(parts):
        raise ValueError("invalid lines")
    return len(b"".join(parts[: a - 1])), len(b"".join(parts[:b]))


def trim(raw, cuts, lo=0, hi=None):
    if hi is None:
        hi = len(raw)
    if not 0 <= lo < hi <= len(raw):
        raise ValueError("invalid passage")
    offset = lo
    out = []
    for a, b in sorted(cuts):
        if not 0 <= a < b <= len(raw):
            raise ValueError("invalid cut")
        if b <= lo or a >= hi:
            continue
        if not offset <= a < b <= hi:
            raise ValueError("overlap or split boundary")
        out.append(raw[offset:a])
        offset = b
    return b"".join(out + [raw[offset:hi]]).decode()


def load(root):
    return {
        p["path"].removeprefix(corpus.BASE): corpus.source(root, p)
        for p in corpus.inventory()
    }


def passages(pages):
    plans = dict(cut_sets())
    for k, q in bank().items():
        if q["status"] != "full":
            continue
        path = q["page"]
        raw = pages[path]
        lo, hi = bounds(raw, q["lines"])
        variants = {"full": []}
        for arm in ("focus", "near"):
            if q[arm] == "-":
                continue
            a, b = map(int, q[arm].split("-"))
            if not lo <= a < b <= hi:
                raise ValueError(f"{k} outside passage")
            variants[arm] = [(a, b)]
        for name, cuts in plans.items():
            variants[name] = cuts.get(path, [])
        texts = {
            arm: " ".join(trim(raw, cuts, lo, hi).split())
            for arm, cuts in variants.items()
        }
        if len(
            {texts[arm] for arm in texts if arm in ("full", "focus", "near")}
        ) != len(variants) - 2 or not all(texts.values()):
            raise ValueError("empty or repeated intervention")
        yield k, q, texts | {"empty": ""}


def requests(pages):
    tasks = {}
    for k, q, texts in passages(pages):
        seen = set()
        for arm, text in texts.items():
            if text not in seen:
                tasks[k, arm] = prompt(q["question"], text)
                seen.add(text)
    for k, arm in sorted(tasks, key=lambda x: digest(f"need1/{x[0]}/{x[1]}")):
        yield k, arm, tasks[k, arm]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", required=True, type=Path)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    pages = load(args.root)
    trials = list(requests(pages))
    if args.out is None:
        for k, arm, text in trials:
            print(k, arm, digest(text))
        return
    opener = build_opener(ProxyHandler({}))
    with args.out.open("x") as out:
        for k, arm, text in trials:
            record = {"id": k, "arm": arm, "prompt": digest(text)} | answer(
                opener, text
            )
            print(json.dumps(record, ensure_ascii=False), file=out, flush=True)


if __name__ == "__main__":
    main()
