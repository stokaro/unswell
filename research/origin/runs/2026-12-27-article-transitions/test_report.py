"""Regression cases for the page accounting in report.py."""
import unittest

from report import check_prior, paired, summarize


class PageCounts(unittest.TestCase):
    def test_overlap_and_missing_pages(self):
        rows = [
            {"group": "test", "id": "one", "words": 149, "counts": {
                "article-framing": 2, "significance-frame": 1, "transition-pair": 3}},
            {"group": "test", "id": "two", "words": 150, "counts": {
                "transition-pair": 1, "reply-opening": 1}, "truncated": True},
            {"group": "test", "id": "three", "words": 300, "counts": {"follow-up-offer": 1}},
            {"group": "test", "id": "four", "incomplete": True},
        ]
        groups = summarize(rows)
        self.assertEqual(groups["test", "all"], dict(
            pages=3, incomplete=1, truncated=1, old=1, pairs=2, frames=1, new=2, added=1, union=2))
        self.assertEqual(groups["test", "under 150"]["added"], 0)
        self.assertEqual(groups["test", "150-299"]["added"], 1)
        self.assertEqual(groups["test", "300+"]["union"], 0)
        with self.assertRaisesRegex(ValueError, "duplicate page"):
            summarize(rows + [rows[0]])

    def test_verify_sources_and_keep_old_markers(self):
        old = {"group": "test", "id": "a", "sha": "abc", "words": 50, "counts": {"article-framing": 1}}
        prior = [dict(old, set="articles-dev")]
        new = dict(old, counts={"article-framing": 1, "transition-pair": 1})
        check_prior([new], prior)
        for bad in [dict(new, sha="xyz"), dict(new, words=10), dict(new, counts={"transition-pair": 1})]:
            with self.assertRaisesRegex(ValueError, "changed"):
                check_prior([bad], prior)
        with self.assertRaisesRegex(ValueError, "missing pages"):
            check_prior([], prior)
        with self.assertRaisesRegex(ValueError, "unexpected page"):
            check_prior([new, new], prior)

    def test_pair_by_source(self):
        rows = []
        for i in range(600):
            rows.append(dict(group="xsum human", id=i, counts={"transition-pair": 1} if i < 2 else {}))
            rows.append(dict(group="xsum model", id=i, counts={"significance-frame": 1} if 0 < i < 4 else {}))
        self.assertIn("| xsum model | 600 | 2 | 1 | 1 | 596 |", paired(rows))
        with self.assertRaisesRegex(ValueError, "incomplete article pairs"):
            paired(rows[:-1])
