"""Extract marker and sentence ranges using the original Unswell parser."""

import json
import subprocess
import tempfile
from collections import defaultdict
from pathlib import Path

RULE = "syntax.paired-contrast-density"


def run(binary, paths, policy, output):
    cmd = [
        str(binary.resolve()),
        "check",
        "--project-root",
        str(policy.parent),
        "--config",
        str(policy),
        "--no-gate",
        "--report",
        "json:" + str(output),
        *map(str, paths),
    ]
    p = subprocess.run(cmd, capture_output=True, timeout=120, check=False)
    if not output.is_file():
        raise RuntimeError(p.stderr.decode()[-500:])
    report = json.loads(output.read_bytes())
    if p.returncode and not report["errors"]:
        raise RuntimeError(p.stderr.decode()[-500:])
    return report


def location(o):
    return o["spans"][0]["start"], o["spans"][-1]["end"]


def read(report, raws):
    spans = defaultdict(dict)
    events = defaultdict(list)
    for a in report["assessments"]:
        if a["scope"] == "sentence":
            spans[a["path"]][a["unit_id"]] = a["span"]
    for f in report["findings"]:
        if f["rule_id"] == RULE:
            events[f["primary"]["path"]].append(f["evidence"])
    if (
        report["status"] != "complete"
        or report["errors"]
        or len(report["documents"]) != len(raws)
    ):
        raise ValueError("incomplete")
    bypath = {}
    for d in report["documents"]:
        path = d["name"]
        data = raws[path]
        ss = spans[path]
        if d["prose_words"] == 0:
            raise ValueError("no prose words")
        excluded = [
            (b["span"]["start"], b["span"]["end"]) for b in d.get("excluded", [])
        ]
        groups = []
        for e in events[path]:
            n = e["metrics"][0]["value"]
            group = []
            for o in e["occurrences"]:
                i = o["sentence_id"]
                start, end = location(o)
                if i not in ss:
                    raise ValueError("unassessed marker")
                lo, hi = ss[i]["start"], ss[i]["end"]
                if not (0 <= lo <= start < end <= hi <= len(data)):
                    raise RuntimeError("unmapped marker")
                group.append(
                    {
                        "start": start,
                        "end": end,
                        "lo": lo,
                        "hi": hi,
                        "sentence": i,
                        "block": o["block_id"],
                    }
                )
            groups.append((n, group))
        bypath[path] = (d["source_hash"], d["prose_words"], ss, excluded, groups)
    return bypath


def batch(binary, items):
    """Retry incomplete batches one page at a time to isolate exclusions."""
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp)
        bodies = {}
        for i, (r, data) in enumerate(items):
            path = str(i) + (".mdx" if r["url"].endswith(".mdx") else ".md")
            (base / path).write_bytes(data)
            bodies[path] = data
        policy = base / "config.yaml"
        views = []
        for k in (0, 1):
            policy.write_text(
                "version: 1\nrules:\n  "
                + RULE
                + ":\n    enabled: true\n    parameters: {allowed_occurrences: "
                + str(k)
                + "}\n"
            )
            report = run(
                binary, [base / s for s in bodies], policy, base / f"report{k}.json"
            )
            try:
                views.append(read(report, bodies))
            except ValueError as exc:
                if len(items) > 1:
                    mid = len(items) // 2
                    yield from batch(binary, items[:mid])
                    yield from batch(binary, items[mid:])
                else:
                    yield items[0], {"status": str(exc)}, None
                return
    for (r, raw), path in zip(items, bodies):
        digest, words, ss, excluded, groups = views[0][path]
        check = views[1][path]
        if digest != r["sha256"] or check[:4] != (digest, words, ss, excluded):
            raise RuntimeError("source or assessment mismatch")
        if [g for g in groups if g[0] > 1] != check[4]:
            raise RuntimeError("baseline groups differ")
        yield (
            (r, raw),
            {"status": "ok", "words": words, "notes": len(check[4])},
            (ss, excluded, groups),
        )


def scan(binary, inputs):
    chunk = []
    for item in inputs:
        chunk.append(item)
        if len(chunk) == 20:
            yield from batch(binary, chunk)
            chunk = []
    if chunk:
        yield from batch(binary, chunk)
