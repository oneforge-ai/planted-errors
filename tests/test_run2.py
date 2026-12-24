import json
import os
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOLS = ("git python3 env sh date sleep mkdir cp cat dirname basename touch readlink").split()
RESULT = """touch test_suite.py
echo '{"type":"result","subtype":"success","total_cost_usd":0.05}'"""


class AgentTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.top = folder.name
        self.kit = os.path.join(self.top, "a", "kit")
        shutil.copytree(ROOT, self.kit, ignore=shutil.ignore_patterns(".git", "__pycache__"))
        self.new = os.path.join(self.top, "b", "new")
        self.bin = os.path.join(self.top, "bin")
        os.mkdir(self.bin)
        for tool in TOOLS:
            os.symlink(sys.executable if tool == "python3" else shutil.which(tool), os.path.join(self.bin, tool))
        self.log = os.path.join(self.top, "log")
        self.env = {"PATH": self.bin, "LOG": self.log, "HOME": self.top}

    def false_claude(self, body):
        path = os.path.join(self.bin, "claude")
        with open(path, "w") as f:
            f.write('#!/bin/sh\necho x >> "$LOG"\n' + body + "\n")
        os.chmod(path, 0o755)

    def starts(self):
        if not os.path.exists(self.log):
            return 0
        with open(self.log) as f:
            return len(f.readlines())

    def run_it(self, *command):
        return subprocess.run(command, cwd=self.kit, env=self.env, timeout=60,
                              capture_output=True, text=True)

    def results(self):
        return sorted(os.listdir(os.path.join(self.new, "results")))

    def runs(self):
        found = []
        for name in self.results():
            with open(os.path.join(self.new, "results", name, "run.json")) as f:
                found.append(json.load(f))
        return found


class TestRun2(AgentTest):
    def assert_refused(self, *arguments, message):
        done = self.run_it("./run2.py", *arguments)
        self.assertNotEqual(done.returncode, 0)
        self.assertIn(message, done.stderr)
        self.assertNotIn("Traceback", done.stderr)
        self.assertEqual(self.starts(), 0)

    def test_each_run_is_saved_in_the_new_folder(self):
        self.false_claude(RESULT)
        old = sorted(os.listdir(os.path.join(self.kit, "runs-2")))
        done = self.run_it("./run2.py", self.new, "23:59")
        self.assertEqual((done.returncode, self.starts()), (0, 64), done.stdout + done.stderr)
        self.assertEqual(self.results(), old)
        self.assertEqual({(r["cost_usd"], r["suite"], r["exit_code"]) for r in self.runs()}, {(0.05, True, 0)})
        self.assertFalse(os.path.exists(os.path.join(self.kit, "results")))
        self.assertIn("all runs 3.20 USD", done.stdout)

    def test_no_claude_is_refused(self):
        self.assert_refused(self.new, "23:59", message="not in PATH")

    def test_a_wrong_time_is_refused(self):
        self.false_claude(RESULT)
        for value in ("x", "25:00", "17", ""):
            with self.subTest(value=value):
                self.assert_refused(self.new, value, message="must be a time")

    def test_a_time_that_is_over_is_refused_in_both_forms(self):
        self.false_claude(RESULT)
        for value in ("0:00", "00:00"):
            with self.subTest(value=value):
                self.assert_refused(self.new, value, message="It is after 00:00")

    def test_a_folder_inside_the_kit_is_refused(self):
        self.false_claude(RESULT)
        os.symlink(self.kit, os.path.join(self.top, "link"))
        for folder in ("out", os.path.join(self.kit, "x", "y"), os.path.join(self.top, "link", "out")):
            with self.subTest(folder=folder):
                self.assert_refused(folder, "23:59", message="outside of the kit")

    def test_a_folder_that_exists_is_refused(self):
        self.false_claude(RESULT)
        os.makedirs(self.new)
        self.assert_refused(self.new, "23:59", message="exists")

    def test_a_run_with_no_cost_counts_as_its_limit(self):
        self.false_claude("printf '{\"type\":\"res'; kill -9 $$")
        done = self.run_it("./run2.py", self.new, "23:59")
        self.assertEqual(self.starts(), 20, done.stdout)
        self.assertEqual({(r["cost_usd"], r["exit_code"]) for r in self.runs()}, {(None, -9)})
        table = self.run_it("./score2.py", "--table",
                            *[os.path.join(self.new, "results", n) for n in self.results()])
        self.assertIn("The cost of 20 runs is not known", table.stdout, table.stderr)

    def test_a_failure_before_the_agent_does_not_stop_the_other_runs(self):
        self.false_claude(RESULT)
        os.remove(os.path.join(self.kit, "short", "units.md"))
        done = self.run_it("./run2.py", self.new, "23:59")
        self.assertEqual(done.returncode, 1)
        self.assertIn("FileNotFoundError", done.stdout)
        self.assertEqual(len(self.results()), self.starts())
        self.assertGreater(self.starts(), 20)


class TestStop(AgentTest):
    def stop_after_ten_starts(self, signals, body):
        self.false_claude(body)
        run = subprocess.Popen(["./run2.py", self.new, "23:59"], cwd=self.kit, env=self.env,
                               start_new_session=True, text=True,
                               stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        self.addCleanup(run.stdout.close)
        end = time.monotonic() + 30
        while self.starts() < 10 and time.monotonic() < end:
            time.sleep(0.05)
        time.sleep(0.5)
        for number in signals:
            os.killpg(run.pid, number)
            time.sleep(1)
        output = run.communicate(timeout=30)[0]
        self.assertEqual(run.returncode, 130, output)
        self.assertNotIn("Traceback", output)
        self.assertEqual(self.starts(), 10)
        self.assertEqual(len(self.results()), 10)
        return output

    def test_one_ctrl_c_starts_no_more_run_and_saves_the_open_ones(self):
        self.stop_after_ten_starts([signal.SIGINT], "touch test_suite.py; exec sleep 20")
        self.assertEqual({(r["suite"], r["cost_usd"]) for r in self.runs()}, {(True, None)})

    def test_the_end_of_the_terminal_stops_the_runs_too(self):
        self.stop_after_ten_starts([signal.SIGHUP], "exec sleep 20")

    def test_a_second_ctrl_c_kills_an_agent_that_does_not_stop(self):
        self.stop_after_ten_starts([signal.SIGINT, signal.SIGINT], "trap '' INT; sleep 20")
        self.assertEqual({r["exit_code"] for r in self.runs()}, {-signal.SIGKILL})


class TestRunAgent(AgentTest):
    def test_a_good_run(self):
        self.false_claude(RESULT)
        done = self.run_it("./run_agent.sh", "x", self.new)
        self.assertEqual((done.returncode, done.stderr), (0, ""))
        self.assertTrue(os.path.exists(os.path.join(self.new, "work", "test_suite.py")))
        self.assertFalse(os.path.exists(os.path.join(self.new, "failed")))

    def test_a_failure_gives_its_message_and_its_exit_code(self):
        self.false_claude("echo 'no login' >&2; exit 7")
        done = self.run_it("./run_agent.sh", "x", self.new)
        self.assertEqual(done.returncode, 7)
        self.assertIn("no login", done.stderr)
        self.assertTrue(os.path.exists(os.path.join(self.new, "end")))

    def test_a_folder_inside_the_kit_is_refused(self):
        self.false_claude(RESULT)
        done = self.run_it("./run_agent.sh", "x", "runs/new/1")
        self.assertNotEqual(done.returncode, 0)
        self.assertIn("outside of the kit", done.stderr)
        self.assertEqual(self.starts(), 0)
        self.assertFalse(os.path.exists(os.path.join(self.kit, "runs", "new")))


if __name__ == "__main__":
    unittest.main()
