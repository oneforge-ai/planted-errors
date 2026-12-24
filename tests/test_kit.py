"""Tests of the kit itself: the errors, the proof, and the two scorers."""
import json
import os
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

GOOD = """
import unittest
import units
class T(unittest.TestCase):
    def test_kelvin(self):
        self.assertAlmostEqual(units.celsius_to_kelvin(0), 273.15)
"""
FAILS_ON_CORRECT = GOOD.replace("273.15", "273.0")
NO_TEST = "import units\n"
DOES_NOT_LOAD = "import no_such_module\n"
FLAT = "import unittest\nclass T(unittest.TestCase):\n    def test_nothing(self):\n        pass\n"


def lines(command, text):
    """Write the suite to <folder>/case/test_suite.py and score it."""
    with tempfile.TemporaryDirectory() as folder:
        os.mkdir(os.path.join(folder, "case"))
        suite = os.path.join(folder, "case", "test_suite.py")
        with open(suite, "w") as f:
            f.write(text)
        done = subprocess.run(command + [suite], capture_output=True, text=True)
        if done.returncode:
            raise AssertionError(done.stderr)
        return [line.split("\t") for line in done.stdout.splitlines()]


class ScorerTests:
    """The same cases for each scorer."""
    command = None

    def test_suite_that_fails_on_the_correct_code_gets_no_score(self):
        self.assertEqual(lines(self.command, FAILS_ON_CORRECT), [["case", "correct", "no-score"]])

    def test_suite_with_no_test_gets_no_score(self):
        self.assertEqual(lines(self.command, NO_TEST), [["case", "correct", "no-score"]])

    def test_suite_that_does_not_load_gets_no_score(self):
        self.assertEqual(lines(self.command, DOES_NOT_LOAD), [["case", "correct", "no-score"]])

    def test_suite_that_checks_one_function_finds_its_error_only(self):
        result = lines(self.command, GOOD)
        self.assertEqual(result[0], ["case", "correct", "passes"])
        self.assertEqual([r[1] for r in result[1:]], [f"E{i:02}" for i in range(1, 21)])
        self.assertEqual([r[1] for r in result if r[2] == "found"], ["E01"])

    def test_suite_that_checks_nothing_finds_no_error(self):
        self.assertEqual([r for r in lines(self.command, FLAT) if r[2] == "found"], [])


class TestScorePy(ScorerTests, unittest.TestCase):
    command = [sys.executable, os.path.join(ROOT, "score.py")]


class TestScoreSh(ScorerTests, unittest.TestCase):
    command = ["sh", os.path.join(ROOT, "score.sh")]


class TestErrors(unittest.TestCase):
    def test_20_errors_each_with_a_patch_and_a_check(self):
        with open(os.path.join(ROOT, "errors", "errors.json")) as f:
            errors = json.load(f)
        self.assertEqual([e["id"] for e in errors], [f"E{i:02}" for i in range(1, 21)])
        patches = sorted(n for n in os.listdir(os.path.join(ROOT, "errors")) if n.endswith(".patch"))
        self.assertEqual(patches, [e["id"] + ".patch" for e in errors])

    def test_each_error_changes_the_behavior(self):
        done = subprocess.run([sys.executable, os.path.join(ROOT, "prove.py")],
                              capture_output=True, text=True)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertEqual(done.stdout.splitlines()[-1], "20 of 20")


if __name__ == "__main__":
    unittest.main()
