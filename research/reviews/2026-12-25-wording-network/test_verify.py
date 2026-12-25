"""Negative tests: the check of this record fails on a changed number, a changed file, and a malformed row."""
import gzip
import json
import shutil
import tempfile
import unittest
from pathlib import Path

import verify


class DamagedRecord(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.root = Path(self.directory.name) / "record"
        shutil.copytree(verify.ROOT, self.root, ignore=shutil.ignore_patterns("scripts", "__pycache__"))

    def rewrite(self, change):
        path = self.root / "data" / "pages.jsonl.gz"
        with gzip.open(path, "rt") as handle:
            rows = [json.loads(line) for line in handle]
        change(rows)
        with gzip.open(path, "wt") as handle:
            handle.write("".join(json.dumps(row) + "\n" for row in rows))

    def test_changed_result(self):
        path = self.root / "results.json"
        result = json.loads(path.read_text())
        result["human"]["human-fresh"]["high_index"] += 1
        path.write_text(json.dumps(result))
        self.assertEqual(verify.check(self.root), ["results.json differs from the data"])

    def test_changed_table(self):
        path = self.root / "RESULTS.md"
        path.write_text(path.read_text().replace("| yes |", "| no |", 1))
        self.assertEqual(verify.check(self.root), ["RESULTS.md differs from the data"])

    def test_changed_weights(self):
        path = self.root / "weights.bin"
        path.write_bytes(path.read_bytes()[:-1] + b"\0")
        self.assertEqual(verify.check(self.root), ["weights.bin has another digest"])

    def test_failed_bar(self):
        def change(rows):
            for row in rows:
                if row["set"] == "human-fresh":
                    row["wording"] = 90
        self.rewrite(change)
        self.assertIn("a bar does not hold", verify.check(self.root))

    def test_malformed_row(self):
        self.rewrite(lambda rows: rows[0].update(wording=101))
        with self.assertRaisesRegex(ValueError, "no valid wording"):
            verify.check(self.root)


if __name__ == "__main__":
    unittest.main()
