"""Regression cases for the research selectors and archived judgments."""

import contextlib
import io
import unittest

from corpus import double_hit, nearby, prose, text, tokens, top
from endings import ending
from report import check_pool, judgments, main


def example(left, right, gap=" ", suffix=""):
    a = left.encode()
    b = right.encode()
    start = len(a) + len(gap.encode())
    return (
        a + gap.encode() + b + suffix.encode(),
        {"id": 4, "a": 0, "b": len(a), "words": len(tokens(left))},
        {"id": 5, "a": start, "b": start + len(b), "words": len(tokens(right))},
    )


A = "The copier writes a separate object for each retained item."
B = "Every entry gets its own copy."


class TestSemantic(unittest.TestCase):
    def test_offsets_and_operands(self):
        raw, a, b = example(
            "Résumé names can span several lines.",
            "Keep [café](help) and `v2` in the output.",
        )
        self.assertEqual(text(raw, a), "Résumé names can span several lines.")
        self.assertEqual(prose(raw, b), "Keep café and `v2` in the output.")

    def test_window(self):
        for gap, count in (
            (" ", 1),
            ("\n\n", 1),
            ("\n## Reset\n", 0),
            ("\n~~~\nx\n~~~\n", 0),
            (" " * 1801, 0),
        ):
            raw, a, b = example(A, B, gap)
            self.assertEqual(
                len(list(nearby(raw, [a, b], {4: tokens(A), 5: tokens(B)}))), count
            )
        raw, a, b = example(A, A)
        self.assertFalse(list(nearby(raw, [a, b], {4: tokens(A), 5: tokens(A)})))
        b["id"] = 11
        self.assertFalse(list(nearby(raw, [a, b], {4: tokens(A), 11: tokens(B)})))

    def test_endings(self):
        for suffix in ("", "\n\nThen do this.", "\r\n- Next item", "\n  2. Next item"):
            self.assertIsNotNone(ending(*example(A, B, suffix=suffix)))
        for args in (
            (A, B, "\n\n"),
            (A, B, " ", " More prose."),
            (A, B, " ", "\nMore prose."),
            (A, "Give every entry `copy` instead."),
            (A, "Give every entry 3 copies."),
            (A, A),
            (B, A),
        ):
            self.assertIsNone(ending(*example(*args)), args)

    def test_rank_and_ties(self):
        pairs = [
            {"id": i, "a": 1, "b": 2, "words": w, "forward": f}
            for i, w, f in [(2, 0.30, 0.5), (1, 0.1, 0.5), (3, 0.31, 0.98)]
        ]
        self.assertEqual([p["id"] for p in top(pairs, "forward", True, 2)], [1, 2])
        self.assertEqual(top(pairs, "forward", False, 1), [pairs[2]])

    def test_same_finding_required(self):
        _raw, a, b = example(A, B)
        spans = [{"start": s["a"], "end": s["b"]} for s in (a, b)]
        doc = {"sentences": [a, b], "repetition": [{"ranges": [x]} for x in spans]}
        pair = {"a": 4, "b": 5}
        self.assertFalse(double_hit(doc, pair))
        doc["repetition"] = [{"ranges": spans}]
        self.assertTrue(double_hit(doc, pair))

    def test_bad_evidence(self):
        pair = {
            "id": 1,
            "a": 4,
            "b": 5,
            "words": 0.1,
            "vector": 0.5,
            "forward": 0.9,
            "reverse": 0.1,
            "both": 0.9,
        }
        page = {"id": 1, "sentences": [{"id": 4}, {"id": 5}]}
        with self.assertRaisesRegex(ValueError, "directional"):
            check_pool(page, [pair], False)
        decision = {
            "item": 1,
            "page": 1,
            "a": 4,
            "b": 5,
            "label": "cut",
            "repair": "",
            "reason": "The claim recurs.",
        }
        with self.assertRaisesRegex(ValueError, "repair"):
            judgments([pair], [decision])
        with self.assertRaisesRegex(ValueError, "misaligned"):
            judgments([pair], [dict(decision, page=2)])

    def test_complete_recount(self):
        result = io.StringIO()
        with contextlib.redirect_stdout(result):
            main()
        lines = result.getvalue()
        for count in (125, 55, 39):
            self.assertIn(f"Distinct pairs {count} on", lines)
        self.assertEqual(lines.count("\nCut "), 4)
        self.assertIn("Endings 235 pairs on 66 pages", lines)


if __name__ == "__main__":
    unittest.main()
