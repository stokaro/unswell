"""Audit the chosen expressions against both development collections."""
from collections import Counter
import json
from pathlib import Path
import re
import sys

from discover import candidates, frequencies

from verify import vocabulary


def article_table(work):
    selected = vocabulary()[:35]
    with (work / "articles-dev.jsonl").open() as data:
        counts = frequencies(data)
    scores = {p: ratio for ratio, p, n in candidates(counts)}
    if len(set(selected)) != 35 or any(scores[p] < 3 for p in selected):
        raise ValueError("article vocabulary")
    groups = sorted(counts)
    print("Expression", "Minimum ratio", *groups, sep="\t")
    for p in selected:
        print(p, f"{scores[p]:.2f}", *(counts[k][p] for k in groups), sep="\t")


def reply_table(work):
    counts = [Counter(), Counter()]
    with (work / "dev.jsonl").open() as data:
        for row in map(json.loads, data):
            body = re.sub(r"```.*?```|`[^`]*`", " ", row["body"], flags=re.S)
            counts[row["group"] != "Dolly"].update(re.findall("[a-z]+", body.lower()))
    reference, responses = counts
    selected = vocabulary()[35:]
    print("Modifier", "Ratio", "Dolly", "Arena", sep="\t")
    for word in selected:
        ratio = (responses[word]+1)*reference.total()/((reference[word]+1)*responses.total())
        if ratio < 3 or responses[word] < 10:
            raise ValueError(word)
        print(word, f"{ratio:.2f}", reference[word], responses[word], sep="\t")


if __name__ == "__main__":
    article_table(Path(sys.argv[1]))
    reply_table(Path(sys.argv[1]))
