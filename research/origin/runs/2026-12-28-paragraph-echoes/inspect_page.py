"""Show the premise and closing sentence of a local Markdown paragraph."""

import argparse
from pathlib import Path

from paragraphs import METHODS, corpus, extract, group
from score import score
from sheet import passage


def main():
    from inference import Model

    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("file", type=Path)
    cli.add_argument("--binary", type=Path, required=True)
    cli.add_argument("--models", type=Path, required=True)
    cli.add_argument("--method", choices=METHODS, default="prefix")
    cli.add_argument("--limit", type=int, default=3)
    args = cli.parse_args()
    if args.limit < 1:
        cli.error("limit must be positive")
    path = args.file.resolve()
    src = corpus.extract(
        args.binary,
        path.parent,
        {"id": 0, "path": path.name, "sha256": corpus.sha(path.read_bytes())},
    )
    if src["status"] != "ok":
        cli.error("incomplete document")
    raw, spans = extract(args.binary, path.parent, src)
    page = {"paragraphs": list(group(src, raw, spans, set()))}
    score(page, src, raw, Model(args.models, "embed"), Model(args.models, "nli"))
    eligible = [
        r
        for r in page["paragraphs"]
        if r["status"] == "scored" and (args.method != "short" or r["old"])
    ]
    field = "adjacent" if args.method == "short" else args.method
    print(f"Eligible paragraphs for {args.method} in {path.name} = {len(eligible)}")
    for r in sorted(eligible, key=lambda v: (-v[field], v["q"]))[: args.limit]:
        last = next(s for s in src["sentences"] if s["id"] == r["ids"][-1])
        lines = passage(src, raw, r)
        print(
            f"\n{path.name}:{last['line']}  [{last['a']},{last['b']})  score {r[field]:.4f}"
        )
        print("Context  ", *lines[:-1])
        print("Closing  ", lines[-1])


if __name__ == "__main__":
    main()
