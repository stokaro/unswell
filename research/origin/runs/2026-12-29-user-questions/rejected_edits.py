"""Look up all earlier editorial decisions inside the frozen full passages."""

import argparse
import json
from pathlib import Path
from urllib.request import ProxyHandler, build_opener

from trial import HERE, answer, bank, bounds, corpus, digest, load, prompt, table, trim

FILES = {
    "2026-12-28-sentence-deletion": ["audit", "review", "openings"],
    "2026-12-29-claim-evidence": ["audit", "review"],
}


def history():
    pages = list(corpus.inventory())
    for directory, files in FILES.items():
        for name in files:
            for r in table(HERE.parent / directory / (name + ".tsv")):
                path = pages[int(r["page"])]["path"].removeprefix(corpus.BASE)
                yield directory, name, r, path


def matched(pages):
    tasks = bank()
    for study, file, r, path in history():
        a, b = int(r["start"]), int(r["end"])
        for k, q in tasks.items():
            if q["status"] != "full" or q["page"] != path:
                continue
            raw = pages[path]
            lo, hi = bounds(raw, q["lines"])
            if a < hi and b > lo:
                if study != "2026-12-28-sentence-deletion" or file != "review":
                    raise ValueError("unexpected study overlap")
                text = " ".join(trim(raw, [(a, b)], lo, hi).split())
                yield k, "R" + r["item"], prompt(q["question"], text)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    opener = build_opener(ProxyHandler({}))
    with args.out.open("x") as out:
        for k, arm, text in matched(load(args.root)):
            r = {"id": k, "arm": arm, "prompt": digest(text)} | answer(opener, text)
            print(json.dumps(r, ensure_ascii=False), file=out, flush=True)


if __name__ == "__main__":
    main()
