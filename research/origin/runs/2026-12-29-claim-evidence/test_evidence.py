"""Check source coordinates, abstentions, evidence and sampling."""

import unittest
from collections import Counter

from evidence import METHODS, key, parts, select, veto
from report import anchors, comparisons, outline, verify


class Fragments(unittest.TestCase):
    def test_exact_pieces(self):
        raw = "© The engine reads `x; y`, but it refuses z because access failed.".encode()
        spans = parts(raw, len("© ".encode()), len(raw))
        self.assertEqual(
            [raw[a:b].decode() for a, b in spans[1:]],
            ["The engine reads `x; y`", "but it refuses z", "because access failed."],
        )
        self.assertEqual(spans[0], (3, len(raw)))

    def test_unsplit(self):
        raw = b"Set `q = a, b`."
        self.assertEqual(parts(raw, 0, len(raw)), [(0, len(raw))])

    def test_veto(self):
        self.assertEqual(veto(b"Stop if it refuses.", "detail"), "action")
        self.assertEqual(veto(b"The file never changes.", ""), "scope")
        self.assertEqual(veto(b"The value is `x`.", ""), "literal")
        self.assertEqual(veto(b"The figure shows two paths.", "reference"), "reference")
        self.assertEqual(veto(b"The figure shows two paths.", ""), "")

    def test_missing_support_cannot_cite_the_deletion(self):
        for pair in ("3-6", "5-6", "7-9", "8-13", "8-8", ""):
            with self.assertRaises(ValueError):
                anchors({"outcome": "backed", "anchors": pair}, 5, 8, 12)
        self.assertEqual(
            anchors({"outcome": "backed", "anchors": "1-5 8-11"}, 5, 8, 12),
            [(1, 5), (8, 11)],
        )


class FrozenReview(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.scores, cls.rows, cls.sources = verify()

    def test_review(self):
        audit = [r for r in self.scores if r["part"] == "confirm"]
        previous = [r for r in self.scores if r["part"] == "previous"]
        self.assertEqual([len(audit), len(previous)], [196, 562])
        self.assertEqual(len(self.rows), 242)
        self.assertEqual(len({key(r) for _, r, _ in self.rows}), 242)
        labels = {key(r): d for _, r, d in self.rows}
        self.assertTrue(all(key(r) in labels for r in audit))
        self.assertTrue(all(r["weakest"] <= r["single"] for r in self.scores))
        for pool, is_audit in [(audit, True), (previous, False)]:
            top = select(pool, "guarded", is_audit)
            self.assertTrue(all(not r["veto"] for r in top))
            self.assertEqual(len(top), 10 if is_audit else 15)
            if not is_audit:
                self.assertEqual(len({r["page"] for r in top}), 15)
            accepted = [r for r in top if labels[key(r)]["label"] == "cut"]
            self.assertEqual(len(accepted), 2 if is_audit else 1)

    def test_stricter_comparison(self):
        labels = {key(r): n for n, r, d in self.rows if d["label"] == "cut"}
        self.assertEqual(len(labels), 9)
        for part, expected in [
            ("confirm", ([], ["N3"], [], ["N149"], ["N3", "N86"], ["N3", "N86"])),
            ("previous", ([], ["S18", "S28"], [], ["S14"], ["S16"], ["S18"])),
        ]:
            group = [r for r in self.scores if r["part"] == part]
            for method, want in zip(METHODS, expected, strict=True):
                top = select(group, method, part == "confirm")
                found = [labels.get(key(r)) for r in top]
                self.assertEqual([n for n in found if n and n != "N169"], want)
            self.assertTrue(
                all(len(r["clauses"]) == 1 for r in group if key(r) in labels)
            )

    def test_claim_coverage(self):
        selected = {n: (r, d) for n, r, d in comparisons()}
        self.assertEqual(len(selected), 25)
        selected.update({n: (r, d) for n, r, d in self.rows if d["label"] == "cut"})
        proof = list(outline(selected, self.sources))
        self.assertEqual(len(selected), 34)
        self.assertEqual(
            Counter(d["outcome"] for d in proof),
            {"backed": 43, "gap": 7, "rhetoric": 1},
        )
        missing = {d["item"] for d in proof if d["outcome"] == "gap"}
        self.assertEqual(
            {k for k in missing if selected[k][1]["label"] == "cut"}, {"P4"}
        )
        self.assertEqual(
            {r["outcome"] for r in proof if r["item"] == "R107"}, {"backed", "gap"}
        )


if __name__ == "__main__":
    unittest.main()
