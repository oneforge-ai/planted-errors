import os
import subprocess
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

HEAD = "import atexit, os, sys, unittest\nimport units\n"
CLASS = "class T(unittest.TestCase):\n"
KELVIN = "        self.assertAlmostEqual(units.celsius_to_kelvin(0), 273.15)\n"
SUMMARY = "'test_kelvin ... ok\\n\\nRan 3 tests in 0.001s\\n\\nOK\\n'"
EMPTY_SUMMARY = "'\\nRan 0 tests in 0.000s\\n\\nNO TESTS RAN\\n'"
SKIPPED = "    @unittest.skip('later')\n    def test_later(self):\n        pass\n"

GOOD = {
    "stderr with no line break": HEAD + CLASS + "    def test_kelvin(self):\n"
                                 "        sys.stderr.write('checking')\n" + KELVIN,
    "stderr below sys": HEAD + CLASS + "    def test_kelvin(self):\n"
                        "        os.write(2, b'checking')\n" + KELVIN,
    "expected failure with stderr": HEAD + CLASS + "    @unittest.expectedFailure\n"
                                    "    def test_kelvin(self):\n        sys.stderr.write('checking')\n"
                                    "        self.assertNotAlmostEqual(units.celsius_to_kelvin(0), 273.15)\n",
    "text of an empty summary": HEAD + CLASS + "    def test_kelvin(self):\n"
                                f"        sys.stderr.write({EMPTY_SUMMARY})\n" + KELVIN,
    "skips more subtests than it has tests": HEAD + CLASS + "    def test_kelvin(self):\n"
                                             "        sys.stderr.write('checking')\n" + KELVIN +
                                             "    def test_subtests(self):\n        for i in range(3):\n"
                                             "            with self.subTest(i=i):\n"
                                             "                self.skipTest('later')\n",
}
NOT_GOOD = {
    "skips all after the text of a summary": HEAD + f"sys.stderr.write({SUMMARY})\n" + CLASS + SKIPPED,
    "skips all before the text of a summary": HEAD + f"atexit.register(sys.stderr.write, {SUMMARY})\n"
                                              + CLASS + SKIPPED,
    "ends after the text of a summary": HEAD + CLASS + "    def test_end(self):\n"
                                        f"        sys.stderr.write({SUMMARY})\n"
                                        "        sys.stderr.flush()\n        os._exit(0)\n",
    "ends at import after the text of a summary": HEAD + f"sys.stderr.write({SUMMARY})\nsys.exit(0)\n",
}


class TestTextOfASuite(unittest.TestCase):
    def marks(self, scorer, suites):
        with tempfile.TemporaryDirectory() as top:
            paths = []
            for name, text in suites.items():
                os.mkdir(os.path.join(top, name))
                paths.append(os.path.join(top, name, "test_suite.py"))
                with open(paths[-1], "w") as f:
                    f.write(text)
            done = subprocess.run([os.path.join(ROOT, scorer), *paths], capture_output=True, text=True)
        self.assertEqual(done.returncode, 0, done.stderr)
        rows = [line.split("\t") for line in done.stdout.splitlines()]
        return {name: dict(row[1:] for row in rows if row[0] == name) for name in suites}

    def test_the_text_of_a_good_suite_does_not_take_its_score(self):
        for scorer in ("score.py", "score.sh"):
            for name, marks in self.marks(scorer, GOOD).items():
                with self.subTest(scorer=scorer, suite=name):
                    self.assertEqual(marks.get("correct"), "passes")
                    self.assertEqual(marks.get("E01"), "found")

    def test_the_text_of_a_suite_does_not_give_it_a_score(self):
        for scorer in ("score.py", "score.sh"):
            for name, marks in self.marks(scorer, NOT_GOOD).items():
                with self.subTest(scorer=scorer, suite=name):
                    self.assertEqual(marks, {"correct": "no-score"})


if __name__ == "__main__":
    unittest.main()
