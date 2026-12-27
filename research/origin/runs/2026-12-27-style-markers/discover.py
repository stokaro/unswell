"""Find document-frequency differences on the development articles only."""
from collections import Counter, defaultdict
import json
from pathlib import Path
import re
import sys


def frequencies(lines):
    counts = defaultdict(Counter)
    for r in map(json.loads, lines):
        seen = set()
        for fragment in re.split("[^a-z' ]", r["body"].lower()):
            words = fragment.split()
            for n in (1, 2, 3):
                seen.update(" ".join(words[i:i+n]) for i in range(len(words) - n + 1))
        counts[r["group"]].update(seen)
    return counts


def candidates(counts):
    pooled = Counter()
    for cohort, c in counts.items():
        if not cohort.endswith(" human"):
            pooled.update(c)
    for phrase, occurrences in pooled.most_common():
        if occurrences < 10:
            break
        ratios = []
        for domain in ("owt", "xsum"):
            ref = counts[domain + " human"][phrase]
            versions = [c[phrase] for group, c in counts.items()
                        if group.startswith(domain) and not group.endswith(" human")]
            if sum(n > ref for n in versions) < 3:
                break
            ratios.append((sum(versions) / 4 + 1) / (ref + 1))
        if len(ratios) == 2:
            yield min(ratios), phrase, occurrences


if __name__ == "__main__":
    with (Path(sys.argv[1]) / "articles-dev.jsonl").open() as source:
        counts = frequencies(source)
    for ratio, phrase, n in sorted(candidates(counts), reverse=True):
        print(f"{phrase}\t{ratio:.2f}\t{n}")
