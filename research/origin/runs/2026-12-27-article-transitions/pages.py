"""Build the frozen comparison in a local scratch directory outside the repository."""
from pathlib import Path
import sys

from discover import news

PRIOR = Path(__file__).resolve().parents[1] / "2026-12-27-style-markers"
sys.path.insert(0, str(PRIOR))
from articles import technical
from inputs import digest, write


def pages(work):
    for group, key, text in news(work / "ghost.tar.gz", 1000):
        yield "Reuters " + group, digest(key), text
    for page in sorted((work / "blogs").iterdir()):
        yield "Engineering", page.name, page.read_text()
    for group, key, text in technical():
        yield group, key, text


if __name__ == "__main__":
    directory = Path(sys.argv[1])
    with (directory / "sample.jsonl").open("w") as stream:
        for group, key, text in pages(directory):
            write(stream, group, key, text)
