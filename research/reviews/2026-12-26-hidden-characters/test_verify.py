"""Tests of the recount of the record of hidden characters."""
import gzip
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import verify  # noqa: E402


def rewrite(root, change):
    """Apply change to the rows of the data file and write the file again."""
    path = root / "data" / "pages.jsonl.gz"
    with gzip.open(path, "rt", encoding="utf-8") as handle:
        rows = [json.loads(line) for line in handle if line.strip()]
    rows = change(rows) or rows
    with open(path, "wb") as raw, gzip.GzipFile(fileobj=raw, mode="wb", mtime=0, filename="") as out:
        out.write("".join(json.dumps(row, sort_keys=True) + "\n" for row in rows).encode())


def pages_of(rows, name, part, **fields):
    return [row for row in rows if (row["set"], row["part"], row["state"]) == (name, part, "read") and all(row[k] == v for k, v in fields.items())]


def move(row):
    """Make the two builds differ on a page."""
    result = {"findings": {}, "words": 10, "blocks": 1, "sentences": 1, "index": None, "readings": None, "signals": {}}
    row.update(same=False, old=result, new=result | {"words": 11})


class RecordTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name) / "record"
        shutil.copytree(HERE, self.root, ignore=shutil.ignore_patterns("__pycache__", "scripts"))

    def holds(self):
        return {bar["bar"]: bar["holds"] for bar in verify.results(self.root)["bars"]}

    def test_the_committed_record_is_what_its_data_give(self):
        result = verify.main(HERE, write=False)
        self.assertEqual((result["bars_held"], result["bars_total"]), (3, 3))
        self.assertEqual(result["bars"][0]["value"], result["sets"]["readme/human/page"]["reported"])

    def test_a_changed_number_or_file_is_not_accepted(self):
        stored = json.loads((self.root / "results.json").read_text())
        stored["bars_held"] -= 1
        (self.root / "results.json").write_text(verify.encode(stored))
        with self.assertRaisesRegex(verify.Malformed, "results.json is not what the data give"):
            verify.main(self.root, write=False)
        verify.main(self.root, write=True)
        first = json.loads((self.root / "first-reading.json").read_text())
        first["bars_held"] = 2
        (self.root / "first-reading.json").write_text(json.dumps(first))
        with self.assertRaises(verify.Malformed):
            verify.main(self.root, write=False)

    def test_a_loud_rule_fails_the_quiet_bar(self):
        def loud(rows):
            for row in pages_of(rows, "documentation", "test", reported={})[:2]:
                row["reported"] = {"U+200B": 1}
        rewrite(self.root, loud)
        self.assertFalse(self.holds()["H. quiet on documentation"])

    def test_pages_that_were_not_read_count_against_the_quiet_bar(self):
        def lose(rows):
            lost = pages_of(rows, "readme", "human")[:23]
            keep = [row for row in rows if row not in lost]
            return keep + [{k: row[k] for k in ("set", "part", "side", "id")} | {"state": "missing"} for row in lost]
        rewrite(self.root, lose)
        self.assertFalse(self.holds()["H. quiet on readme"])

    def test_one_plain_page_that_moves_fails_the_bar(self):
        rewrite(self.root, lambda rows: move(pages_of(rows, "cleanup", "test", holds={})[0]))
        self.assertFalse(self.holds()["S. pages without such a character that move"])

    def test_malformed_rows_are_refused(self):
        def set_field(name, value):
            return lambda rows: rows[0].update({name: value})
        changes = {
            "listed twice": lambda rows: rows + [rows[0]],
            "unknown set": set_field("set", "blog"),
            "unknown state": set_field("state", "skipped"),
            "other fields": set_field("word", "important"),
            "has 958 rows": lambda rows: rows[1:],
            "counts of": lambda rows: pages_of(rows, "readme", "human")[0].update(reported={"important": 1}),
            "the two results": lambda rows: pages_of(rows, "readme", "human", holds={})[0].update(same=False),
        }
        original = (self.root / "data" / "pages.jsonl.gz").read_bytes()
        for message, change in changes.items():
            with self.subTest(message):
                (self.root / "data" / "pages.jsonl.gz").write_bytes(original)
                rewrite(self.root, change)
                with self.assertRaisesRegex(verify.Malformed, message):
                    verify.results(self.root)


if __name__ == "__main__":
    unittest.main()
