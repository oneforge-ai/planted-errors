#!/usr/bin/env python3
"""Score the suites of the second test (PLAN-2.md gives the rules).

Usage: score2.py [--table] [<run folder> ...]     (default: runs-2/*)

The name of a run folder ends with "-" and the id of its planted error. Its
test_suite.py runs three times on the correct module and three times on the
module with that error. Each line of output has, with tabs: the name of the
run, "found" or "not-found", "repeats" or "-", and "other" or "-".
--table gives the numbers of RESULT-2.md in place of the lines.
"""
import glob
import json
import os
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
import run2

TIMES = 3
TIMEOUT = 60
WORKERS = 8

# Runs in the folder of the suite. Writes {id of the test: outcome} to a file.
RUNNER = r"""
import json, sys, unittest
sys.path.insert(0, ".")
class Result(unittest.TestResult):
    def __init__(self):
        super().__init__()
        self.seen = {}
    def startTest(self, test):
        super().startTest(test)
        self.seen[test.id()] = "pass"
    def addFailure(self, test, err):
        self.seen[test.id()] = "fail"
    addError = addFailure
    def addSubTest(self, test, subtest, err):
        if err is not None:
            self.seen[test.id()] = "fail"
    def addExpectedFailure(self, test, err):
        self.seen[test.id()] = "expected failure"
    def addUnexpectedSuccess(self, test):
        self.seen[test.id()] = "unexpected success"
    def addSkip(self, test, reason):
        self.seen[test.id()] = "skip"
result = Result()
unittest.defaultTestLoader.loadTestsFromName("test_suite").run(result)
with open(sys.argv[1], "w") as f:
    json.dump(result.seen, f)
"""


def outcomes(suite, patch=None):
    """Run the suite one time. Give {id of the test: outcome}."""
    with tempfile.TemporaryDirectory() as folder:
        work = os.path.join(folder, "work")
        shutil.copytree(os.path.join(ROOT, "code"), work,
                        ignore=shutil.ignore_patterns("__pycache__"))
        if patch:
            subprocess.run(["git", "apply", patch], cwd=work, check=True,
                           env=dict(os.environ, GIT_CEILING_DIRECTORIES=folder))
        shutil.copy(suite, os.path.join(work, "test_suite.py"))
        env = {k: v for k, v in os.environ.items() if not k.startswith("PYTHON")}
        out = os.path.join(folder, "out.json")
        try:
            subprocess.run([sys.executable, "-B", "-c", RUNNER, out], cwd=work,
                           env=env, capture_output=True, timeout=TIMEOUT)
            with open(out) as f:
                return json.load(f)
        except (subprocess.TimeoutExpired, FileNotFoundError):
            return {"the suite does not end": "fail"}


def steady(suite, patch=None):
    """Run three times. A test whose outcome changes gets "unsteady"."""
    runs = [outcomes(suite, patch) for _ in range(TIMES)]
    names = set().union(*runs)
    return {n: runs[0].get(n) if len({r.get(n) for r in runs}) == 1 else "unsteady"
            for n in names}


def error_of(folder):
    return os.path.basename(os.path.abspath(folder)).rsplit("-", 1)[-1]


def patch_of(folder):
    return os.path.join(ROOT, "errors", error_of(folder) + ".patch")


def score(folder):
    """Give (found, repeats, other) for one run folder."""
    folder = os.path.abspath(folder)
    suite = os.path.join(folder, "test_suite.py")
    if not os.path.exists(suite):
        return False, False, False
    correct = steady(suite)
    planted = steady(suite, patch_of(folder))
    pairs = {(planted.get(n, "fail"), correct.get(n, "fail"))
             for n in set(correct) | set(planted)}
    return (bool(pairs & {("fail", "pass"), ("expected failure", "unexpected success")}),
            ("pass", "fail") in pairs,
            ("fail", "fail") in pairs)


def table(folders, results):
    """Print one row for each condition and model."""
    groups = {}
    errors = {}
    failures = {}
    total = costs_not_known = 0
    for folder, result in zip(folders, results):
        with open(os.path.join(folder, "run.json")) as f:
            run = json.load(f)
        group = (run["condition"], run["model"])
        errors.setdefault(group, set()).add(run["error"])
        total += run["cost_usd"] or 0
        costs_not_known += run["cost_usd"] is None
        if run2.failed(run):
            cause = f"exit code {run.get('exit_code')}: {run.get('cause', 'see last_answer in its run.json')}"
            failures.setdefault((*group, cause), []).append(run["error"])
        else:
            groups.setdefault(group, []).append((result, run["cost_usd"]))
    print("| Condition | Model | Errors that count | Found | Not found "
          "| Repeats the error | Other failure | Cost (USD) |")
    print("|---|---|---|---|---|---|---|---|")
    for (condition, model), rows in sorted(groups.items()):
        n = len(rows)
        found, repeats, other = (sum(r[0][i] for r in rows) for i in range(3))
        cost = sum(r[1] or 0 for r in rows)
        print(f"| {condition} | {model} | {n} | {found} ({100 * found / n:.0f} %) | {n - found} "
              f"| {repeats} | {other} | {cost:.2f} |")
    print(f"\nAll {len(folders)} runs together: {total:.2f} USD.")
    if costs_not_known:
        print(f"The cost of {costs_not_known} runs is not known, and it is not in the sum.")
    for (condition, model, cause), failed in sorted(failures.items()):
        print(f"Failed or stopped for {condition}, {model}: {len(failed)} runs ({', '.join(failed)}), {cause}")
    if failures:
        print("These runs are in no row. If their cost is known, it is in the sum. " + run2.HOW_TO_REPEAT)
    with open(os.path.join(ROOT, "errors", "counts.json")) as f:
        planned = [error for error, decision in json.load(f).items() if decision["counts"]]
    for condition, model in sorted({run[:2] for run in run2.plan()} | set(errors)):
        missing = [error for error in planned if error not in errors.get((condition, model), ())]
        if missing:
            print(f"Missing for {condition}, {model}: {len(missing)} of {len(planned)} runs "
                  f"({', '.join(missing)}).")


def main(args):
    as_table = "--table" in args
    folders = [a for a in args if a != "--table"] or sorted(glob.glob(os.path.join(ROOT, "runs-2", "*-E*")))
    for folder in folders:
        if not os.path.isdir(folder) or not os.path.exists(patch_of(folder)):
            sys.exit(f"{folder} is not a run folder: give a folder with a name such as A-haiku-E01")
        if as_table and not os.path.exists(os.path.join(folder, "run.json")):
            sys.exit(f"{folder} has no run.json, and the table needs it")
    with ThreadPoolExecutor(WORKERS) as pool:
        results = list(pool.map(score, folders))
    if as_table:
        table(folders, results)
        return
    for folder, (found, repeats, other) in zip(folders, results):
        print(os.path.basename(os.path.abspath(folder)), "found" if found else "not-found",
              "repeats" if repeats else "-", "other" if other else "-", sep="\t")


if __name__ == "__main__":
    main(sys.argv[1:])
