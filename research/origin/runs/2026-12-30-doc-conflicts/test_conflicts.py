"""Regression cases for retrieval, review alignment and the reference comparison."""

import tempfile
import unittest
from pathlib import Path

from compare_pages import HERE, KNOWN, contrast, passages, signals
from drift import ranked, scan
from examples import REFERENCE, check, commands, lookup, registry
from report import recount, review
from screen import read, select


class CrossPage(unittest.TestCase):
    def test_bytes_and_boundaries(self):
        raw = (
            "---\ntitle: metadata stays out of these results\n---\n"
            "A café keeps the first explanatory line.\r\n"
            "~~~python\nptah ignored example containing many more words\n~~~\n"
            "| data never make it into prose |\n"
            "The next section explains the other choice."
        ).encode()
        a, b = passages("a.md", raw)
        self.assertEqual((a.line, b.line), (4, 9))
        self.assertEqual(raw[a.lo : a.hi].decode(), a.text + "\r\n")
        self.assertEqual(raw[b.lo : b.hi].decode(), b.text)

    def test_minimum_score_and_exclusion(self):
        blocks = [
            next(passages(name, b"The command writes a checkpoint on disk."))
            for name in (*sorted(KNOWN), "test.md")
        ]
        rows = [
            (0, 1, 1, 1, 1, 1),
            (0, 2, 0.8, 0.8, 1, 0.05),
            (1, 2, 0.5, 0.5, 0.6, 0.6),
        ]
        self.assertEqual(
            select(blocks, rows, 1),
            {(0, 2): {"lexical": 1, "contrast": 1}, (1, 2): {"model": 1}},
        )

    def test_opposing_phrases_are_only_candidates(self):
        writes = signals("If access fails, the checkpoint still writes a file.")
        refuses = signals("When access fails, the checkpoint is refused.")
        self.assertEqual(contrast(writes, writes), 0)
        self.assertGreater(
            contrast(
                signals("With limited access the checkpoint writes a file."), refuses
            ),
            0,
        )
        judgments = {r["key"]: r["verdict"] for r in read(HERE / "review.tsv")}
        self.assertEqual(judgments["cc91db41d68a"], "scope")
        result = {r["other"]: r["verdict"] for r in read(HERE / "drift-review.tsv")}
        self.assertEqual(result["reference/atlas-commands.md:1542-1547"], "conflict")

    def test_archive(self):
        self.assertEqual(len(recount()), 730)

    def test_misaligned_review(self):
        row = {"key": "a", "verdict": "same", "reason": "same command"}
        for candidate in (
            dict(row, key="b"),
            dict(row, reason=""),
            dict(row, verdict="?"),
        ):
            with self.assertRaises(ValueError):
                review([row], [candidate], "key")
        with self.assertRaises(ValueError):
            review([row, row], [row, row], "key")


class ChangedText(unittest.TestCase):
    old = b"Run the local schema command to export a project. The tool cannot read named templates from a project file."
    new = b"Run the local schema command to export a project. Select a named template with --export."

    def test_stale_copy_and_correction(self):
        before = {"a.md": self.old, "b.md": self.old}
        after = dict(before, **{"a.md": self.new})
        [(score, p, n, q)] = ranked(before, after)
        self.assertEqual((p.page, n.page, q.page), ("a.md", "a.md", "b.md"))
        self.assertGreater(score, 0)
        after["b.md"] = self.new
        self.assertEqual(list(ranked(before, after)), [])
        self.assertEqual(list(ranked(before, before)), [])

    def test_paths_and_report(self):
        with tempfile.TemporaryDirectory() as tmp:
            a, b = Path(tmp) / "a", Path(tmp) / "b"
            for d in (a, b):
                d.mkdir()
                (d / "file.mdx").write_bytes(self.old)
                (d / "nested").mkdir()
                (d / "nested" / "one.md").write_bytes(self.old)
            (b / "file.mdx").write_bytes(self.new)
            (a / "gone.md").write_bytes(self.old)
            (b / "other.md").write_bytes(self.old)
            header, result = scan(a, b, 1)
            self.assertEqual(
                (header["old_only"], header["new_only"], header["shared"]), (1, 1, 2)
            )
            self.assertEqual(result["other"]["page"], "nested/one.md")
            self.assertEqual(result["new"]["hi"], len(self.new))
            with self.assertRaises(ValueError):
                list(scan(a, b, 0))


class FlagInventory(unittest.TestCase):
    raw = (
        b"**\x60ptah schema\x60**\n"
        b"| \x60--global\x60 | inherited by subcommands |\n"
        b"| \x60--parent\x60 | only here |\n"
        b"**\x60ptah schema diff\x60**\n| \x60--from\x60 | |\n"
        b"**\x60ptah other\x60**\n| \x60--other\x60 | |\n"
    )

    def test_scope_and_separator(self):
        flags = registry(self.raw)
        found = lookup(
            "ptah schema diff --global --from=a --parent --other --other -- --no", flags
        )
        self.assertEqual(
            found,
            (
                "ptah schema diff",
                ["--from", "--global", "--other", "--parent"],
                ["--other", "--parent"],
            ),
        )
        self.assertIsNone(lookup("ptah-compat schema diff --from=a", flags))
        self.assertIsNone(lookup("ptah schema diff 'unfinished", flags))

    def test_shell_blocks(self):
        raw = (
            b"~~~bash\n$ ptah schema diff \\\n  --bad --from=f | ptah other --global\n~~~\n"
            b"~~~json\nptah schema diff --ignored\n~~~\n"
            b"~~~sh\nptah help\n~~~\n"
        )
        self.assertEqual(len(list(commands(raw))), 2)
        counts, alerts = check({REFERENCE: self.raw, "page": raw})
        self.assertEqual(counts["unmatched"], 1)
        self.assertEqual(alerts, [("page", 2, 3, "ptah schema diff", "--bad")])
        with self.assertRaises(ValueError):
            check({REFERENCE: b"not the reference"})


if __name__ == "__main__":
    unittest.main()
