"""One fixed follow-up across documentation teams."""

import gzip
import json
from collections import defaultdict
from statistics import mean

from disclosures import matched
from measure import ROOT
from patterns import rate, sign_test


def inventory():
    with gzip.open(ROOT / "transfer.jsonl.gz", "rt", encoding="utf-8") as f:
        return [json.loads(line) for line in f]


def transfer_pairs(rows):
    # Require the second directory too, including a distinct bucket for root files.
    records = []
    for r in rows:
        directory = "/".join(r["path"].split("/")[:-1][:2])
        records.append(
            dict(
                r, genre=directory, counts={"words": r["words"], "rather": r["rather"]}
            )
        )
    return list(matched(records, group_by=lambda r: (r["repo"], r["genre"])))


def run():
    data = inventory()
    expected = (ROOT / "TRANSFER.md").read_text().split("```")[1].splitlines()[1:]
    if sorted(r["repo"] for r in data) != sorted(
        "MicrosoftDocs/" + name for name in expected
    ):
        raise ValueError("transfer inventory mismatch")
    print(
        "Repository | sampled | eligible | disclosed | pairs | unmarked hits | disclosed hits | mean change"
    )
    groups = defaultdict(list)
    for project in data:
        if project["sample"] != len(project["rows"]) + sum(
            project["excluded"].values()
        ):
            raise ValueError("sampling counts disagree")
        name = project["repo"]
        rows = project["rows"]
        pairs = transfer_pairs(rows)
        diffs = [
            rate(a["counts"], "rather") - rate(b["counts"], "rather") for b, a in pairs
        ]
        if diffs:
            groups[name] = diffs
        print(
            name,
            project["sample"],
            len(rows),
            sum(bool(r["label"]) for r in rows),
            len(pairs),
            sum(b["rather"] > 0 for b, a in pairs),
            sum(a["rather"] > 0 for b, a in pairs),
            f"{mean(diffs):+.4f}" if diffs else "-",
            sep=" | ",
        )
    for floor in [1, 5]:
        deltas = [mean(g) for g in groups.values() if len(g) >= floor]
        print(
            "At least", floor, "pair(s)", len(deltas), "repositories", sign_test(deltas)
        )
    all_pairs = [pair for r in data for pair in transfer_pairs(r["rows"])]
    print(
        "Total",
        sum(d["sample"] for d in data),
        sum(len(d["rows"]) for d in data),
        sum(bool(r["label"]) for d in data for r in d["rows"]),
        len(all_pairs),
        sum(b["rather"] > 0 for b, a in all_pairs),
        sum(a["rather"] > 0 for b, a in all_pairs),
    )


if __name__ == "__main__":
    run()
