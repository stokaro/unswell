"""Regression checks for the sampling, unit of comparison and published figures."""

import unittest
from collections import Counter
from statistics import mean

from disclosures import collect, compare, fields, matched
from measure import documents, score
from patterns import holm, rate, sign_test
from report import families, pairs, summary
from transfer import inventory, transfer_pairs


class Methods(unittest.TestCase):
    def test_skip_nonprose(self):
        text = b"""---
description: rather than
---
# Rather than
Use `rather than` as a test.
```
rather than
```
| rather than | instead of |
A rather than B, rather than C. Use D instead of E.
"""
        values = score(text)
        self.assertEqual(
            (values["rather"], values["instead"], values["nearby"]), (1, 1, 1)
        )

    def test_boundaries(self):
        r = score(
            b"Rather thankful, soon, nothing. Rather than A, not B. One. Two. Try this instead of that."
        )
        self.assertEqual((r["rather"], r["not"], r["so"], r["nearby"]), (1, 1, 0, 0))
        self.assertEqual(
            score(b"Previously, it failed. Starting in May, try again.")["template"], 1
        )

    def test_labels(self):
        self.assertEqual(
            fields(b"---\nms.date: '01/08/2026'\nai-usage: AI-assisted\n---\n"),
            ("2026-01-08", "ai-assisted"),
        )
        self.assertEqual(
            fields(b"---\nms.date: 2026-01-08\n---\nai-usage: ai-assisted"),
            ("2026-01-08", None),
        )
        self.assertEqual(fields(b"---\nms.date: 2026-02-29\n---"), (None, None))

    def test_signs_and_holm(self):
        self.assertEqual(sign_test([0, 0]), (0, 2, 0, 1.0))
        self.assertEqual(sign_test([1, 0, 2, -1]), (2, 1, 1, 0.5))
        self.assertEqual(
            holm({"a": 0.01, "b": 0.011, "c": 1}), {"a": 0.03, "b": 0.03, "c": 1}
        )

    def test_directory_match(self):
        def row(p, w, label=None):
            return dict(repo="r", path=p, url=p, words=w, label=label, rather=1)

        group = [
            row("a.md", 100),
            row("b.md", 125, "ai-assisted"),
            row("c.md", 120, "ai-assisted"),
            row("x/d.md", 101),
            row("x/y/f.md", 103, "ai-generated"),
        ]
        self.assertEqual(
            [(b["url"], a["url"]) for b, a in transfer_pairs(group)], [("a.md", "b.md")]
        )


class Evidence(unittest.TestCase):
    def test_pr_matching(self):
        data = documents()
        for year, n, old, new in [("2021", 44, 1, 25), ("2025", 85, 8, 25)]:
            group = list(pairs(data, year))
            self.assertEqual(len(group), n)
            self.assertEqual(len({b["sha256"] for b, a in group}), n)
            for b, a in group:
                self.assertEqual((b["genre"], b["repo"]), (a["genre"], a["repo"]))
                self.assertFalse(b["prior"])
                self.assertNotEqual(b["path"], a["path"])
            self.assertEqual(
                summary([(b, [a]) for b, a in group], False)["template"][:2], (old, new)
            )

    def test_controlled(self):
        groups = list(families())
        self.assertEqual(len(groups), 38)
        self.assertEqual(sum(len(e) for s, g, e in groups), 227)
        out = summary([(s, g) for s, g, e in groups], True)
        self.assertEqual(out["rather"][:5], (7, 64, 15, 2, 3))
        adj = holm({k: v[-1] for k, v in out.items()})
        self.assertEqual([k for k in adj if adj[k] < 0.05], ["rather"])
        self.assertAlmostEqual(adj["rather"], 0.0301513671875)

    def test_disclosures(self):
        rows = collect()
        self.assertEqual(
            Counter(a["label"] for a in rows),
            {None: 640, "ai-assisted": 729, "ai-generated": 58},
        )
        result = compare(list(matched(rows)))
        self.assertEqual(result[:3], (253, 31, 55))
        self.assertEqual(result[3][:3], (52, 174, 27))
        self.assertEqual(result[4][:3], (7, 6, 2))
        self.assertEqual(compare(list(matched(rows, 1.1)))[:3], (221, 25, 44))

    def test_panel(self):
        data = inventory()
        self.assertEqual(len(data), 20)
        self.assertEqual(sum(a["sample"] for a in data), 33126)
        diffs = []
        group = []
        for r in data:
            cases = transfer_pairs(r["rows"])
            group.extend(cases)
            if cases:
                diffs.append(
                    mean(
                        rate(a["counts"], "rather") - rate(b["counts"], "rather")
                        for b, a in cases
                    )
                )
        self.assertEqual(sign_test(diffs), (4, 2, 3, 0.5))
        self.assertEqual(
            (
                len(group),
                sum(b["rather"] > 0 for b, a in group),
                sum(a["rather"] > 0 for b, a in group),
            ),
            (608, 42, 76),
        )


if __name__ == "__main__":
    unittest.main()
