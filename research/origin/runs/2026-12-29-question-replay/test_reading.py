"""Regression tests for the question intervention and the paired counts."""

import unittest
from collections import Counter

from audit import (
    HERE,
    comparisons,
    counts,
    cuts,
    grades,
    join,
    locations,
    questions,
    read,
    sheet,
    survived,
    validate,
)
from control import matrix, missing
from passages import excerpt, window
from reader import prompt


class Unit(unittest.TestCase):
    def test_exact_bytes(self):
        raw = "© Heading\r\nKeep this.\r\nCut this.\r\nNext.".encode()
        lo, hi = window(raw, raw.index(b"Keep"), raw.index(b"Cut") + 4, True)
        self.assertEqual(raw[lo:hi], b"Keep this.\r\nCut this.\r")
        self.assertEqual(excerpt(raw, lo, hi, raw.index(b"Cut"), hi), "Keep this.")
        with self.assertRaises(ValueError):
            excerpt(raw, lo, hi, lo - 1, hi)

    def test_prompt(self):
        q = "Which file?"
        one = prompt(q, "Write a.sql.")
        two = prompt(q, "")
        self.assertEqual(one.count(q), 1)
        self.assertIn("only the passage", one)
        self.assertNotIn("a.sql", two)
        self.assertIn("existing knowledge", two)
        self.assertNotIn("target", one)

    def test_grading_is_shared(self):
        bank = {"q": {"question": "Which file?", "required": "a.sql"}}
        records = [{"id": "q", "arm": a, "answer": "a.sql"} for a in ("full", "target")]
        entries = sheet(records, bank)
        self.assertEqual(len(entries), 1)
        self.assertEqual(entries[0][1], ("Which file?", "a.sql", "a.sql"))

    def test_transitions(self):
        series = [
            ("a", "right", "right"),
            ("a", "right", "partial"),
            ("b", "unknown", "right"),
            ("c", "wrong", "unknown"),
            ("d", "right", "right"),
        ]
        rows = [{"cut": k, "before": x, "after": y} for k, x, y in series]
        self.assertEqual(counts(rows), [2, 1, 1, 1])
        self.assertEqual(
            cuts(rows), {"loss": 1, "unavailable": 2, "no observed loss": 1}
        )

    def test_word_control(self):
        self.assertEqual(
            missing(
                "Why run?",
                "Do not run foo_2 at 4.",
                "Do not run foo_2 at 4.",
                "Do foo_2.",
            ),
            ["4", "not"],
        )
        self.assertEqual(missing("Tool?", "Closed.", "Shut.", "Open."), [])
        examples = [
            {"expected": k, "flag": v}
            for k, v in [("lost", True), ("lost", False), ("kept", False)]
        ]
        self.assertEqual(matrix(examples, lambda r: r["flag"]), [1, 1, 0, 1])


class Archive(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.loc = {r["id"]: r for r, _ in locations()}
        cls.bank = questions()
        cls.records = read(HERE / "answers.jsonl")

    def test_partition(self):
        reserved = {k for k, r in self.loc.items() if r["group"] == "reserved"}
        self.assertEqual(len(reserved), 66)
        self.assertEqual(len({self.loc[k]["page"] for k in reserved}), 33)
        self.assertEqual(
            Counter(r["group"] for r in self.loc.values()),
            {"cut": 26, "withdrawn": 1, "style": 1, "keep": 9, "reserved": 66},
        )
        self.assertSetEqual(set(self.loc), set(self.bank))

    def test_trials(self):
        validate(self.records, self.bank)
        self.assertEqual(len(self.records), 375)
        with self.assertRaises(ValueError):
            validate(self.records[1:], self.bank)
        with self.assertRaises(ValueError):
            validate([*self.records, self.records[0]], self.bank)
        bad = [dict(self.records[0], arm="wrong"), *self.records[1:]]
        with self.assertRaises(ValueError):
            validate(bad, self.bank)

    def test_assignment(self):
        labels = grades(self.records, self.bank)
        results = join(self.records, self.bank, labels)
        rows = list(comparisons(self.bank, self.loc, results))
        self.assertEqual(len(rows), 169)
        proposals = [r for r in rows if r["group"] == "cut"]
        self.assertEqual(counts(proposals), [15, 3, 2, 6])
        self.assertEqual(len(survived(rows)), 11)
        separate = [r for r in rows if r["group"] == "reserved"]
        self.assertEqual(
            cuts(separate), {"loss": 56, "unavailable": 4, "no observed loss": 6}
        )
        eligible = [
            r for r in separate if r["expected"] != "unclear" and r["before"] == "right"
        ]
        self.assertEqual(
            matrix(eligible, lambda r: r["after"] != "right"), [56, 1, 3, 53]
        )
        for row in rows:
            if row["arm"] == "other":
                item, cut = row["item"], row["cut"]
                self.assertNotEqual(item, cut)
                self.assertEqual(self.loc[item]["page"], self.loc[cut]["page"])
                self.assertEqual(self.loc[item]["lo"], self.loc[cut]["lo"])
                self.assertEqual(self.loc[item]["hi"], self.loc[cut]["hi"])


if __name__ == "__main__":
    unittest.main()
