"""Read articles for development and confirmation. No downloads during measurement."""
from collections import defaultdict
import json
from pathlib import Path
import sys
import tarfile

from inputs import digest, write

ROOT = Path(__file__).resolve().parents[4]


def arb(work):
    import duckdb

    if digest_file(work / "arb.parquet") != "66e48240618b92ce876e2097d8df52f06661a70e31791b91a95b15688a099ab0":
        raise ValueError("unexpected ARB revision")
    groups = defaultdict(dict)
    query = """
    SELECT source_dataset, pair_id, regime, generator_model, text
    FROM read_parquet(?) WHERE source_dataset IN ('owt','xsum') AND regime IN ('human','h2l')
    ORDER BY pair_id, regime, generator_model
    """
    with duckdb.connect(config={"threads": 2}) as db:
        for domain, pair, regime, generator, text in db.execute(query, [str(work / "arb.parquet")]).fetchall():
            groups[domain, pair]["human" if regime == "human" else generator] = text
    for domain in ("owt", "xsum"):
        ids = sorted((p for d, p in groups if d == domain), key=lambda p: digest(p + "unswell-arb-v1"))
        if len(ids) != 600:
            raise ValueError("missing sources")
        for i, key in enumerate(ids):
            variants = groups[domain, key]
            if len(variants) != 5:
                raise ValueError("incomplete group")
            for version, text in variants.items():
                yield i // 300, domain + " " + version, key, text


def digest_file(path):
    import hashlib

    return hashlib.sha256(path.read_bytes()).hexdigest()


def technical():
    base = ROOT / "research/generation/studies/long-prose-v3"
    with tarfile.open(base / "inputs.tar.gz") as source:
        for row in json.load(source.extractfile("tasks.json"))["tasks"]:
            yield "Technical historical", row["id"], row["text"]
    with tarfile.open(base / "outputs.tar.gz") as source:
        for model in ("haiku", "luna", "qwen"):
            for row in json.load(source.extractfile(f"runs/{model}/records.json"))["records"]:
                if row["status"] == "complete":
                    yield f"Technical {model} {row['operation']} {row['prompt']}", row["task_id"], row["text"]


if __name__ == "__main__":
    work = Path(sys.argv[1])
    with (work / "articles-dev.jsonl").open("w") as dev, (work / "articles-test.jsonl").open("w") as test:
        for part, group, key, text in arb(work):
            write((dev, test)[part], group, key, text)
        for group, key, text in technical():
            write(test, group, key, text)
        for blog in sorted((work / "blogs").iterdir()):
            write(test, "Engineering blog", blog.name, blog.read_text())
