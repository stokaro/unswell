"""List contrast markers and screen decisions for a local Markdown or MDX file."""

import argparse
import hashlib
import json
from pathlib import Path

from contrast import classify, selected
from scan import batch


def inspect(binary, path):
    if path.suffix not in (".md", ".mdx"):
        raise ValueError("Choose a Markdown or MDX file.")
    raw = path.read_bytes()
    source = {"url": str(path), "sha256": hashlib.sha256(raw).hexdigest()}
    [(_, row, detail)] = batch(binary, [(source, raw)])
    if not detail:
        raise ValueError(f"{path} could not be measured ({row['status']}).")
    markers = []
    sentences, excluded, groups = detail
    for m in classify(raw, sentences, excluded, groups):
        lo, hi = m["lo"], m["hi"]
        a, b = m["start"], m["end"]
        context = sentences.get(m["sentence"] - 1)
        markers.append(
            {
                "line": m["line"],
                "bytes": [a, b],
                "selected_by": [k for k, v in selected(m).items() if v],
                "guarded": m["guarded"],
                "shared_words": m["overlap"],
                "previous": raw[context["start"] : context["end"]].decode()
                if context
                else None,
                "sentence": raw[lo:a].decode()
                + "【"
                + raw[a:b].decode()
                + "】"
                + raw[b:hi].decode(),
            }
        )
    return {
        "path": str(path),
        "sha256": source["sha256"],
        "notes": row["notes"],
        "markers": markers,
    }


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--binary", required=True, type=Path)
    cli.add_argument("path", type=Path)
    args = cli.parse_args()
    print(json.dumps(inspect(args.binary, args.path), indent=2, ensure_ascii=False))
