"""Show the most similar pairs in one local document for editorial review."""

import argparse
from pathlib import Path

from corpus import FIELDS, double_hit, extract, sha, text, top
from distant import distant
from endings import endings
from inference import Model, rank


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    parser.add_argument("--binary", required=True, type=Path)
    parser.add_argument("--models", required=True, type=Path)
    parser.add_argument("--method", choices=FIELDS, default="forward")
    parser.add_argument(
        "--mode", choices=("nearby", "distant", "ending"), default="nearby"
    )
    parser.add_argument("--limit", type=int, default=3)
    parser.add_argument(
        "--low", action="store_true", help="Require Jaccard at most 0.30 in nearby mode"
    )
    args = parser.parse_args()
    if args.limit < 1:
        parser.error("limit must be positive")
    path = args.file.resolve()
    raw = path.read_bytes()
    doc = extract(
        args.binary, path.parent, {"id": 0, "path": path.name, "sha256": sha(raw)}
    )
    if doc["status"] != "ok":
        parser.error("incomplete Unswell report")
    embed, nli = Model(args.models, "embed"), Model(args.models, "nli")
    if args.mode == "ending":
        page = endings(doc, raw, embed, nli)
    else:
        page = rank(doc, raw, embed, nli)
        if args.mode == "distant":
            page = distant(page, raw, embed, nli)
    locs = {s["id"]: s for s in doc["sentences"]}
    pairs = top(page["pool"], args.method, args.low, args.limit)
    noun = "candidate" if len(pairs) == 1 else "candidates"
    print(
        f"{len(pairs)} {noun} for review. Check surrounding conditions before editing."
    )
    for p in pairs:
        print(
            f"\n{args.method} {p[args.method]:.4f}   Jaccard {p['words']:.4f}   profile match {double_hit(doc, p)}"
        )
        for side in ("a", "b"):
            s = locs[p[side]]
            print(
                f"{side.upper()} {path.name}:{s['line']} [{s['a']},{s['b']})  {text(raw, s)}"
            )


if __name__ == "__main__":
    main()
