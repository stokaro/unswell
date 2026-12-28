"""Regression cases for paragraph eligibility, rankings and frozen decisions."""

import csv
import unittest
from copy import deepcopy

from audit import remaining, review_edits
from paragraphs import HERE, archive, blind, candidates, group, lists, read, sentences
from recount import decisions, judgments, verify
from sheet import passage


def fixture(
    middle="Use the same file for every attempt.",
    last="Keep that file for all retries.",
    separator=" ",
):
    parts = ["Répétez la commande.", middle, last]
    raw = separator.join(parts).encode()
    ss = []
    pos = 0
    for i, part in enumerate(parts):
        stop = pos + len(part.encode())
        ss.append({"id": i, "a": pos, "b": stop, "words": len(part.split())})
        pos = stop + len(separator.encode())
    return {"sentences": ss}, raw, [(11, 0, len(raw))]


def candidate(i, q, score, old=True, part="prior"):
    return {
        "page": i,
        "q": q,
        "part": part,
        "old": old,
        "adjacent": score,
        "opening": score,
        "first": score,
        "prefix": score,
    }


class Structure(unittest.TestCase):
    def test_bounds_and_exposure(self):
        src, raw, spans = fixture()
        (r,) = group(src, raw, spans, set())
        self.assertEqual(r["status"], "candidate")
        self.assertEqual(passage(src, raw, r)[0], "Répétez la commande.")
        (rejected,) = group(src, raw, spans, {1})
        self.assertEqual(rejected["status"], "exposed")
        (partial,) = group(src, raw, [(11, 0, len(raw) - 1)], set())
        self.assertEqual(partial["status"], "alignment")

    def test_breaks(self):
        for kwargs in [
            {"separator": "\n\n"},
            {"separator": "\n", "middle": "## Another guide"},
            {"last": "Use the same file for every attempt!"},
            {"last": "Is that allowed?"},
        ]:
            src, raw, _ = fixture(**kwargs)
            self.assertIsNone(sentences(raw, src["sentences"]), kwargs)
        src, raw, _ = fixture()
        src["sentences"][-1]["id"] = 4
        self.assertIsNone(sentences(raw, src["sentences"]))

    def test_retain_detail(self):
        src, raw, _ = fixture(last="Do not use [this file](other.md) with `v2`.")
        self.assertEqual(
            sentences(raw, src["sentences"])[-1], "Do not use this file with `v2`."
        )

    def test_selection(self):
        a, b, c, d, e = (
            candidate(1, 2, 0.7),
            candidate(1, 1, 0.7),
            candidate(0, 2, 0.7, False),
            candidate(3, 5, 0.9, part="reserved"),
            candidate(2, 2, 0.4),
        )
        data = [a, b, c, d, e]
        ranks = dict(lists(data))
        self.assertEqual(ranks["prior", "adjacent"], [c, b, e])
        self.assertEqual(ranks["reserved", "prefix"], [d])
        self.assertEqual(ranks["prior", "short"], [b, e])
        self.assertEqual(blind(data), blind(data[::-1]))
        self.assertEqual(len(blind(data)), 5)


class Record(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pages = archive()
        cls.groups = read(HERE / "scored.gz")
        cls.data = candidates(cls.groups)

    def test_frozen_alignment(self):
        verify(self.groups, self.pages)
        d = judgments(self.data, self.pages, decisions())
        self.assertEqual(len(d), len(blind(self.data)))
        self.assertEqual(len(dict(lists(self.data))["sample", "hash"]), 30)

    def test_reserved_census(self):
        original = judgments(self.data, self.pages, decisions())
        with (HERE / "audit.tsv").open(encoding="utf-8", newline="") as f:
            extra = judgments(
                self.data,
                self.pages,
                csv.DictReader(f, delimiter="\t"),
                selector=remaining,
            )
        reserved = {(r["page"], r["q"]) for r in self.data if r["part"] == "reserved"}
        self.assertEqual(len(reserved), 119)
        self.assertTrue(extra.keys().isdisjoint(original))
        self.assertEqual(set(extra), reserved - original.keys())
        self.assertEqual(len(extra), 83)
        full = original | extra
        self.assertEqual(sum(full[k]["label"] == "cut" for k in reserved), 2)
        review_edits(self.pages, self.groups, full)
        with self.assertRaises(ValueError):
            judgments(self.data, self.pages, decisions(), selector=remaining)

    def test_invalid_key_or_span(self):
        for k in ("end", "page"):
            rows = decisions()
            rows[0][k] = "-1"
            with self.assertRaises(ValueError):
                judgments(self.data, self.pages, rows)

    def test_invalid_score(self):
        bad = deepcopy(self.groups)
        r = next(r for p in bad for r in p["paragraphs"] if r["status"] == "scored")
        r["prefix"] = 1.5
        with self.assertRaisesRegex(ValueError, "score range"):
            verify(bad, self.pages)


if __name__ == "__main__":
    unittest.main()
