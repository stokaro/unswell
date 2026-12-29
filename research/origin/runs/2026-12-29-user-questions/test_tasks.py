"""Regression tests for source integrity, the two samples and paired outcomes."""

import unittest
from collections import Counter

from rejected_edits import history
from task_results import collect, labels, search, validate
from trial import HERE, bank, bounds, cut_sets, previous, trim


class Edits(unittest.TestCase):
    def test_partial_bounds(self):
        raw = "prefix\r\nα β γ\nnext".encode()
        lo, hi = bounds(raw, "2-2")
        self.assertEqual(trim(raw, [(0, 3), (lo + 3, lo + 6)], lo, hi), "α γ\n")
        for cuts in [
            [(lo - 1, lo + 1)],
            [(lo, hi), (lo + 1, hi)],
            [(hi - 1, hi + 1)],
            [(7, 6)],
        ]:
            with self.assertRaises(ValueError):
                trim(raw, cuts, lo, hi)

    def test_intervals(self):
        raw = b"one\ntwo\nthree"
        self.assertEqual(trim(raw, [(8, 13), (0, 4)]), "two\n")
        for lines in ("0-3", "2-4", "3-2"):
            with self.assertRaises(ValueError):
                bounds(raw, lines)

    def test_search(self):
        rank = search(
            {"b": "A Goose", "a": "a goose", "c": "Goose is a migration tool"}
        )
        self.assertEqual(rank("is GOOSE?"), ["a", "b", "c"])
        self.assertEqual(rank("a migration tool")[0], "c")
        self.assertEqual(rank("unknown"), ["a", "b", "c"])

    def test_separate_sources(self):
        q = bank()
        self.assertEqual(Counter(k[0] for k in q), {"I": 18, "D": 1, "G": 24})
        self.assertEqual(
            Counter(k[0] for k, v in q.items() if v["status"] == "full"),
            {"I": 15, "G": 10},
        )
        self.assertEqual(len({v["source"] for v in q.values()}), len(q))
        self.assertEqual(q["I7552"]["status"], "conflict")
        self.assertEqual(q["G568"]["focus"], "-")
        for k, r in q.items():
            self.assertRegex(r["post_sha256"], r"^[0-9a-f]{64}$")
            self.assertTrue(r["source"].endswith("/" + k[1:]))
            if r["status"] == "full":
                self.assertIn(r["expected"], {"-", "unclear", "lost", "kept"})

    def test_history(self):
        self.assertEqual(len(list(history())), 604)
        sets = dict(cut_sets())
        for arm, count in [("eleven", 11), ("all26", 26)]:
            self.assertEqual(sum(map(len, sets[arm].values())), count)
        for page, cuts in sets["eleven"].items():
            self.assertLessEqual(set(cuts), set(sets["all26"][page]))


class Archive(unittest.TestCase):
    def setUp(self):
        self.raw = previous.read(HERE / "answers.jsonl") + previous.read(
            HERE / "rejected.jsonl"
        )

    def test_duplicate(self):
        with self.assertRaises(ValueError):
            validate(self.raw[:-1] + self.raw[:1])

    def test_grade_binding(self):
        full = validate(self.raw)
        self.raw[0]["answer"] = "A new answer that nobody graded."
        with self.assertRaises(ValueError):
            labels(self.raw, full)

    def test_pairs(self):
        full = validate(self.raw)
        pairs = list(collect(self.raw, full, labels(self.raw, full)))
        self.assertEqual(len(pairs), 48)
        self.assertEqual(Counter(r["arm"] for r in pairs), {"focus": 24, "near": 24})
        self.assertEqual(len({(r["id"], r["before"], r["prior"]) for r in pairs}), 24)
        self.assertEqual({r["expected"] for r in pairs if r["arm"] == "near"}, {"kept"})
        self.assertEqual(len({r["prompt"] for r in self.raw}), 100)


if __name__ == "__main__":
    unittest.main()
