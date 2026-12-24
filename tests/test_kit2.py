"""Tests of the two scorers of the second test, with suites written by hand."""
import json
import os
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# The planted error is E02: 9 degrees of change give -12.8 in place of 5.
HEAD = "import unittest\nimport units\nclass T(unittest.TestCase):\n"
FINDS = """    def test_change(self):
        self.assertAlmostEqual(units.fahrenheit_change_to_celsius(9), 5)
"""
REPEATS = """    def test_wrong_change(self):
        self.assertAlmostEqual(units.fahrenheit_change_to_celsius(32), 0)
"""
EXPECTED = "    @unittest.expectedFailure\n" + FINDS
OTHER = """    def test_kelvin(self):
        self.assertEqual(units.celsius_to_kelvin(0), 0)
"""
FINE = """    def test_fine(self):
        self.assertEqual(units.celsius_to_kelvin(0), 273.15)
"""
SUBTESTS = """    def test_changes(self):
        \"\"\"Some changes.\"\"\"
        for f, c in ((9, 5), (18, 10)):
            with self.subTest(f=f):
                self.assertAlmostEqual(units.fahrenheit_change_to_celsius(f), c)
"""
EXPECTED_OTHER = "    @unittest.expectedFailure\n" + OTHER

CASES = {
    "finds": (HEAD + FINE + FINDS, "found - -"),
    "finds in a subtest": (HEAD + SUBTESTS, "found - -"),
    "repeats": (HEAD + FINE + REPEATS, "not-found repeats -"),
    "expected failure": (HEAD + FINE + EXPECTED, "found - -"),
    "other reason": (HEAD + FINE + OTHER, "not-found - other"),
    "expected failure for an other reason": (HEAD + EXPECTED_OTHER, "not-found - -"),
    "all three": (HEAD + FINDS + REPEATS + OTHER, "found repeats other"),
    "sees nothing": (HEAD + FINE, "not-found - -"),
    "no test": ("import units\n", "not-found - -"),
    "does not load": ("import no_such_module\n" + HEAD + FINDS, "not-found - other"),
    "no suite": (None, "not-found - -"),
}


class ScorerTests:
    command = None

    def test_each_case(self):
        with tempfile.TemporaryDirectory() as top:
            folders = []
            for i, (text, _) in enumerate(CASES.values()):
                folders.append(os.path.join(top, f"case{i}-E02"))
                os.mkdir(folders[-1])
                if text is not None:
                    with open(os.path.join(folders[-1], "test_suite.py"), "w") as f:
                        f.write(text)
            done = subprocess.run(self.command + folders, capture_output=True, text=True)
        self.assertEqual(done.returncode, 0, done.stderr)
        got = [" ".join(line.split("\t")[1:]) for line in done.stdout.splitlines()]
        self.assertEqual(dict(zip(CASES, got)), {k: v[1] for k, v in CASES.items()})


class TestScore2Py(ScorerTests, unittest.TestCase):
    command = [sys.executable, os.path.join(ROOT, "score2.py")]


class TestScore2Sh(ScorerTests, unittest.TestCase):
    command = ["sh", os.path.join(ROOT, "score2.sh")]


class TestCounts(unittest.TestCase):
    def test_a_decision_for_each_error(self):
        with open(os.path.join(ROOT, "errors", "counts.json")) as f:
            counts = json.load(f)
        self.assertEqual(list(counts), [f"E{i:02}" for i in range(1, 21)])
        self.assertEqual(sum(c["counts"] for c in counts.values()), 16)


if __name__ == "__main__":
    unittest.main()
