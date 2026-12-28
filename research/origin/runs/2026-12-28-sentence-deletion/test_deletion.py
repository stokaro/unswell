"""Regression cases for deletion boundaries, references and review alignment."""

import json
import unittest
from collections import Counter

from omit import guard, omission, passage
from openings import DRAW, all_reviews
from outcomes import check, decisions
from pages import corpus, eligible, inventory, paragraphs
from ranking import RESULT, key, rankings, select


def fixture():
    raw = "Café ready.\r\nThe table is empty.  Two clients connect.".encode()
    ss = []
    for i, (a, b) in enumerate(
        (
            (0, raw.index(b"\r")),
            (raw.index(b"The"), raw.index(b"  ")),
            (raw.index(b"Two"), len(raw)),
        )
    ):
        ss.append({"id": i, "a": a, "b": b, "words": len(raw[a:b].split())})
    return raw, ss


class Removal(unittest.TestCase):
    def test_exact_bytes(self):
        raw, ss = fixture()
        self.assertEqual(eligible(raw, ss), "ready")
        self.assertEqual(
            passage(raw, ss, 0), b"The table is empty.  Two clients connect."
        )
        self.assertEqual(
            passage(raw, ss, 1), "Café ready.\r\nTwo clients connect.".encode()
        )
        self.assertEqual(
            passage(raw, ss, 2), "Café ready.\r\nThe table is empty.".encode()
        )
        for i in range(len(ss)):
            a, b = omission(ss, i)
            self.assertEqual(passage(raw, ss, i), raw[:a] + raw[b:])

    def test_boundaries(self):
        raw, ss = fixture()
        self.assertEqual(eligible(raw, [ss[0], ss[2]]), "gap")
        self.assertEqual(eligible(raw.replace(b"  ", b"\n\n"), ss), "markup")
        self.assertEqual(eligible(raw.replace(b"empty.", b"empty:"), ss), "fragment")
        self.assertEqual(eligible(raw.replace(b"  ", b"| "), ss), "gap")
        self.assertEqual(eligible(raw, [ss[0]]), "size")
        with self.assertRaises(ValueError):
            corpus.source(RESULT.parent, {"path": "DESIGN.md", "sha256": "changed"})

    def test_guards(self):
        self.assertEqual(
            guard(b"Select the table.", b"It holds two keys."), "reference"
        )
        self.assertEqual(guard(b"That is the idea.", b"Restart the client."), "")
        for t in (
            b"Change to version 3.",
            b"Only production is affected.",
            b"The field is `uid`.",
        ):
            self.assertEqual(guard(t, b""), "detail")

    def test_rank_cap(self):
        a, b, c = [
            {"page": p, "id": i, "sim": 1, "support": s, "new": 0, "block": flag}
            for i, (p, s, flag) in enumerate(
                [(12, 1, "reference"), (12, 0.9, ""), (13, 0.1, "")]
            )
        ]
        self.assertEqual(select([a, b, c], "confirm", "support"), [a, c])
        self.assertEqual(select([a, b, c], "audit", "support"), [a, b, c])
        self.assertEqual(select([a, b, c], "confirm", "combined"), [b, c])


class Review(unittest.TestCase):
    def test_alignment(self):
        pages = paragraphs.read(RESULT)
        labels = list(decisions(pages))
        audit = [(r, d) for r, d in labels if r["part"] == "audit"]
        self.assertEqual(len(audit), 138)
        self.assertEqual(Counter(d["label"] for _, d in audit)["cut"], 2)
        reviewed = {key(r) for r, _ in labels}
        self.assertEqual(len(reviewed), len(labels))
        for part, _, rows in rankings(pages):
            self.assertTrue(all(key(r) in reviewed for r in rows))
            if part != "audit":
                self.assertEqual(len({r["page"] for r in rows}), len(rows))

    def test_follow_up(self):
        pages = paragraphs.read(RESULT)
        data = json.loads(DRAW.read_text())
        rows = list(all_reviews(pages, data))
        self.assertEqual(len(rows), 362)
        self.assertEqual(len({r["page"] for r, _ in rows}), 94)
        cuts = [r for r, d in rows if d["label"] == "cut"]
        self.assertEqual(len(cuts), 19)
        self.assertEqual(len({r["page"] for r in cuts}), len(cuts))
        self.assertFalse(any(d["old"] for _, d in rows if d["label"] == "cut"))
        labels = {key(r): d["label"] for r, d in rows}
        for kind, a, b in data:
            self.assertTrue(a["first"])
            self.assertFalse(b["first"])
            self.assertEqual(a["page"], b["page"])
            self.assertEqual(a["q"] == b["q"], kind == "paragraph")
        self.assertEqual(
            [sum(labels[key(pair[i])] == "cut" for pair in data) for i in [1, 2]],
            [5, 3],
        )
        with self.assertRaises(ValueError):
            list(all_reviews(pages, data + data[:1]))

    def test_reject_invalid_review(self):
        r, d = next(decisions(paragraphs.read(RESULT)))
        p = list(inventory())[r["page"]][0]
        for k, v in (("start", "-1"), ("end", "0"), ("label", "yes"), ("reason", "")):
            with self.assertRaises(ValueError):
                check(1, r, {**d, k: v}, p)


if __name__ == "__main__":
    unittest.main()
