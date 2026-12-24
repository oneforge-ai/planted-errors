#!/usr/bin/env python3
"""Score test suites against the planted errors.

Usage: score.py <suite.py> [<suite.py> ...]

A suite is one file for unittest that imports the modules of code/. It runs in
a new folder with a copy of the code: three times with the correct code, and
one time with each error of errors/. The suite finds an error if it does not
pass (also if it does not end in 60 seconds). A suite that does not pass each
time on the correct code, or that has no test, gets no score.

Output, with tabs: the name of the suite (its folder), then "correct" and
"passes" or "no-score", or the id of an error and "found" or "missed".
The totals go to stderr.
"""
import glob
import os
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.abspath(__file__))
CORRECT_RUNS = 3
TIMEOUT = 60
WORKERS = 6


def passes(suite, patch=None):
    """Run the suite in a new folder. True if it has a test and all pass."""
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
                [sys.executable, "-B", "-m", "unittest", "test_suite"],
                cwd=work, env=env, capture_output=True, text=True, timeout=TIMEOUT)
        except subprocess.TimeoutExpired:
            return False
        ran = re.search(r"^Ran (\d+) test", done.stderr, re.MULTILINE)
        return done.returncode == 0 and bool(ran) and int(ran.group(1)) > 0


def score(suite):
    """Give None for a suite with no score, or {id of the error: found}."""
    suite = os.path.abspath(suite)
    if not all(passes(suite) for _ in range(CORRECT_RUNS)):
        return None
    patches = sorted(glob.glob(os.path.join(ROOT, "errors", "*.patch")))
    with ThreadPoolExecutor(WORKERS) as pool:
        results = pool.map(lambda p: not passes(suite, p), patches)
        return {os.path.basename(p)[:-len(".patch")]: found
                for p, found in zip(patches, results)}


def main(suites):
    if not suites:
        sys.exit(__doc__)
    for suite in suites:
        name = os.path.basename(os.path.dirname(os.path.abspath(suite)))
        result = score(suite)
        if result is None:
            print(f"{name}\tcorrect\tno-score")
            print(f"{name}: no score, it does not pass on the correct code", file=sys.stderr)
            continue
        print(f"{name}\tcorrect\tpasses")
        for error, found in result.items():
            print(f"{name}\t{error}\t{'found' if found else 'missed'}")
        print(f"{name}: {sum(result.values())} of {len(result)}", file=sys.stderr)


if __name__ == "__main__":
    main(sys.argv[1:])
