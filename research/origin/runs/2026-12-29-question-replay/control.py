"""Compare the second reading with a token check on the first answer."""

import argparse
import re
from collections import Counter
from pathlib import Path

from audit import (
    HERE,
    comparisons,
    grades,
    join,
    locations,
    material,
    questions,
    read,
    transition,
)

FUNCTION_WORDS = (
    "a an the this that these those it its of in on for by from as with and to is are was "
    "were be been being has have had at their they them there when where which who what "
    "how why do does did can will would should could"
)
COMMON = frozenset(FUNCTION_WORDS.split())


def words(s):
    return set(re.findall(r"\w+", s.casefold())) - COMMON


def missing(question, answer, full, after):
    return sorted(((words(answer) - words(question)) & words(full)) - words(after))


def features(root, results, bank):
    for row in material(root):
        item = row["id"]
        question = bank[item]["question"]
        answer = results[item, "full"][0]
        for arm in ("target", "other"):
            if arm in row["texts"]:
                texts = row["texts"]
                yield item, arm, missing(question, answer, texts["full"], texts[arm])


def matrix(rows, flag):
    pairs = Counter((r["expected"] == "lost", flag(r)) for r in rows)
    return [pairs[a, b] for a in (True, False) for b in (True, False)]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", required=True, type=Path)
    args = parser.parse_args()
    records = read(HERE / "answers.jsonl")
    loc = {r["id"]: r for r, _ in locations()}
    bank = questions()
    results = join(records, bank, grades(records, bank))
    gaps = {(k, a): w for k, a, w in features(args.root, results, bank)}
    rows = list(comparisons(bank, loc, results))
    for reserved in (True, False):
        group = [r for r in rows if (r["group"] == "reserved") == reserved]
        for omit in (False, True):
            sample = [
                r
                for r in group
                if r["before"] == "right"
                and r["expected"] != "unclear"
                and not (omit and r["prior"] == "right")
            ]
            print("reserved", reserved, "exclude known", omit, len(sample))
            print("TP FN FP TN")
            print("reader", matrix(sample, lambda r: transition(r) == "RX"))
            print("words", matrix(sample, lambda r: bool(gaps[r["item"], r["arm"]])))
            if reserved:
                print("assignment", matrix(sample, lambda r: r["arm"] == "target"))


if __name__ == "__main__":
    main()
