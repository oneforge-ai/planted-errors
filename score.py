#!/usr/bin/env python3
"""Score test suites against the planted errors.

Usage: score.py <suite.py> [<suite.py> ...]

A suite is one file for unittest that imports the modules of code/. It runs in
a new folder with a copy of the code: three times with the correct code, and
one time with each error of errors/. The suite finds an error if it does not
pass (also if it does not end in 60 seconds, two times: the second time, it
runs alone). A suite that does not pass each time on the correct code, or that
runs no test, gets no score.

Output, with tabs: the name of the suite (its folder, or the folder above a
folder "work"), then "correct" and "passes" or "no-score", or the id of an
error and "found" or "missed". The totals, each timeout, and the cause of each
"no-score" go to stderr.
"""
import glob
import os
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.abspath(__file__))
CORRECT_RUNS = 3
TIMEOUT = 60
WORKERS = 6

PASSES = "passes"
FAILS = "fails"
NO_TEST = "runs no test of unittest"
TIMED_OUT = "does not end before the timeout"
NO_TESTS_RAN = 5

RUNNER = """
import os, sys, unittest
folder = os.getcwd()
sys.path[0] = folder

class Result(unittest.TextTestResult):
    passed = 0

    def addSuccess(self, test):
        super().addSuccess(test)
        self.passed += 1

    def addExpectedFailure(self, test, err):
        super().addExpectedFailure(test, err)
        self.passed += 1

class Runner(unittest.TextTestRunner):
    resultclass = Result

result = unittest.main("test_suite", argv=["unittest"], testRunner=Runner, exit=False).result
if result.passed:
    open(os.path.join(os.path.dirname(folder), "passed"), "w").close()
sys.exit(not result.wasSuccessful())
"""


def outcome_of(suite, patch=None):
    with tempfile.TemporaryDirectory() as folder:
        work = os.path.join(folder, "work")
        shutil.copytree(os.path.join(ROOT, "code"), work,
                        ignore=shutil.ignore_patterns("__pycache__"))
        if patch:
            subprocess.run(["git", "apply", patch], cwd=work, check=True,
                           env=dict(os.environ, GIT_CEILING_DIRECTORIES=folder))
        shutil.copy(suite, os.path.join(work, "test_suite.py"))
        env = {k: v for k, v in os.environ.items() if not k.startswith("PYTHON")}
        try:
            done = subprocess.run(
                [sys.executable, "-B", "-c", RUNNER], cwd=work, env=env,
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=TIMEOUT)
        except subprocess.TimeoutExpired:
            return TIMED_OUT
        if done.returncode not in (0, NO_TESTS_RAN):
            return FAILS
        return PASSES if os.path.exists(os.path.join(folder, "passed")) else NO_TEST


def name_of(suite):
    folder = os.path.dirname(os.path.abspath(suite))
    above = os.path.dirname(folder)
    if os.path.basename(folder) == "work" and os.path.basename(above):
        folder = above
    return os.path.basename(folder)


def score(suite):
    """Give None for a suite with no score, or {id of the error: found}."""
    suite = os.path.abspath(suite)
    for _ in range(CORRECT_RUNS):
        outcome = outcome_of(suite)
        if outcome != PASSES:
            print(f"{name_of(suite)}: no score, it {outcome} on the correct code", file=sys.stderr)
            return None
    patches = sorted(glob.glob(os.path.join(ROOT, "errors", "*.patch")))
    with ThreadPoolExecutor(WORKERS) as pool:
        outcomes = list(pool.map(lambda p: outcome_of(suite, p), patches))
    found = {}
    for patch, outcome in zip(patches, outcomes):
        error = os.path.basename(patch)[:-len(".patch")]
        if outcome == TIMED_OUT:
            outcome = outcome_of(suite, patch)
            print(f"{name_of(suite)}: timeout with {error}; alone, it {outcome}", file=sys.stderr)
        found[error] = outcome != PASSES
    return found


def main(suites):
    if not suites:
        sys.exit(__doc__)
    for suite in suites:
        if not os.path.isfile(suite):
            sys.exit(f"{suite} is not a file: give the path of a suite such as runs/haiku-2/test_suite.py")
    for suite in suites:
        name = name_of(suite)
        result = score(suite)
        if result is None:
            print(f"{name}\tcorrect\tno-score")
            continue
        print(f"{name}\tcorrect\tpasses")
        for error, found in result.items():
            print(f"{name}\t{error}\t{'found' if found else 'missed'}")
        print(f"{name}: {sum(result.values())} of {len(result)}", file=sys.stderr)


if __name__ == "__main__":
    main(sys.argv[1:])
