"""Find the best individual witnesses for each claim and clause in a paragraph."""

import argparse
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OLD = HERE.parent / "2026-12-28-sentence-deletion"
sys.path.insert(1, str(OLD))
from openings import DRAW, all_reviews
from pages import corpus, inventory, paragraphs
from ranking import RESULT, candidates, key, order, rank, spans

ARCHIVE = HERE / "evidence.gz"
METHODS = ("support", "combined", "single", "weakest", "guarded", "control")
# Keep the connective with its clause. Do not treat punctuation in
# backticks as syntax. Mask the complete run through its closing run.
SEPARATOR = re.compile(
    rb"[;:]\s+|,\s+(?=(?:and|but|or|yet|so|while|where|which|then|when|if|unless|because)\b)"
    rb"|\s+(?=(?:because|unless|whereas|although|provided that|even if|so that)\b)",
    re.IGNORECASE,
)
COMMAND = re.compile(
    rb"^(?:add|allow|apply|avoid|call|change|check|choose|close|compare|connect|copy|create|"
    rb"disable|discard|do|drop|edit|enable|ensure|enter|expect|find|give|install|keep|leave|"
    rb"let|look|make|move|name|omit|open|pass|pick|pin|place|provide|put|read|reload|"
    rb"remove|replace|rerun|restart|review|run|save|select|set|skip|specify|start|stop|"
    rb"supply|take|test|treat|try|turn|use|verify|wait|write)\b",
    re.IGNORECASE,
)
QUALIFIER = re.compile(
    rb"\b(?:all|any|each|every|exactly|either|both|none|neither|except|unless|always|"
    rb"only|never|not|no|cannot|must|before|after|if|when|until|without|otherwise|"
    rb"may|might|should|could|requires?|refuses?|fails?|returns?|exits?|default)\b",
    re.IGNORECASE,
)
LITERAL = re.compile(rb"`[^`]+`|\b[A-Z]{2,}\b|\b[\d.]*\d\b")


def parts(raw, a, b):
    """Return original byte spans, with the full statement first."""
    masked = bytearray(raw[a:b])
    for m in re.finditer(rb"(`+).*?\1", raw[a:b], re.DOTALL):
        masked[m.start() : m.end()] = b"x" * len(m[0])
    cuts = [(a, b)]
    start = a
    for m in SEPARATOR.finditer(masked):
        stop, following = a + m.start(), a + m.end()
        if len(raw[start:stop].split()) >= 2 and len(raw[following:b].split()) >= 2:
            cuts.append((start, stop))
            start = following
    if start != a:
        cuts.append((start, b))
    return cuts


def veto(text, block):
    if COMMAND.match(text):
        return "action"
    if QUALIFIER.search(text):
        return "scope"
    if LITERAL.search(text):
        return "literal"
    return block


def pool():
    data = paragraphs.read(RESULT)
    earlier = list(all_reviews(data, json.loads(DRAW.read_text())))
    seen = {r["page"] for r, _ in earlier}
    sources = [p for p, _ in inventory()]
    for part in ("confirm", "previous"):
        for r in candidates(data, part):
            if r["page"] not in seen:
                yield r, sources[r["page"]]


def bundle(raw, r, p):
    ss, index = spans(r, p)
    s = ss[index]
    cut = raw[s["a"] : s["b"]]
    inputs = []
    clauses = []
    for lo, hi in parts(raw, s["a"], s["b"]):
        query = " ".join(raw[lo:hi].decode().split())
        for j, other in enumerate(ss):
            if j != index:
                inputs.append((corpus.text(raw, other), query))
        clauses.append({"a": lo, "b": hi})
    return {
        "page": r["page"],
        "id": r["id"],
        "veto": veto(cut, r["block"]),
        "clauses": clauses,
    }, inputs


def score(group, root, model):
    records, inputs = [], []
    for r, p in group:
        record, pairs = bundle(corpus.source(root, p), r, p)
        inputs.extend(pairs)
        records.append(record)
    scores = iter(model.predict(inputs))
    for (r, _), record in zip(group, records, strict=True):
        for clause in record["clauses"]:
            clause["scores"] = [
                [j, round(float(next(scores)), 7)] for j in r["ids"] if j != r["id"]
            ]
    if next(scores, None) is not None:
        raise ValueError("unassigned score")
    return records


def scored(archive=ARCHIVE):
    for (r, p), rec in zip(pool(), paragraphs.read(archive), strict=True):
        ss, i = spans(r, p)
        s = ss[i]
        clauses = rec["clauses"]
        if key(rec) != key(r) or (clauses[0]["a"], clauses[0]["b"]) != (s["a"], s["b"]):
            raise ValueError("changed review location")
        best = []
        for c in clauses:
            if not s["a"] <= c["a"] < c["b"] <= s["b"]:
                raise ValueError("clause outside source")
            if [j for j, _ in c["scores"]] != [j for j in r["ids"] if j != r["id"]]:
                raise ValueError("missing witness or self match")
            if not all(0 <= v <= 1 for _, v in c["scores"]):
                raise ValueError("invalid score")
            best.append(max(v for _, v in c["scores"]))
        yield {**r, **rec, "single": best[0], "weakest": min(best)}


def select(group, method, audit):
    def priority(r):
        if method in ("support", "combined"):
            return rank(r, method)
        if method == "control":
            return r["new"]
        return -r["single" if method == "single" else "weakest"]

    taken = set()
    rows = []
    for r in sorted(group, key=lambda x: (priority(x), order("witness-tie1", x))):
        if (method == "combined" and r["block"]) or (
            method in ("guarded", "control") and r["veto"]
        ):
            continue
        if not audit and r["page"] in taken:
            continue
        taken.add(r["page"])
        rows.append(r)
        if len(rows) == (10 if audit else 15):
            break
    return rows


def review(sheet):
    if sheet == "audit":
        return [r for r, _ in pool() if r["part"] == "confirm"]
    group = [r for r in scored() if r["part"] == "previous"]
    picked = {key(r): r for m in METHODS for r in select(group, m, False)}
    return sorted(picked.values(), key=lambda r: order("witness-shuffle1", r))


def main():
    from itertools import groupby

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--models", type=Path)
    parser.add_argument("--out", type=Path)
    parser.add_argument("--sheet", choices=["audit", "review"])
    args = parser.parse_args()
    if args.sheet:
        sources = [p for p, _ in inventory()]
        last = None
        for n, r in enumerate(review(args.sheet), 1):
            p = sources[r["page"]]
            raw = corpus.source(args.root, p)
            ss, i = spans(r, p)
            if args.sheet == "audit":
                if last != (r["page"], r["q"]):
                    print(p["path"].split("content/docs/")[-1], ss[0]["line"])
                last = r["page"], r["q"]
                print(n, corpus.text(raw, ss[i]))
            else:
                texts = [corpus.text(raw, s) for s in ss]
                texts[i] = "⟦" + texts[i] + "⟧"
                print(
                    n,
                    p["path"].split("content/docs/")[-1],
                    ss[0]["line"],
                    " ".join(texts),
                )
        return
    if not args.models or not args.out:
        parser.error("supply both --models and --out for scoring")
    from inference import Model

    model = Model(args.models, "nli")
    records = []
    for _, g in groupby(pool(), key=lambda pair: pair[0]["page"]):
        records.extend(score(list(g), args.root, model))
    paragraphs.write(args.out, records)


if __name__ == "__main__":
    main()
