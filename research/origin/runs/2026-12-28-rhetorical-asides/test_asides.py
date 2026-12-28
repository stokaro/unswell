"""Regression cases for spans, safeguards, frozen draws and review accounting."""

import gzip
import json
import unittest
from collections import Counter
from hashlib import sha256

import prefix
from asides import locate
from material import HERE, paragraphs, partition, table
from recount import decision, judgments
from select_rows import RESULT, context, overlap


class Search(unittest.TestCase):
    def test_bytes(self):
        raw = "© A café worth\nremembering.".encode()
        m = locate(raw, 3, len(raw), [])
        self.assertEqual(raw[m["lo"] : m["hi"]], b"worth\nremembering")
        self.assertTrue(m["focus"])
        self.assertFalse(overlap(0, m["lo"], m["lo"], m["hi"]))
        with self.assertRaises(ValueError):
            context(({"sha256": "changed"}, m), raw)

    def test_protected(self):
        for raw in (b"worth knowing.", b"in other words, run it."):
            self.assertIsNone(locate(raw, 0, len(raw), [[0, 5]]))
        raw = b"worth    knowing."
        self.assertIsNone(locate(raw, 0, len(raw), [[6, 7]]))

    def test_scope_and_tradeoffs(self):
        for raw, family, focus in (
            (b"This is the point.", "summary", True),
            (b"This is safe only when the file exists.", "summary", False),
            (b"This is option 3.", "summary", False),
            (b"All checks pass, not just these.", "contrast", False),
            (b"It is a type, not a function.", "contrast", True),
            (b"That is a broken promise.", "image", True),
            (b"In short, the file must exist.", "summary", True),
        ):
            with self.subTest(raw=raw):
                m = locate(raw, 0, len(raw), [])
                self.assertEqual((m["family"], m["focus"]), (family, focus))

    def test_prefix(self):
        raw = "It’s important to note that the file needs a signature.".encode()
        p = {
            "ss": [[1, 0, len(raw), 10]],
            "findings": [],
            "excluded": [],
            "sha256": sha256(raw).hexdigest(),
        }
        (m,) = prefix.candidates(p, raw)
        self.assertEqual(
            m["replacement"] + raw[m["end"] :].decode(), "The file needs a signature."
        )
        for k in ("findings", "excluded"):
            self.assertEqual(list(prefix.candidates({**p, k: [[1, 2]]}, raw)), [])
        with self.assertRaises(ValueError):
            list(prefix.candidates(p, raw + b" "))


class Review(unittest.TestCase):
    def test_main(self):
        pages = paragraphs.read(RESULT)
        ptah, seen, _ = partition()
        for p, q in zip(pages[:182], ptah, strict=True):
            self.assertEqual(
                (p["part"], p["sha256"], p["status"]),
                (q["part"], q["sha256"], q["status"]),
            )
            if p["part"] == "audit":
                self.assertEqual(len(p["marks"]), len(q["sentences"]))
            if p["part"] == "confirm":
                self.assertTrue(seen[p["id"]].isdisjoint(m["sid"] for m in p["marks"]))
            for m in p["marks"]:
                if "family" in m:
                    self.assertTrue(m["a"] <= m["lo"] < m["hi"] <= m["b"])
        rows = list(judgments(pages))
        self.assertEqual(len(rows), 276)
        self.assertEqual(
            [r["item"] for _, _, r, _, _ in rows if r.get("extra", "none") != "none"],
            ["5"],
        )
        fresh = [
            r
            for p, m, r, h, old in rows
            if p["part"] == "confirm" and m["focus"] and h and not old
        ]
        self.assertEqual(Counter(r["decision"] for r in fresh), {"drop": 10, "trim": 8})
        self.assertEqual(
            [(r["item"], r["end"]) for r in fresh if "date" in r],
            [("5", "1345"), ("69", "10006")],
        )
        z = [x for x in rows if x[0]["part"] == "confirm" and x[1]["focus"]]
        self.assertEqual(
            (len(z), sum(x[3] for x in z), sum(x[3] and not x[4] for x in z)),
            (62, 27, 18),
        )
        self.assertEqual(sum(not m["findings"] for _, m, *_ in z), 50)
        self.assertEqual(
            sum(h for p, m, r, h, _ in rows if p["part"] == "audit" and m.get("focus")),
            0,
        )

    def test_wrong_clause_and_invalid_edits(self):
        p, m, r, hit, _ = list(judgments(paragraphs.read(RESULT)))[179]
        self.assertEqual(r["decision"], "trim")
        self.assertFalse(hit)
        for key, val in (
            ("start", "0"),
            ("reason", ""),
            ("decision", "keep"),
            ("item", "99"),
        ):
            with self.assertRaises(ValueError):
                decision(180, p, m, {**r, key: val})

    def test_reminders(self):
        data = json.loads(gzip.decompress(prefix.FILE.read_bytes()))
        pairs = list(zip(prefix.draw(data), table(HERE / "prefix.tsv"), strict=True))
        self.assertEqual(len({p["id"] for (p, m), r in pairs}), 40)
        self.assertEqual(len({m["digest"] for (p, m), r in pairs}), 36)
        self.assertEqual(
            Counter(r["decision"] for _, r in pairs), {"trim": 30, "keep": 10}
        )
        self.assertEqual(data["ptah"], [])


if __name__ == "__main__":
    unittest.main()
