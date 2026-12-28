"""Read the pinned Ptah pages and gather original sentence coordinates through the CLI."""

import csv
import hashlib
import json
import re
import subprocess
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = "docs/site/src/content/docs/"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def inventory():
    with (HERE.parent / "2026-12-27-wording-highlights/pages.csv").open(
        encoding="utf-8", newline=""
    ) as f:
        rows = [r for r in csv.DictReader(f) if r["id"].startswith("current/")]
    if len(rows) != 182 or len({r["sha256"] for r in rows}) != 182:
        raise ValueError("unexpected inventory")
    for d in rows:
        d["path"] = d["id"].removeprefix("current/")
        d["split"] = "dev" if d["path"].startswith(BASE + "atlas/") else "rank"
    eligible = [
        r
        for r in rows
        if r["split"] == "rank"
        and r["status"] == "available"
        and 200 <= int(r["words"]) <= 500
    ]
    for r in sorted(eligible, key=lambda a: sha(("meaning1/" + a["sha256"]).encode()))[
        :8
    ]:
        r["split"] = "read"
    for i, r in enumerate(rows):
        yield {
            "id": i,
            "split": r["split"],
            "path": r["path"],
            "sha256": r["sha256"],
            "url": r["source"],
        }


def source(root, r):
    raw = (root / r["path"]).read_bytes()
    if sha(raw) != r["sha256"]:
        raise ValueError(r["path"])
    return raw


def extract(binary, root, r):
    raw = source(root, r)
    with tempfile.TemporaryDirectory() as td:
        target = Path(td) / "report.json"
        cmd = [
            str(binary.resolve()),
            "check",
            "--profile",
            "technical",
            "--project-root",
            str(root.resolve()),
            "--no-gate",
            "--report",
            "json:" + str(target),
            str((root / r["path"]).resolve()),
        ]
        p = subprocess.run(cmd, capture_output=True, timeout=100, check=False)
        if not target.is_file():
            raise RuntimeError(p.stderr.decode()[-500:])
        out = json.loads(target.read_bytes())
        if out["status"] != "complete" or out["errors"] or p.returncode:
            if not out["errors"] and p.returncode:
                raise RuntimeError(p.stderr.decode()[-500:])
            return {**r, "status": "incomplete"}
    (doc,) = out["documents"]
    if doc["source_hash"] != r["sha256"]:
        raise ValueError("CLI digest mismatch")
    sentences = []
    for a in out["assessments"]:
        if a["scope"] != "sentence" or a["status"] != "available":
            continue
        lo, hi = a["span"]["start"], a["span"]["end"]
        if not 0 <= lo < hi <= len(raw):
            raise ValueError("bad offsets")
        raw[lo:hi].decode()
        sentences.append(
            {
                "id": a["unit_id"],
                "a": lo,
                "b": hi,
                "words": a["words"],
                "line": 1 + raw.count(b"\n", 0, lo),
            }
        )
    repetition = []
    for f in out["findings"]:
        if f["rule_id"].startswith("repetition."):
            repetition.append(
                {
                    "rule": f["rule_id"],
                    "ranges": [
                        s["span"] for s in [f["primary"], *f.get("related", [])]
                    ],
                }
            )
    return {
        **r,
        "status": "ok",
        "words": doc["prose_words"],
        "sentences": sentences,
        "repetition": repetition,
    }


def text(raw, s):
    return " ".join(raw[s["a"] : s["b"]].decode().split())


STOP_AT = re.compile(rb"(?m)^[ \t]*(?:#{1,6}\s|`{3,}|~{3,})")
FIELDS = ("words", "vector", "forward", "both")


def prose(raw, s):
    line = raw[raw.rfind(b"\n", 0, s["a"]) + 1 : s["b"]].strip()
    if (
        not 5 <= s["words"] <= 65
        or line.startswith((b"#", b"|", b":::"))
        or line.count(b"|") >= 2
    ):
        return None
    t = text(raw, s)
    if t.endswith(("?", ":")) or re.fullmatch(r"<[^>]*>", t):
        return None
    t = re.sub(r"!?\[([^\]]+)\]\([^)]*\)", r"\1", t)
    return t.strip()


def tokens(t):
    return re.findall(r"\w+", t.lower())


def overlap(a, b):
    x, y = set(a), set(b)
    return len(x & y) / len(x | y) if x or y else 0.0


def nearby(raw, sentences, usable):
    for i, s in enumerate(sentences):
        left = s["id"]
        if left not in usable:
            continue
        for t in sentences[i + 1 : i + 7]:
            right = t["id"]
            if right - left > 6 or t["a"] - s["b"] > 1800:
                break
            if STOP_AT.search(raw[s["b"] : t["a"]]):
                break
            if right not in usable or usable[left] == usable[right]:
                continue
            yield left, right, overlap(usable[left], usable[right])


def top(pairs, field, low, limit):
    return sorted(
        (p for p in pairs if not low or p["words"] <= 0.30),
        key=lambda p: (-p[field], p["id"], p["a"], p["b"]),
    )[:limit]


def key(p):
    return (p["id"], p["a"], p["b"])


def shortlist(pairs):
    return sorted(
        {
            key(p): p
            for low in (False, True)
            for field in FIELDS[:2]
            for p in top(pairs, field, low, 12)
        }.values(),
        key=key,
    )


def selections(pages):
    for low in (False, True):
        for field in FIELDS:
            best = [
                p
                for row in pages
                if row["split"] == "rank" and row["status"] == "ok"
                for p in top(row["pool"], field, low, 1)
            ]
            yield ("low" if low else "all", field), top(best, field, low, 20)


def review_order(pages):
    pairs = {key(p): p for _, rows in selections(pages) for p in rows}
    return sorted(
        pairs.values(),
        key=lambda p: sha(("blind1/" + "/".join(map(str, key(p)))).encode()),
    )


def double_hit(row, pair):
    by_id = {s["id"]: s for s in row["sentences"]}
    ss = [by_id[pair[k]] for k in ("a", "b")]
    return any(
        all(
            any(
                max(s["a"], loc["start"]) < min(s["b"], loc["end"])
                for loc in f["ranges"]
            )
            for s in ss
        )
        for f in row["repetition"]
    )


def rows(name):
    with (HERE / name).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))
