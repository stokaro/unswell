"""One removable reminder per page outside the original matched pairs."""

import argparse
import gzip
import json
import re
from hashlib import sha256
from pathlib import Path

from collect import collect
from material import CONTRAST, HERE, paragraphs, prior_draw, remaining_inputs
from select_rows import context, overlap

LEAD = re.compile(
    rb"""(?:
        remember\s+that |
        (?:keep|bear)\s+in\s+mind(?:\s+that|,) |
        it(?:\s+is|(?:'|\xe2\x80\x99)s)\s+(?:
            (?:important|essential|crucial|useful|helpful)\s+to\s+
            (?:note|know|understand|remember)|worth\s+noting
        )\s+that
    )\s+""",
    re.IGNORECASE | re.VERBOSE,
)
FILE = HERE / "prefix.gz"


def candidates(p, raw):
    if sha256(raw).hexdigest() != p["sha256"]:
        raise ValueError("wrong bytes")
    for sid, a, b, _ in p.get("ss", []):
        m = LEAD.match(raw, a, b)
        if not m or not raw[a:b].endswith(b"."):
            continue
        end = m.end()
        if len(raw[end:b].split()) < 4:
            continue
        if any(overlap(a, end, *s[:2]) for s in p["excluded"] + p["findings"]):
            continue
        yield {
            "a": a,
            "b": b,
            "sid": sid,
            "end": end + 1 if 97 <= raw[end] <= 122 else end,
            "replacement": chr(raw[end] - 32) if 97 <= raw[end] <= 122 else "",
            "line": raw.count(b"\n", 0, a) + 1,
            "digest": sha256(raw[a:b]).hexdigest(),
        }


def records(binary, cache):
    old = paragraphs.read(CONTRAST / "remaining.jsonl.gz")
    seen = {p["sha256"] for p, _, _ in prior_draw(old)}
    pending = []
    for i, ((r, raw), p) in enumerate(zip(remaining_inputs(cache), old, strict=True)):
        if r["sha256"] != p["sha256"]:
            raise ValueError("inventory changed")
        if r["sha256"] in seen or not LEAD.search(raw):
            continue
        pending.append((dict(r, id=i), raw, None, set()))
    data = []
    for offset in range(0, len(pending), 16):
        batch = pending[offset : offset + 16]
        for (r, raw, _, _), p in zip(batch, collect(binary, batch), strict=True):
            marks = list(candidates(p, raw))
            data.append(dict(r, status=p["status"], marks=marks))
    return {"remaining": len(old) - len(seen), "pages": data}


def draw(data):
    pool = [(p, p["marks"][0]) for p in data["pages"] if p["marks"]]
    return sorted(
        pool, key=lambda e: sha256(("lead1/" + e[0]["sha256"]).encode()).digest()
    )[:40]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("binary", "cache", "ptah", "stage"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    data = records(args.binary, args.cache)
    data["ptah"] = []
    for p, r in zip(
        paragraphs.read(args.stage)[:182], paragraphs.archive(), strict=True
    ):
        raw = (args.ptah / r["path"]).read_bytes()
        for m in candidates(p, raw):
            data["ptah"].append(dict(m, page=p["id"]))
    if args.write:
        with FILE.open("xb") as f:
            f.write(
                gzip.compress(
                    json.dumps(data, sort_keys=True, separators=(",", ":")).encode(),
                    mtime=0,
                )
            )
    if data != json.loads(gzip.decompress(FILE.read_bytes())):
        raise ValueError("prefix results changed")
    for i, (p, m) in enumerate(draw(data), 1):
        raw = (args.cache / p["sha256"]).read_bytes()
        left, t, right = context((p, m), raw)
        suggestion = m["replacement"] + raw[m["end"] : m["b"]].decode()
        print(
            i,
            left[-94:],
            ">>",
            t,
            "<<",
            right[:60],
            " // ",
            " ".join(suggestion.split())[:35],
        )


if __name__ == "__main__":
    main()
