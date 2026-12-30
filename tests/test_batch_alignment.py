"""Regressions for batch alignment."""

import json
import unittest
from pathlib import Path

from axispactforge import analyze

ROOT = Path(__file__).resolve().parents[1] / "examples"


def example(name="batch_alignment"):
    return json.loads((ROOT / (name + ".json")).read_text(encoding="utf-8"))


class BatchAlignmentTests(unittest.TestCase):
    def test_published_report_and_input_stability(self):
        data = example()
        self.assertEqual(analyze(data, ROOT), example("batch_alignment.report"))
        self.assertEqual(data, example())

    def test_alignment_checked_once_per_sample(self):
        got = analyze(example(), ROOT)
        self.assertEqual(got["summary"]["violations"], 1)
        self.assertEqual(got["details"]["samples"][0]["errors"][0]["symbol"], "B")

    def test_inclusive_bounds_and_step(self):
        data = example()
        for batch in [1, 2, 4, 7, 8, 10]:
            for out in data["samples"][0]["outputs"].values():
                out["sizes"][0] = batch
            self.assertEqual(analyze(data, ROOT)["ok"], batch in [2, 4, 8])

    def test_consistency_error_is_not_suppressed(self):
        data = example()
        data["samples"][0]["outputs"]["mask"]["sizes"][0] = 4
        errors = analyze(data, ROOT)["details"]["samples"][0]["errors"]
        self.assertEqual([e["reason"] for e in errors], ["size", "symbol_rule"])

    def test_impossible_or_undeclared_symbols(self):
        for rules in [
            None,
            {"Z": {"min": 1}},
            {"B": {}},
            {"B": {"max": False}},
            {"B": {"max": 7, "min": 5, "multiple_of": 4}},
            {"B": {"mni": 4}},
        ]:
            with self.subTest(rules=rules), self.assertRaises(ValueError):
                analyze(dict(example(), symbol_rules=rules), ROOT)
        data = example()
        data["contract"]["mask"] = None
        with self.assertRaises(ValueError):
            analyze(data, ROOT)
