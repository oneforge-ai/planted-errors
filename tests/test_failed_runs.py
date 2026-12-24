import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

from tests.test_run2 import RESULT, TOOLS, AgentTest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import score

GOOD_SUITE = """import unittest
import units
class T(unittest.TestCase):
    def test_kelvin(self):
        self.assertAlmostEqual(units.celsius_to_kelvin(0), 273.15)
"""
NO_LOGIN = """echo '{"type":"result","subtype":"success","is_error":true,"total_cost_usd":0,"result":"no login"}'"""


class TestTable(unittest.TestCase):
    def table(self, changes):
        with tempfile.TemporaryDirectory() as top:
            folders = []
            for name, fields in changes.items():
                folders.append(shutil.copytree(os.path.join(ROOT, "runs-2", name), os.path.join(top, name)))
                path = os.path.join(folders[-1], "run.json")
                with open(path) as f:
                    run = json.load(f)
                with open(path, "w") as f:
                    json.dump({**run, **fields}, f)
            done = subprocess.run([os.path.join(ROOT, "score2.py"), "--table", *folders],
                                  capture_output=True, text=True)
        self.assertEqual(done.returncode, 0, done.stderr)
        return done.stdout

    def test_a_failed_run_is_in_no_row(self):
        failures = {"exit code": {"exit_code": 1}, "error": {"exit_code": 0, "is_error": True},
                    "no result": {"exit_code": 0, "result": None}}
        for name, fields in failures.items():
            with self.subTest(failure=name):
                table = self.table({"A-haiku-E01": {}, "A-haiku-E02": {"exit_code": 0}, "A-haiku-E04": fields})
                self.assertIn("| A | claude-haiku-5-5 | 2 | 2 (100 %) | 0 |", table)
                self.assertIn("Failed or stopped for A, claude-haiku-5-5: 1 runs (E04)", table)

    def test_failed_runs_with_one_cause_are_in_one_line_with_the_cause(self):
        failure = {"exit_code": 1, "cause": "no login", "cost_usd": 0.25}
        table = self.table({"B-sonnet-E01": failure, "B-sonnet-E02": failure})
        self.assertNotIn("| B |", table)
        self.assertIn("All 2 runs together: 0.50 USD.", table)
        self.assertIn("Failed or stopped for B, claude-sonnet-5-6: 2 runs (E01, E02), "
                      "exit code 1: no login", table)
        self.assertIn("start run2.py again", table)

    def test_a_group_with_no_run_is_missing(self):
        table = self.table({"A-haiku-E01": {}})
        self.assertIn("Missing for A, claude-haiku-5-5: 15 of 16 runs", table)
        for group in ("A, claude-sonnet-5-6", "B, claude-haiku-5-5", "B, claude-sonnet-5-6"):
            self.assertIn(f"Missing for {group}: 16 of 16 runs", table)


class TestFailedAgents(AgentTest):
    def failed_test(self, body):
        self.false_claude(body)
        done = self.run_it("./run2.py", self.new, "23:59")
        self.assertEqual(done.returncode, 1, done.stdout)
        return done.stdout

    def test_the_cause_of_each_failed_run_is_shown(self):
        output = self.failed_test("echo warning >&2; echo unknown option >&2; exit 1")
        self.assertIn("A-haiku-E01: failed or stopped, unknown option. "
                      f"See err.txt and out.jsonl in {self.new}/01", output)
        self.assertIn("20 of them failed or stopped", output)

    def test_an_error_in_the_result_is_a_failed_run(self):
        for end in ("exit 0", "exit 1"):
            with self.subTest(end=end):
                self.new = os.path.join(self.top, "b", end)
                output = self.failed_test(NO_LOGIN + "\n" + end)
                self.assertIn("failed or stopped, no login.", output)
                self.assertIn("64 of them failed or stopped", output)

    def test_one_failed_run_does_not_hide_in_the_good_runs(self):
        output = self.failed_test(RESULT + '\ncase $PWD in */07/work) exit 3 ;; esac')
        self.assertIn("64 of 64 runs have a result", output)
        self.assertIn("1 of them failed or stopped", output)
        table = self.run_it("./score2.py", "--table",
                            *[os.path.join(self.new, "results", n) for n in self.results()])
        self.assertIn("| A | claude-haiku-5-5 | 15 |", table.stdout, table.stderr)
        self.assertIn("(E09), exit code 3: no message", table.stdout)


class TestPlaces(AgentTest):
    def test_a_folder_beside_the_kit_is_refused(self):
        self.false_claude(RESULT)
        for command in (("./run2.py", "../new", "23:59"), ("./run_agent.sh", "x", "../new")):
            with self.subTest(command=command[0]):
                done = self.run_it(*command)
                self.assertNotEqual(done.returncode, 0)
                self.assertIn("beside the kit", done.stderr)
                self.assertEqual(self.starts(), 0)
                self.assertFalse(os.path.exists(os.path.join(self.top, "a", "new")))

    def test_a_suite_in_the_top_folder_work_has_a_name(self):
        self.assertEqual(score.name_of("/work/test_suite.py"), "work")
        self.assertEqual(score.name_of("/x/run/work/test_suite.py"), "run")
        suite = os.path.join(self.top, "test_suite.py")
        with open(suite, "w") as f:
            f.write(GOOD_SUITE)
        bin = os.path.join(self.top, "false")
        os.mkdir(bin)
        with open(os.path.join(bin, "readlink"), "w") as f:
            f.write("#!/bin/sh\necho /work/test_suite.py\n")
        os.chmod(f.name, 0o755)
        done = subprocess.run([os.path.join(ROOT, "score.sh"), suite], capture_output=True, text=True,
                              env={**os.environ, "PATH": bin + os.pathsep + os.environ["PATH"]})
        self.assertEqual(done.stdout.splitlines()[0], "work\tcorrect\tpasses", done.stderr)


class TestOtherSystems(unittest.TestCase):
    def assert_the_tests_pass(self, python, absent=()):
        with tempfile.TemporaryDirectory() as bin:
            for tool in {*TOOLS, "bash", "kill"} - {"python3", *absent}:
                if shutil.which(tool):
                    os.symlink(shutil.which(tool), os.path.join(bin, tool))
            with open(os.path.join(bin, "python3"), "w") as f:
                f.write(python)
            os.chmod(f.name, 0o755)
            done = subprocess.run([sys.executable, "-m", "unittest",
                                   "tests.test_run2.TestRun2.test_a_time_that_is_over_is_refused_in_both_forms"],
                                  cwd=ROOT, env={**os.environ, "PATH": bin}, capture_output=True, text=True)
        self.assertEqual(done.returncode, 0, done.stderr)

    def test_a_system_with_no_program_file_kill(self):
        self.assert_the_tests_pass(f'#!/bin/sh\nexec {sys.executable} "$@"\n', absent=["kill"])

    @unittest.skipUnless(shutil.which("bash"), "this system has no bash")
    def test_a_python3_that_is_a_script_of_bash(self):
        self.assert_the_tests_pass(f'#!/usr/bin/env bash\nexec {sys.executable} "$@"\n')


class TestMessages(AgentTest):
    def test_run_agent_names_the_files_of_a_failed_run(self):
        self.false_claude(NO_LOGIN + "\nexit 1")
        done = self.run_it("./run_agent.sh", "x", self.new)
        self.assertEqual(done.returncode, 1)
        self.assertIn(f"out.jsonl in {self.new}", done.stderr)

    def test_run_agent_gives_the_path_of_the_suite(self):
        self.false_claude(RESULT)
        self.assertIn(f"{self.new}/work/test_suite.py", self.run_it("./run_agent.sh", "x", self.new).stdout)
        self.false_claude("exit 0")
        self.assertIn("no suite", self.run_it("./run_agent.sh", "x", self.new + "2").stdout)

    def test_run_agent_refuses_an_empty_or_absent_argument(self):
        self.false_claude(RESULT)
        for arguments in (("x", ""), ("", self.new), ("x",), ()):
            with self.subTest(arguments=arguments):
                done = subprocess.run([os.path.join(self.kit, "run_agent.sh"), *arguments], cwd=self.top,
                                      env=self.env, timeout=10, capture_output=True, text=True)
                self.assertEqual(done.returncode, 2)
                self.assertIn("Usage", done.stderr)
        self.assertEqual(self.starts(), 0)

    def test_score_refuses_an_argument_that_is_not_a_file(self):
        done = self.run_it("./score.py", "runs/haiku-2", "runs/haiku-3/test_suite.py")
        self.assertNotEqual(done.returncode, 0)
        self.assertEqual(done.stdout, "")
        self.assertIn("runs/haiku-2 is not a file", done.stderr)
        self.assertNotIn("Traceback", done.stderr)


if __name__ == "__main__":
    unittest.main()
