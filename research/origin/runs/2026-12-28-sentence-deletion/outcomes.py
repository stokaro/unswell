"""Reconcile reviewed intervals, method overlap and coverage without model files."""

from collections import Counter

from omit import assign, omission
from pages import HERE, inventory, paragraphs, table
from ranking import BUDGET, RESULT, candidates, key, rankings, review, spans

LABELS = {"cut", "risk", "help", "fact", "link", "uncertain"}


def validate(pages):
    sources, seen = zip(*inventory(), strict=True)
    split = [
        {"id": s["id"], "part": s["part"], "groups": p["groups"]}
        for p, s in zip(pages, sources, strict=True)
    ]
    # Restore the pre-tokenization pool for the page draw.
    for p in split:
        p["groups"] = [
            {**g, "status": "ready"} if g["status"] == "length" else g
            for g in p["groups"]
        ]
    assign(split, sources)
    for p, original, mask, expected in zip(pages, sources, seen, split, strict=True):
        if (p["id"], p["part"]) != (original["id"], expected["part"]):
            raise ValueError("page or partition mismatch")
        if p["part"] not in BUDGET:
            continue
        taken = set()
        for g in p["groups"]:
            if g["status"] != "ready":
                if "rows" in g:
                    raise ValueError("ineligible scores")
                continue
            if (mask | taken).intersection(g["ids"]) or [
                s["id"] for s in g["rows"]
            ] != g["ids"]:
                raise ValueError("repeated, exposed or missing deletion")
            taken.update(g["ids"])
            for r in g["rows"]:
                if not (
                    0 <= r["support"] <= 1
                    and -1 <= r["sim"] <= 1
                    and r["new"] >= 0
                    and r["block"] in ("", "detail", "reference")
                ):
                    raise ValueError("invalid score")
    return sources


def check(n, r, d, p):
    ss, i = spans(r, p)
    a, b = omission(ss, i)
    fields = ("item", "page", "paragraph", "sentence", "start", "end")
    if (
        [int(d[k]) for k in fields] != [n, p["id"], r["q"], r["id"], a, b]
        or d["label"] not in LABELS
        or not d["reason"].strip()
    ):
        raise ValueError(f"review mismatch {key(r)}")
    return ss[i]


def annotated(pages, p, s, d):
    old = [
        rule for a, b, rule in pages[p["id"]]["findings"] if s["a"] < b and a < s["b"]
    ]
    return {**d, "old": old, "url": p["url"] + "#L" + str(s["line"])}


def decisions(pages):
    sources = validate(pages)
    orders = review(pages)
    for name in ("review", "audit"):
        seq = [r for r in orders if (r["part"] == "audit") == (name == "audit")]
        data = table(HERE / (name + ".tsv"))
        for n, (r, d) in enumerate(zip(seq, data, strict=True), 1):
            p = sources[r["page"]]
            s = check(n, r, d, p)
            yield r, annotated(pages, p, s, d)


def position(r):
    if r["id"] == r["ids"][0]:
        return "first"
    return "last" if r["id"] == r["ids"][-1] else "middle"


def main():
    pages = paragraphs.read(RESULT)
    rows = list(decisions(pages))
    labels = {key(r): d for r, d in rows}
    if len(labels) != len(rows):
        raise ValueError("duplicate decision")
    print("pages", Counter(p["part"] for p in pages))
    for part in BUDGET:
        pool = list(candidates(pages, part))
        chosen = [(r, d) for r, d in rows if r["part"] == part]
        print(
            part,
            "pool",
            len(pool),
            "pages",
            len({r["page"] for r in pool}),
            "paragraphs",
            len({(r["page"], r["q"]) for r in pool}),
            "positions",
            Counter(map(position, pool)),
        )
        print("blocks", Counter(r["block"] for r in pool))
        print(
            "reviewed",
            len(chosen),
            "pages",
            len({r["page"] for r, _ in chosen}),
            "positions",
            Counter(position(r) for r, _ in chosen),
            "labels",
            Counter(d["label"] for _, d in chosen),
        )
        print("technical overlap", Counter(d["label"] for _, d in chosen if d["old"]))
        union = set()
        for group, method, items in rankings(pages):
            if group != part:
                continue
            union.update(map(key, items))
            print(method, len(items), Counter(labels[key(r)]["label"] for r in items))
        print(
            "union", len(union), "cuts", sum(labels[k]["label"] == "cut" for k in union)
        )
        for r, d in chosen:
            if d["label"] != "cut":
                continue
            print(d["item"], d["url"], position(r), d["old"], "guard", r["block"])
            print(
                "  rank in list",
                [
                    (method, i)
                    for group, method, items in rankings(pages)
                    if group == part
                    for i, x in enumerate(items, 1)
                    if key(x) == key(r)
                ],
            )


if __name__ == "__main__":
    main()
