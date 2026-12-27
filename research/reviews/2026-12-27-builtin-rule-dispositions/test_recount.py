import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import recount


class DispositionChecks(unittest.TestCase):
    def setUp(self):
        self.rules = recount.index(recount.read("inventory.json")["rules"], "rule")
        self.measured = recount.read("summary.json")["rules"]
        self.decisions = recount.index(recount.read("decisions.json"), "rule")

    def test_requires_a_decision_for_every_rule(self):
        del self.decisions["format.em-dash-frequency"]
        with self.assertRaisesRegex(ValueError, "every builtin rule"):
            recount.verify_dispositions(self.rules, self.measured, self.decisions)

    def test_rejects_stability_with_insufficient_positive_references(self):
        row = self.decisions["filler.nominal-support"]
        row.update(disposition="stable", profile="strict")
        with self.assertRaisesRegex(ValueError, "filler.nominal-support: stability claim"):
            recount.verify_dispositions(self.rules, self.measured, self.decisions)

    def test_requires_the_hard_precision_threshold_for_a_gate(self):
        self.rules["filler.wordy-phrase"]["strict"] = "forbid"
        with self.assertRaisesRegex(ValueError, "filler.wordy-phrase: stability claim"):
            recount.verify_dispositions(self.rules, self.measured, self.decisions)

    def test_rejects_changed_reference_bytes(self):
        reference = (recount.HERE / "reference.json").read_bytes()
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)
            (path / "reference.json").write_bytes(reference + b"\n")
            with patch.object(recount, "HERE", path):
                with self.assertRaisesRegex(ValueError, "prereview digest differs"):
                    recount.read("reference.json")
