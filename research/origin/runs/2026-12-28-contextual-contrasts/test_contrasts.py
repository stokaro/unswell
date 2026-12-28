"""Regression cases for the research screen and evaluation."""

import csv
import gzip
import json
import re
import unittest

from contrast import classify
from experiment import draw
from followup import fingerprints, interval, pick
from scan import read
from sources import HERE
from summarize import archive, census, evaluations, groups, paired, summary


def markers(sentences, gap=b" ", exclusions=()):
    raw = gap.join(sentences)
    ss = {}
    events = []
    a = 0
    for i, s in enumerate(sentences):
        b = a + len(s)
        ss[i] = {"start": a, "end": b}
        for m in re.finditer(rb"rather than|instead of|, not", s):
            events.append(
                {
                    "start": a + m.start(),
                    "end": a + m.end(),
                    "sentence": i,
                    "block": 0,
                    "lo": a,
                    "hi": b,
                }
            )
        a = b + len(gap)
    excluded = [(raw.index(x), raw.index(x) + len(x)) for x in exclusions]
    return classify(raw, ss, excluded, [(len(events), events)])


class ScreenTests(unittest.TestCase):
    def test_known_loss(self):
        a, b = markers(
            [
                b"A database that is behind on structure gets a defined answer rather than an error, because a check has to report rather than fall over, and the structural half of the report is what names what is missing:"
            ]
        )
        self.assertFalse(a["focus"])
        self.assertTrue(b["focus"])

    def test_parallel_distinctions(self):
        marks = markers(
            [b"Use bytes rather than words. ", b"Store offsets instead of labels."]
        )
        self.assertTrue(all(m["normal"] for m in marks))
        self.assertFalse(any(m["focus"] for m in marks))

    def test_two_words_in_previous_sentence(self):
        ss = [
            b"Skip the complete rebuild.",
            b"Apply a patch instead of a complete rebuild.",
        ]
        self.assertTrue(markers(ss, b"\r\n")[0]["focus"])
        self.assertFalse(markers(ss, b"\r\n\r\n")[0]["focus"])
        self.assertFalse(markers(ss, exclusions=(b"complete rebuild",))[0]["focus"])

    def test_repeated_word_is_one(self):
        (m,) = markers(
            [b"Move the marker.", b"Use an index instead of a marker marker."]
        )
        self.assertEqual(m["overlap"], 1)
        self.assertFalse(m["focus"])

    def test_qualifications_and_operands(self):
        for suffix in [b" only", b" if enabled", b" 42", b" `flag`"]:
            (m,) = markers(
                [
                    b"Skip the complete rebuild.",
                    b"Apply a patch instead of a complete rebuild" + suffix,
                ],
                exclusions=(b"`flag`",) if b"`" in suffix else (),
            )
            self.assertTrue(m["guarded"])
            self.assertFalse(m["focus"])

    def test_masked_link_and_utf8(self):
        a, b = markers(
            [
                "Café uses pages, not bytes.".encode(),
                b"Use `because` instead of since.",
            ],
            exclusions=(b"`because`",),
        )
        self.assertEqual(a["start"], len("Café uses pages".encode()))
        self.assertTrue(b["near"])
        self.assertFalse(b["link"])

    def test_ignore_later_clause(self):
        (m,) = markers(
            [
                b"Skip the complete rebuild.",
                b"Use a patch instead of a diff, pending a complete rebuild.",
            ]
        )
        self.assertEqual(m["overlap"], 0)

    def test_incomplete(self):
        with self.assertRaises(ValueError):
            read(
                {
                    "status": "partial",
                    "errors": [],
                    "documents": [],
                    "assessments": [],
                    "findings": [],
                },
                {},
            )


class StudyTests(unittest.TestCase):
    def test_no_incomplete_groups(self):
        source = {"status": "ok", "arm": "source", "group": "task", "repo": "repo"}
        gen = dict(source, arm="generate")
        self.assertFalse(
            list(
                groups(
                    [source] + 5 * [gen] + [dict(gen, status="incomplete")], "generate"
                )
            )
        )
        self.assertEqual(len(list(groups([source] + 6 * [gen], "generate"))), 1)

    def test_repo_weight(self):
        a = {"words": 100, "marks": [], "repo": "team"}
        b = dict(
            a,
            marks=[
                {
                    "near": False,
                    "normal": False,
                    "link": True,
                    "focus": False,
                    "overlap": 0,
                }
            ],
        )
        self.assertEqual(paired([(a, [a, b]), (a, [b])], "link"), {"team": 7.5})

    def test_selection_and_labels(self):
        a = {
            "status": "ok",
            "arm": "ptah",
            "sha256": "abc",
            "marks": [
                {
                    "start": 42,
                    "near": False,
                    "normal": False,
                    "link": True,
                    "focus": False,
                    "overlap": 0,
                }
            ],
        }
        pages = [a, a, dict(a, sha256="def", marks=a["marks"] * 9)]
        self.assertEqual(draw(pages), [a])
        label = {
            "key": "01-42",
            "decision": "uncertain",
            "reason": "Scope unclear",
            "repair": "",
        }
        self.assertEqual(
            summary(list(evaluations(pages, [label])), "link"), (0, 0, 1, 0, None)
        )
        for labels in [
            [],
            [label, label],
            [dict(label, decision="cut")],
            [dict(label, key="01-43")],
        ]:
            with self.assertRaises(ValueError):
                list(evaluations(pages, labels))

    def test_published_inventory(self):
        pages = archive()
        self.assertEqual(len(pages), 1879)
        self.assertEqual(len({p["sha256"] for p in pages}), 1869)


class FollowupTests(unittest.TestCase):
    def test_first_marker_and_shared_location(self):
        a = {"start": 10, "normal": True, "link": True}
        b = {"start": 20, "normal": False, "link": True}
        p = {"sha256": "abc", "status": "ok", "marks": [b, a]}
        self.assertEqual(pick([p]), [(p, a, ["normal", "link"])])

    def test_distinct_locations_on_one_page(self):
        a = {"start": 2, "normal": True, "link": False}
        b = {"start": 7, "normal": False, "link": True}
        choices = pick([{"sha256": "abc", "status": "ok", "marks": [a, b]}])
        self.assertEqual(
            {m["start"]: k for p, m, k in choices}, {2: ["normal"], 7: ["link"]}
        )

    def test_page_limit(self):
        pages = [
            {
                "sha256": str(i),
                "status": "ok",
                "marks": [{"start": 42, "link": False, "normal": True}],
            }
            for i in range(25)
        ]
        self.assertEqual(len(pick(pages)), 24)
        self.assertEqual(pick(pages), pick(pages[::-1]))

    def test_interval(self):
        self.assertIsNone(interval(0, 0))
        left, right = interval(0, 24)
        self.assertAlmostEqual(left, 0)
        self.assertAlmostEqual(right, 0.138, places=3)

    def test_frozen_labels(self):
        pages = archive()
        with (HERE / "review.tsv").open(encoding="utf-8", newline="") as f:
            rows = list(evaluations(pages, csv.DictReader(f, delimiter="\t")))
        self.assertEqual(len(rows), 119)
        self.assertEqual(summary(rows, "normal")[:3], (11, 37, 0))
        self.assertEqual(summary(rows, "focus")[:3], (7, 12, 0))
        full = census(pages, rows)
        self.assertEqual(summary(full, "focus")[:3], (11, 22, 0))
        self.assertEqual(
            len(full), sum(m["focus"] for p in pages for m in p.get("marks", []))
        )

    def test_followup_inventory_and_review(self):
        with (HERE / "one.tsv").open(encoding="utf-8", newline="") as f:
            labels = list(csv.DictReader(f, delimiter="\t"))
        with gzip.open(HERE / "remaining.jsonl.gz", "rb") as f:
            pages = [json.loads(line) for line in f]
        picks = pick(pages)
        self.assertEqual(len(pages), 4584)
        self.assertEqual(
            [r["key"] for r in labels],
            [f"{i:02}-{m['start']}" for i, (_, m, _) in enumerate(picks, 1)],
        )
        self.assertEqual(len({digest for key, digest in fingerprints()}), 38)
        for k, expected in [("link", 2), ("normal", 0)]:
            chosen = [
                r for (_, _, flags), r in zip(picks, labels, strict=True) if k in flags
            ]
            self.assertEqual(len(chosen), 24)
            self.assertEqual(sum(r["decision"] == "cut" for r in chosen), expected)
