#!/usr/bin/env python3
"""Recount the record of hidden characters.

usage: verify.py [--write]

The record holds no text. Its data are, for each page and use, the characters of the change that the page holds, how
many of its words `format.hidden-character` reports for each character, and whether the build before the change and
the build after it give the same findings, counts, readings, and index. This program recounts every number of
results.json and of RESULTS.md from those data and fails when one of them differs, when a row is malformed, or when a
file is not the one that files.sha256 names. With --write it writes results.json, RESULTS.md, and files.sha256 again.
"""
import gzip
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FILES = ("data/pages.jsonl.gz", "first-reading.json")
RULE = "format.hidden-character"

# The sets of pages: each part with its sides and the number of rows of a side.
SETS = {
    "readme": {"human": {"page": 566}},
    "documentation": {"development": {"page": 60}, "test": {"page": 61}},
    "cleanup": {"development": {"before": 959, "after": 959}, "test": {"before": 597, "after": 597}},
    "web-edit": {"all": {"before": 153, "after": 153}},
    "repository": {"tracked": {"page": 2905}},
}
# The sets that bar H is read on, and its limit: the share of ADR 0058 for a rule that ships on.
HUMAN = (("readme", "human"), ("documentation", "test"))
QUIET = 0.05
STATES = ("read", "missing", "unread")
KIND = re.compile(r"hyphen|dash|U\+[0-9A-F]{4,6}")
RESULT = {"findings", "words", "blocks", "sentences", "index", "readings", "signals"}


class Malformed(Exception):
    """A row of the data, or the record around it, is not what the record says it is."""


def fail(message):
    raise Malformed(message)


def read(root):
    path = root / FILES[0]
    if not path.exists():
        fail(f"missing data file: {path.name}")
    with gzip.open(path, "rt", encoding="utf-8") as handle:
        return [json.loads(line) for line in handle if line.strip()]


def counted(value, pattern=KIND):
    return isinstance(value, dict) and all(pattern.fullmatch(k) and isinstance(n, int) and not isinstance(n, bool) and n > 0 for k, n in value.items())


def check_row(row, seen):
    key = (row.get("set"), row.get("part"), row.get("side"), row.get("id"))
    if row.get("side") not in SETS.get(key[0], {}).get(key[1], {}):
        fail(f"unknown set, part, or side: {key}")
    if key in seen or not re.fullmatch(r"(?:pr-)?[0-9a-f]{12,16}", str(key[3])):
        fail(f"a page is listed twice or has no id: {key}")
    seen.add(key)
    fields = {"set", "part", "side", "id", "state"} | ({"english"} if row["set"] == "cleanup" else set())
    if row.get("state") not in STATES:
        fail(f"unknown state of {key}")
    if row["state"] == "read":
        fields |= {"holds", "same", "reported"}
        if not isinstance(row.get("same"), bool) or not counted(row.get("holds")) or not counted(row.get("reported")):
            fail(f"counts of {key}")
        if not row["same"]:
            fields |= {"old", "new"}
            if set(row.get("old") or {}) != RESULT or set(row.get("new") or {}) != RESULT:
                fail(f"the two results of {key}")
    if set(row) != fields:
        fail(f"the row of {key} has other fields: {sorted(row)}")


def share(hits, total):
    return {"count": hits, "of": total, "share": round(hits / total, 4) if total else 0.0}


def cell_of(rows):
    """What the two builds give on one side of a part."""
    done = [row for row in rows if row["state"] == "read"]
    plain, holding = [row for row in done if not row["holds"]], [row for row in done if row["holds"]]
    moved = [row for row in holding if not row["same"]]
    return {
        "pages": len(rows), "read": len(done), "missing": sum(row["state"] == "missing" for row in rows), "unread": sum(row["state"] == "unread" for row in rows),
        "plain": len(plain), "plain_moved": sum(not row["same"] for row in plain),
        "holding": len(holding), "places_only": sum(row["old"] == row["new"] for row in moved), "result_moved": sum(row["old"] != row["new"] for row in moved),
        "reported": share(sum(bool(row["reported"]) for row in done), len(done)),
        "characters": {kind: sum(kind in row["reported"] for row in done) for kind in sorted({kind for row in done for kind in row["reported"]})},
    }


def bars(cells):
    rows = []
    for name, part in HUMAN:
        found = cells[f"{name}/{part}/page"]
        worst = share(found["reported"]["count"] + found["missing"] + found["unread"], found["pages"])
        rows.append({"bar": f"H. quiet on {name}", "value": found["reported"], "worst": worst, "limit": QUIET, "holds": worst["count"] <= QUIET * worst["of"]})
    value = share(sum(cell["plain_moved"] for cell in cells.values()), sum(cell["plain"] for cell in cells.values()))
    rows.append({"bar": "S. pages without such a character that move", "value": value, "limit": 0, "holds": value["count"] == 0})
    return rows


def results(root=ROOT):
    rows, seen, cells = read(root), set(), {}
    for row in rows:
        check_row(row, seen)
    for name, parts in SETS.items():
        for part, sides in parts.items():
            for side, expected in sides.items():
                found = [row for row in rows if (row["set"], row["part"], row["side"]) == (name, part, side)]
                if len(found) != expected:
                    fail(f"{name} {part} {side} has {len(found)} rows, and the record says {expected}")
                cells[f"{name}/{part}/{side}"] = cell_of(found)
    pages = [row for row in rows if row["set"] != "repository" and row["state"] == "read" and not row["same"] and row["old"] != row["new"]]
    listed = [{"page": "/".join(row[k] for k in ("set", "part", "side", "id")), "holds": row["holds"],
               "changed": {k: [row["old"][k], row["new"][k]] for k in sorted(RESULT) if row["old"][k] != row["new"][k]}} for row in pages]
    held = bars(cells)
    return {"rule": RULE, "bars": held, "bars_held": sum(bar["holds"] for bar in held), "bars_total": len(held), "sets": cells,
            "moved_pages": sorted(listed, key=lambda item: item["page"])}


def digests(root):
    return "".join(f"{hashlib.sha256((root / name).read_bytes()).hexdigest()}  {name}\n" for name in FILES)


def encode(result):
    return json.dumps(result, indent=2, sort_keys=True) + "\n"


def main(root=ROOT, write="--write" in sys.argv[1:]):
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import render
    result = results(root)
    first = json.loads((root / FILES[1]).read_text())
    expected = {"results.json": encode(result), "RESULTS.md": render.render(result, first), "files.sha256": digests(root)}
    for name, text in expected.items():
        path = root / name
        if write:
            path.write_text(text)
        elif not path.exists() or path.read_text() != text:
            fail(f"{name} is not what the data give; run verify.py --write and read the difference")
    print(f"hidden characters: {result['bars_held']} of {result['bars_total']} registered bars hold")
    return result


if __name__ == "__main__":
    try:
        main()
    except Malformed as error:
        sys.exit(f"verify: {error}")
