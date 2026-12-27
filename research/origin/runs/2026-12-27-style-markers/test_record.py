import json
import unittest

from verify import read, validate


class RecordTests(unittest.TestCase):
    def setUp(self):
        self.row = dict(set="dev", group="Dolly", sha="a"*64, id="42", counts={}, words=25)

    def test_extra_text(self):
        with self.assertRaisesRegex(ValueError, "invalid record"):
            validate(dict(self.row, body="should stay private"))

    def test_unsupported_kind(self):
        with self.assertRaisesRegex(ValueError, "unrecognized"):
            validate(dict(self.row, counts={"author": 1}))

    def test_limit(self):
        with self.assertRaisesRegex(ValueError, "invalid counts"):
            validate(dict(self.row, counts={"article-framing": 33}))

    def test_duplicate(self):
        with self.assertRaisesRegex(ValueError, "duplicate"):
            read((json.dumps(self.row) + "\n") * 2)

    def test_missing(self):
        with self.assertRaisesRegex(ValueError, "missing"):
            read(json.dumps(self.row))
