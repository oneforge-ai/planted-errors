import contextlib
import io
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import score

HEAD = "import os, sys, unittest\nimport units\n"
CLASS = "class T(unittest.TestCase):\n"
KELVIN = "    def test_kelvin(self):\n        self.assertAlmostEqual(units.celsius_to_kelvin(0), 273.15)\n"
SKIPPED = "    @unittest.skip('later')\n    def test_later(self):\n        pass\n"

NO_SCORE = [["correct", "no-score"]]
SUITES = {
    "ends at import": (HEAD + "sys.exit(0)\n", NO_SCORE),
    "ends in a test": (HEAD + CLASS + "    def test_end(self):\n        os._exit(0)\n", NO_SCORE),
    "skips all": (HEAD + CLASS + SKIPPED, NO_SCORE),
    "function only": (HEAD + "def test_kelvin():\n    assert units.celsius_to_kelvin(0) == 273.15\n", NO_SCORE),
    "skips one": (HEAD + CLASS + KELVIN + SKIPPED, ["E01"]),
    "docstring": (HEAD + CLASS + KELVIN.replace(":\n", ":\n        'Zero degrees.'\n", 1), ["E01"]),
    "expected failure": (HEAD + CLASS + "    @unittest.expectedFailure\n    def test_no(self):\n"
                         "        self.fail()\n", []),
    "prints bytes": (HEAD + CLASS + KELVIN + "        os.write(1, b'\\xff\\n')\n"
                     "        os.write(2, b'\\xff\\n')\n", ["E01"]),
    "reads the description": (HEAD + CLASS + KELVIN + "        open('DESCRIPTION.md').close()\n", ["E01"]),
    "plain assert": (HEAD + CLASS + "    def test_kelvin(self):\n"
                     "        assert units.celsius_to_kelvin(0) == 273.15\n", ["E01"]),
}


class SuiteTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.top = folder.name

    def write(self, text, *folders):
        folder = os.path.join(self.top, *folders)
        os.makedirs(folder)
        path = os.path.join(folder, "test_suite.py")
        with open(path, "w") as f:
            f.write(text)
        return path


class TestFirstScorers(SuiteTest):
    def run_it(self, scorer, *suites):
        done = subprocess.run([os.path.join(ROOT, scorer), *suites], capture_output=True, text=True,
                              env=dict(os.environ, PYTHONOPTIMIZE="1"))
        self.assertEqual(done.returncode, 0, done.stderr)
        return done

    def test_both_scorers_give_the_expected_marks(self):
        paths = [self.write(text, name) for name, (text, _) in SUITES.items()]
        for scorer in ("score.py", "score.sh"):
            rows = [line.split("\t") for line in self.run_it(scorer, *paths).stdout.splitlines()]
            for name, (_, expected) in SUITES.items():
                with self.subTest(scorer=scorer, suite=name):
                    marks = [row[1:] for row in rows if row[0] == name]
                    if expected != NO_SCORE:
                        self.assertEqual(marks.pop(0), ["correct", "passes"])
                        self.assertEqual(len(marks), 20)
                        marks = [error for error, mark in marks if mark == "found"]
                    self.assertEqual(marks, expected)

    def test_a_suite_in_work_has_the_name_of_its_run(self):
        paths = [self.write("", run, "work") for run in ("haiku", "sonnet")]
        for scorer in ("score.py", "score.sh"):
            with self.subTest(scorer=scorer):
                rows = self.run_it(scorer, *paths).stdout.splitlines()
                self.assertEqual([row.split("\t")[0] for row in rows], ["haiku", "sonnet"])

    def test_the_message_gives_the_cause(self):
        fails = self.write(HEAD + CLASS + "    def test_no(self):\n        self.fail()\n", "fails")
        empty = self.write("", "empty")
        self.assertEqual(self.run_it("score.py", fails, empty).stderr.splitlines(),
                         ["fails: no score, it fails on the correct code",
                          "empty: no score, it runs no test of unittest on the correct code"])


class TestTimeout(SuiteTest):
    def scores_with(self, second):
        calls = []

        def outcome_of(suite, patch=None):
            calls.append(patch)
            if patch is None or not patch.endswith("E07.patch"):
                return score.PASSES
            return score.TIMED_OUT if calls.count(patch) == 1 else second

        with mock.patch.object(score, "outcome_of", outcome_of), \
                contextlib.redirect_stderr(io.StringIO()) as messages:
            result = score.score("/x/slow/test_suite.py")
        self.assertIn("slow: timeout with E07", messages.getvalue())
        self.assertEqual(calls[-1][-len("E07.patch"):], "E07.patch")
        return result["E07"]

    def test_only_the_second_run_alone_counts(self):
        self.assertFalse(self.scores_with(score.PASSES))
        self.assertTrue(self.scores_with(score.FAILS))
        self.assertTrue(self.scores_with(score.TIMED_OUT))

    def test_a_suite_that_does_not_end_is_timed_out(self):
        suite = self.write("import time\ntime.sleep(20)\n", "slow")
        with mock.patch.object(score, "TIMEOUT", 1):
            self.assertEqual(score.outcome_of(suite), score.TIMED_OUT)


class TestSecondScorers(SuiteTest):
    def test_a_wrong_argument_is_an_error(self):
        suite = self.write("", "A-haiku-E02")
        self.write("", "A-haiku-E99")
        wrong = (suite, os.path.join(self.top, "A-haiku-E1"), os.path.join(self.top, "A-haiku-E99"), "--help")
        for scorer in ("score2.py", "score2.sh"):
            for argument in wrong:
                with self.subTest(scorer=scorer, argument=argument):
                    done = subprocess.run([os.path.join(ROOT, scorer), os.path.dirname(suite), argument],
                                          capture_output=True, text=True)
                    self.assertNotEqual(done.returncode, 0)
                    self.assertEqual(done.stdout, "")
                    self.assertIn("is not a run folder", done.stderr)

    def test_the_table_names_the_missing_runs(self):
        run = shutil.copytree(os.path.join(ROOT, "runs-2", "A-haiku-E02"), os.path.join(self.top, "A-haiku-E02"))
        done = subprocess.run([os.path.join(ROOT, "score2.py"), "--table", run], capture_output=True, text=True)
        self.assertIn("Missing for A, claude-haiku-5-5: 15 of 16 runs (E01, E04, ", done.stdout, done.stderr)


if __name__ == "__main__":
    unittest.main()
