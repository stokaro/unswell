#!/usr/bin/env python3
"""Render the writing requests of stage 2 from the outlines, and group them into batches.

usage: render_stage2.py <gen dir> <style guide md>
"""
import collections, hashlib, json, re, sys
from pathlib import Path

GEN, GUIDE = Path(sys.argv[1]), Path(sys.argv[2]).read_text()
KIND = {"blog": ("a post for the engineering blog of the project", "post", 700),
        "pypi": ("the README of the project", "README", 0),
        "hist": ("the documentation page", "page", 0)}
TASK = """Write %s that the outline below describes.

Title: %s

Use the facts in the outline. Do not add facts that are not in it. Write Markdown: a few section headings, paragraphs, and lists where they fit. Where the outline names a command or code, put a line "[code]" in place of the code block. Write about %d words. Output the %s only, without the title.
%s
===== OUTLINE =====
%s
"""
STYLE = """
Follow this style guide strictly. It comes from another project: apply its rules about wording, sentences, and structure, and ignore what is specific to that project.

===== STYLE GUIDE =====
%s
"""
MODELS = ["haiku", "sonnet", "opus"]


def pick(key):
    return MODELS[int(hashlib.sha256(key.encode()).hexdigest()[:8], 16) % 3]


units, missing = [], 0
for source in json.load(open(GEN / "sources.json")):
    path = GEN / "outline" / f"{source['id']}.md"
    if not path.exists():
        missing += 1
        continue
    bullets = [line for line in path.read_text().splitlines() if re.match(r"^\s*([-*•]|\d+[.)])\s", line)]
    if len(bullets) < 8:
        missing += 1
        continue
    what, noun, fixed = KIND[source["set"]]
    words = fixed or max(250, int(round(source["words"] / 50.0)) * 50)
    variants = ["plain"]
    if source["set"] == "blog" or int(hashlib.sha256(("guided:" + source["id"]).encode()).hexdigest()[:8], 16) % 2 == 0:
        variants.append("guided")
    for variant in variants:
        prompt = TASK % (what, source["title"], words, noun, STYLE % GUIDE if variant == "guided" else "", "\n".join(bullets))
        task = GEN / "task" / f"{source['id']}.{variant}.txt"
        task.write_text(prompt)
        units.append({"id": source["id"], "variant": variant, "model": pick(f"{variant}:{source['id']}"), "task": str(task.resolve()),
                      "out": str((GEN / "out" / f"{source['id']}.{variant}.md").resolve())})
groups = collections.defaultdict(list)
for unit in units:
    groups[unit["model"]].append(unit)
(GEN / "batches" / "s2").mkdir(parents=True, exist_ok=True)
summary = []
for model, items in sorted(groups.items()):
    for start in range(0, len(items), 5):
        name = f"write-{model}-{start // 5:02d}"
        (GEN / "batches" / "s2" / f"{name}.json").write_text(json.dumps([{"task": u["task"], "out": u["out"]} for u in items[start:start + 5]], indent=1))
    summary.append([f"write-{model}", model, (len(items) + 4) // 5, "Write"])
(GEN / "units-stage2.json").write_text(json.dumps(units))
print(len(units), "requests;", missing, "sources without a usable outline")
print(json.dumps(summary))
