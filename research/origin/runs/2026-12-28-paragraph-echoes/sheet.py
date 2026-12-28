"""Read the complete paragraphs in review order without rank, group or scores."""

import argparse
from pathlib import Path

from paragraphs import HERE, archive, blind, candidates, corpus, read


def passage(src, raw, r):
    loc = {s["id"]: s for s in src["sentences"]}
    first = loc[r["ids"][0]]
    last = loc[r["ids"][-1]]
    if first["a"] != r["a"] or last["b"] != r["b"]:
        raise ValueError("review span drift")
    return [corpus.text(raw, loc[i]) for i in r["ids"]]


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--root", type=Path, required=True)
    cli.add_argument("--data", type=Path, default=HERE / "scored.gz")
    cli.add_argument("--context", type=int, default=120)
    cli.add_argument(
        "--audit", action="store_true", help="Print only the remaining reserved review"
    )
    cli.add_argument("items", type=int, nargs="*")
    args = cli.parse_args()
    pages = archive()
    if args.context < 0:
        cli.error("context must be nonnegative")
    from audit import remaining

    selector = remaining if args.audit else blind
    for item, r in enumerate(selector(candidates(read(args.data))), 1):
        if args.items and item not in args.items:
            continue
        src = pages[r["page"]]
        raw = corpus.source(args.root, src)
        prev = raw[max(0, r["a"] - args.context) : r["a"]].decode(errors="ignore")
        post = raw[r["b"] : r["b"] + args.context].decode(errors="ignore")
        lines = passage(src, raw, r)
        print(
            f"{item:03}",
            "[" + " ".join(prev.split()) + "]",
            *lines[:-1],
            "⇒",
            lines[-1],
            "[" + " ".join(post.split()) + "]",
        )


if __name__ == "__main__":
    main()
