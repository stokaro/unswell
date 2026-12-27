"""Reconstruct the auxiliary news and PR transfer sets without publishing text."""
import gzip
import json
from pathlib import Path
import re
import sys
import tarfile

from inputs import digest, write

PR = Path(__file__).resolve().parents[1] / "2026-12-27-pr-descriptions"


def news(directory):
    cohorts = {key: {} for key in ("human", "claude", "gpt")}
    with tarfile.open(directory / "ghost.tar.gz", mode="r|gz") as archive:
        for entry in archive:
            match = re.fullmatch(r"[^/]+/reuter/(gpt|claude|human)/([^/]+/[0-9]+)\.txt", entry.name)
            if match and entry.isfile():
                cohorts[match[1]][match[2]] = archive.extractfile(entry).read().decode()
    keys = set.intersection(*(set(c) for c in cohorts.values()))
    if len(keys) < 1000:
        raise ValueError([list(c)[:3] for c in cohorts.values()])
    with (directory / "news.jsonl").open("w") as out:
        for key in sorted(keys, key=lambda k: digest("news-v1:" + k))[:1000]:
            for cohort, texts in cohorts.items():
                write(out, "News " + cohort, digest(key), texts[key])


def descriptions(directory, cache):
    sys.path.insert(0, str(PR))
    from measure import prepare, sources
    from report import select

    texts = prepare(sources(cache))
    with gzip.open(PR / "measurements.jsonl.gz") as data:
        rows = list(map(json.loads, data))
    main, _ = select(rows)
    extra, _ = select(rows, supplemental=True)
    with (directory / "prs.jsonl").open("w") as out:
        for group in ("2021", "2026", "agent", "by", "with"):
            for row in (main if group in ("2021", "agent") else extra)[group]:
                key = row["repo"] + "#" + str(row["number"])
                write(out, "PR " + group, key, texts[row["clean_sha256"]])


if __name__ == "__main__":
    directory = Path(sys.argv[1])
    if len(sys.argv) > 2:
        descriptions(directory, Path(sys.argv[2]))
    else:
        news(directory)
