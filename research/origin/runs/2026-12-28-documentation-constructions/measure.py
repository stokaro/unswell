"""Recount the archive and optionally remeasure a local cache of public Markdown."""

import gzip
import hashlib
import json
import re
import tarfile
from io import BytesIO
from pathlib import Path

from patterns import measure
from prose import sentences

ROOT = Path(__file__).resolve().parent
V3 = ROOT.parents[2] / "generation/studies/long-prose-v3"


def sha(body):
    return hashlib.sha256(body).hexdigest()


def verified_tar(name, expected):
    path = V3 / name
    if sha(path.read_bytes()) != expected:
        raise ValueError(f"{path} differs from the original study")
    return tarfile.open(fileobj=BytesIO(gzip.decompress(path.read_bytes())), mode="r:")


def controlled():
    """Yield the original task text once and each available complete response."""
    with verified_tar(
        "inputs.tar.gz",
        "af2a668913d3525cbd7cd72e2f2ac5d5a2c7189b76452b6f17b025d17d07942e",
    ) as t:
        tasks = {a["id"]: a for a in json.load(t.extractfile("tasks.json"))["tasks"]}
    for task, row in tasks.items():
        data = row["text"].encode()
        if sha(data) != row["text_sha256"]:
            raise ValueError(f"source mismatch for {task}")
        yield (
            dict(
                task=task,
                repo=row["repository"],
                arm="source",
                model="",
                prompt="",
                source=row["source_id"],
                sha256=sha(data),
            ),
            data,
        )
    with verified_tar(
        "measurements.tar.gz",
        "37e10c5d405f6613dae1d2c0b8f61eef9b3e27350e686a0f6529b6553ddf2b53",
    ) as t:
        for path in sorted(t.getnames()):
            if not path.startswith("analysis/acquisition/controlled/shards/"):
                continue
            for src in json.load(t.extractfile(path))["sources"]:
                (task,) = src["generation_tasks"]
                repo = src["repository"]
                match = re.search(
                    r": (\w+) under prompt (\w+) by (\w+)", src["origin"]["evidence"]
                )
                arm, prompt, model = match.groups()
                name = (
                    "analysis/work/controlled/"
                    + repo.replace("/", "__")
                    + "/"
                    + src["path"]
                )
                data = t.extractfile(name).read()
                if tasks[task]["repository"] != repo or sha(data) != src["sha256"]:
                    raise ValueError(f"response mismatch for {task}")
                yield (
                    dict(
                        task=task,
                        repo=repo,
                        arm=arm,
                        model=model,
                        prompt=prompt,
                        source=src["reference"],
                        sha256=sha(data),
                    ),
                    data,
                )


def score(data):
    return measure(list(sentences(data.decode("utf-8-sig"))))


def documents():
    with gzip.open(ROOT / "pages.jsonl.gz", "rt", encoding="utf-8") as f:
        return [json.loads(line) for line in f]


def verify_public(cache):
    for row in documents():
        data = (cache / row["sha256"]).read_bytes()
        if sha(data) != row["sha256"] or score(data) != row["counts"]:
            raise ValueError(row["url"])
