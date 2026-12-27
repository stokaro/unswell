"""Regression cases for active discovery and the coverage gate."""

import io
import json
import subprocess
import unittest
from unittest.mock import patch

from scripts import validate_modules as validation


class ValidationTests(unittest.TestCase):
    def test_inventory(self):
        with patch.object(validation, "ROOT") as root:
            manifest = (root / ".gomodules").read_text
            manifest.return_value = ". runtime\na consumer\nb tools\nc records\n"
            self.assertEqual(list(validation.test_modules()), [".", "a"])
            manifest.return_value = ". ignored\n"
            with self.assertRaisesRegex(ValueError, "unknown role"):
                list(validation.test_modules())

    def test_fuzz_discovery(self):
        def event(package, name):
            return json.dumps(dict(Action="output", Package=package, Output=name + "\n"))

        listing = "\n".join([event("a", "FuzzLoad"), event("b", "FuzzLoad"), event("a", "TestOne")])
        with patch("subprocess.check_output", side_effect=[listing, event("c", "FuzzNew")]):
            self.assertEqual(validation.fuzz_targets([".", "nested"]), [
                (".", "a", "FuzzLoad"), (".", "b", "FuzzLoad"), ("nested", "c", "FuzzNew")
            ])
        with patch("subprocess.check_output", return_value=""):
            with self.assertRaisesRegex(ValueError, "no active fuzz"):
                validation.fuzz_targets(["."])

    @patch("builtins.print")
    @patch("subprocess.run")
    def test_fuzz_execution(self, run, _print):
        for log in ["ok", "fuzz: elapsed: 10s, execs: 3", "now fuzzing with 2 workers\nexecs: 0"]:
            with self.subTest(log=log):
                run.return_value = subprocess.CompletedProcess([], 0, stdout=log)
                with self.assertRaisesRegex(ValueError, "no active fuzz"):
                    validation.run_fuzz(".", "a", "FuzzLoad")
        active = "now fuzzing with 2 workers\nexecs: 1\nexecs: 400"
        run.return_value = subprocess.CompletedProcess([], 1, stdout=active)
        with self.assertRaises(subprocess.CalledProcessError):
            validation.run_fuzz(".", "a", "FuzzLoad")
        run.return_value = subprocess.CompletedProcess([], 0, stdout=active)
        result = validation.run_fuzz(".", "a", "FuzzLoad")
        self.assertEqual(result["executions"], 400)
        self.assertIn("-fuzz=^FuzzLoad$", run.call_args.args[0])

    def test_statement_union(self):
        hit = "x/a.go:1.2,2.1 3 1\n"
        miss = "x/a.go:1.2,2.1 3 0\n"
        profile = "mode: set\n" + miss + hit + miss + "x/b.go:1.2,2.1 1 0\n"
        measured = validation.read_profile(io.StringIO(profile), {"x": True, "e2e": False})
        self.assertEqual(measured["x"], dict(statements=4, covered=3, percent=75))
        self.assertIsNone(measured["e2e"]["percent"])
        for bad in ["", "mode: set\n", "mode: set\n" + hit + miss.replace("3 0", "4 0"),
                    "mode: set\n" + hit.replace("x/", "y/"), "mode: set\n" + hit.replace("3 1", "3 -1")]:
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                validation.read_profile(io.StringIO(bad), {"x": True})

    def test_exact_thresholds(self):
        packages = {name: validation.counts(10000, 9000)
                    for members in validation.AREAS.values() for name in members}
        packages["example"] = validation.counts(10000, 4000)
        self.assertEqual(validation.coverage_report(packages)["failures"], [])
        packages["example"] = validation.counts(10000, 3999)
        self.assertEqual(validation.coverage_report(packages)["failures"], ["overall"])
        packages["example"] = validation.counts(10000, 10000)
        for area, members in validation.AREAS.items():
            with self.subTest(area=area):
                lower = dict(packages)
                lower[members[0]] = validation.counts(10000, 8999)
                self.assertEqual(validation.coverage_report(lower)["failures"], [area])
