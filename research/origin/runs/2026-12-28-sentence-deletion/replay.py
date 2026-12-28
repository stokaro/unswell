"""Check single-sentence removals on temporary copies of complete source pages."""

import argparse
import difflib
import tempfile
from pathlib import Path

from pages import HERE, corpus, inventory, table


def replay(binary, root, entry, decision):
    raw = corpus.source(root, entry)
    a, b = int(decision["start"]), int(decision["end"])
    sid = int(decision["sentence"])
    text = raw[:a] + raw[b:]
    remaining = [raw[s["a"] : s["b"]] for s in entry["sentences"] if s["id"] != sid]
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        dest = tmp / entry["path"]
        dest.parent.mkdir(parents=True)
        dest.write_bytes(text)
        result = corpus.extract(binary, tmp, dict(entry, sha256=corpus.sha(text)))
    if result["status"] != "ok":
        raise ValueError(f"incomplete rescan {entry['id']}:{sid}")
    observed = [text[s["a"] : s["b"]] for s in result["sentences"]]
    if remaining != observed:
        raise ValueError(f"changed neighbors {entry['id']}:{sid}")
    return "".join(
        difflib.unified_diff(
            raw.decode().splitlines(True),
            text.decode().splitlines(True),
            fromfile="a/" + entry["path"],
            tofile="b/" + entry["path"],
        )
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--binary", type=Path, required=True)
    parser.add_argument(
        "--sheet", choices=["review", "audit", "openings"], required=True
    )
    parser.add_argument(
        "--show", action="store_true", help="Print a diff for each accepted deletion."
    )
    args = parser.parse_args()
    pages = [p for p, _ in inventory()]
    labels = table(HERE / (args.sheet + ".tsv"))
    for d in labels:
        diff = replay(args.binary, args.root, pages[int(d["page"])], d)
        if args.show and d["label"] == "cut":
            print(d["item"], diff)
    print("Replayed", len(labels), "single deletions")


if __name__ == "__main__":
    main()
