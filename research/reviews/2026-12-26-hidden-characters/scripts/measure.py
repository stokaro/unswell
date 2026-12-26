#!/usr/bin/env python3
"""Run two builds on the pages of some sets, with every rule on, and compare them page by page.

usage: measure.py <old build> <new build> <jobs jsonl> <cache dir> <work dir> <out jsonl> <set:part,...>

One row per page and use: what the page holds, how many words the new rule
reports for each character, and whether the findings with their places, the
counts, the readings, and the index are the same. A row holds no text.
"""
import collections, concurrent.futures, hashlib, html, json, re, subprocess, sys, unicodedata
from pathlib import Path

RULE = "format.hidden-character"
SHARDS, WORKERS = 12, 3
HYPHENS, DASHES = "\u2010\u2011", "\u2015\u2e3a\u2e3b\ufe58"
VISIBLE = {0x6DD, 0x70F, 0x890, 0x891, 0x8E2, 0x110BD, 0x110CD, *range(0x600, 0x606), *range(0xFFF9, 0xFFFC), *range(0x13430, 0x13440)}
OTHER = {0x34F, 0x115F, 0x1160, 0x17B4, 0x17B5, 0x2065, 0x3164, 0xFFA0, *range(0x180B, 0x1810), *range(0xFE00, 0xFE10), *range(0xFFF0, 0xFFF9), *range(0xE0000, 0xE1000)}


def key(job):
    return hashlib.sha256(f"{job['repository']}|{job['ref']}|{job['path']}".encode()).hexdigest()[:24]


def character(c):
    """The kind of a character that the new build reads in another way, or None. The tables are those of Python, not of the engine."""
    if c in HYPHENS or c in DASHES:
        return "hyphen" if c in HYPHENS else "dash"
    if ord(c) in OTHER or (unicodedata.category(c) == "Cf" and ord(c) not in VISIBLE):
        return f"U+{ord(c):04X}"
    return None


def holds(data):
    """The kinds in the bytes of a page, also where a character reference or an escape of a literal spells one."""
    text = data.decode("utf-8", "replace")
    text = html.unescape(text) if "&" in text else text
    text = re.sub(r"\\u([0-9A-Fa-f]{4})|\\U([0-9A-Fa-f]{8})|\\x\{?([0-9A-Fa-f]{2,6})\}?", lambda m: chr(min(int(next(filter(None, m.groups())), 16), 0x10FFFF)), text)
    text = re.sub(r"(?:[\x80-\xff]){2,4}", lambda m: m.group() + m.group().encode("latin-1").decode("utf-8", "ignore"), text)
    return dict(sorted(collections.Counter(filter(None, map(character, text))).items()))


def policy(build, target):
    lines = subprocess.run([build, "rules", "list"], capture_output=True, text=True, check=True).stdout.splitlines()
    ids = [line.split()[0] for line in lines if "." in line.split()[0]]
    target.write_text("version: 1\nextends: [builtin:technical-v1]\nrules:\n" + "".join(f"  {i}: {{enabled: true}}\n" for i in ids if i != "policy.banned-phrases"))


def run(build, label, shard, work):
    report = work / f"{label}-{shard.name}.json"
    if label != "old" or not report.exists():
        done = subprocess.run([build, "check", str(shard), "--project-root", str(work), "--config", str(work / f"{label}.yaml"), "--no-gate",
                               "--timeout", "10m", "--jobs", "1", "--report", f"json:{report}"], capture_output=True, text=True)
        if not report.exists():
            sys.exit(f"{label} {shard}: {done.returncode} {done.stderr[-600:]}")
    return json.loads(report.read_text())


def reading(entry):
    """What the bar compares: findings of the other rules with their places, counts, readings, and index."""
    findings = [[f["rule_id"], f["severity"], f["message"], [[s["span"], s["segments"]] for s in [f["primary"], *(f.get("related") or [])]], f["evidence"]["metrics"]]
                for f in entry["findings"] if f["rule_id"] != RULE]
    d = entry["document"]
    return {"findings": sorted(findings, key=json.dumps), "counts": [d["prose_words"], d["blocks"], d["sentences"]], "index": d.get("ai_sounding")}


def short(state):
    index = state["index"] or {}
    return {"findings": dict(sorted(collections.Counter(f[0] for f in state["findings"]).items())), "words": state["counts"][0], "blocks": state["counts"][1],
            "sentences": state["counts"][2], "index": index.get("index"), "readings": index.get("readings"),
            "signals": {s["name"]: s["count"] for s in index.get("signals") or []}}


def main():
    old, new, jobs, cache, work, out, wanted = sys.argv[1:8]
    wanted, work = {tuple(item.split(":")) for item in wanted.split(",")}, Path(work)
    work.mkdir(parents=True, exist_ok=True)
    rows = [job for job in map(json.loads, open(jobs)) if (job["set"], job["part"]) in wanted]
    pages = {}
    for job in rows:
        path, suffix = Path(cache) / f"{key(job)}.txt", Path(job["path"]).suffix.lower()
        if path.exists():
            pages[key(job)] = (path, suffix if job["set"] == "repository" or suffix == ".mdx" else ".md")
    shards = [work / f"shard{n}" for n in range(SHARDS)]
    for number, (name, (path, suffix)) in enumerate(sorted(pages.items())):
        shards[number % SHARDS].mkdir(exist_ok=True)
        (shards[number % SHARDS] / (name + suffix)).write_bytes(path.read_bytes())
    policy(old, work / "old.yaml"); policy(new, work / "new.yaml")
    view = {"old": {}, "new": {}}
    with concurrent.futures.ThreadPoolExecutor(WORKERS) as pool:
        tasks = {(label, shard): pool.submit(run, build, label, shard, work) for shard in shards for label, build in (("old", old), ("new", new))}
        for (label, _), task in tasks.items():
            result = task.result()
            for item in result["documents"]:
                view[label][Path(item["name"]).stem] = {"document": item, "findings": []}
            for finding in result["findings"]:
                view[label][Path(finding["primary"]["path"]).stem]["findings"].append(finding)
    states = collections.Counter()
    with open(out, "w") as target:
        for job in rows:
            name = key(job)
            row = {k: job[k] for k in ("set", "part", "side", "id", "english") if k in job}
            before, after = view["old"].get(name), view["new"].get(name)
            row["state"] = "missing" if name not in pages else "read" if before and after else "unread"
            if row["state"] == "read":
                row["holds"] = holds(pages[name][0].read_bytes())
                a, b = reading(before), reading(after)
                row["same"] = a == b
                row["reported"] = dict(sorted(collections.Counter(code for f in after["findings"] if f["rule_id"] == RULE
                                                                  for code in sorted(set(re.findall(r"U\+[0-9A-F]{4,6}", f["message"])))).items()))
                if not row["same"]:
                    row["old"], row["new"] = short(a), short(b)
            states[row["state"], bool(row.get("holds")), row.get("same")] += 1
            target.write(json.dumps(row, sort_keys=True) + "\n")
    print(dict(states))


if __name__ == "__main__":
    main()
