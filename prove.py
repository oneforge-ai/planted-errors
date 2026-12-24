#!/usr/bin/env python3
"""Prove that each planted error changes the behavior of the correct code.

For each error of errors/errors.json: call the function of the check on the
correct code, and on a copy with the patch. The error counts only if the
correct code gives the value `right`, which was worked out by hand, and the
code with the patch gives a different value or an exception.
"""
import json
import os
import subprocess
import sys
import tempfile
import shutil

ROOT = os.path.dirname(os.path.abspath(__file__))
CALL = """
import importlib, json, sys
sys.path.insert(0, sys.argv[1])
module = importlib.import_module(sys.argv[2])
check = json.loads(sys.argv[3])
try:
    value = getattr(module, check["function"])(*check["args"])
except Exception as error:
    value = "exception " + type(error).__name__
print(json.dumps(value))
"""


def call(folder, module, check):
    done = subprocess.run(
        [sys.executable, "-I", "-B", "-c", CALL, folder, module, json.dumps(check)],
        capture_output=True, text=True, timeout=60)
    if done.returncode:
        # The module does not load: that is a broken patch, not a planted error.
        raise RuntimeError(done.stderr)
    return json.loads(done.stdout)


def same(a, b):
    if isinstance(a, list) and isinstance(b, list):
        return len(a) == len(b) and all(same(p, q) for p, q in zip(a, b))
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return abs(a - b) <= 1e-9 * max(1.0, abs(a), abs(b))
    return a == b


def main():
    with open(os.path.join(ROOT, "errors", "errors.json")) as f:
        errors = json.load(f)
    code = os.path.join(ROOT, "code")
    proved = 0
    for error in errors:
        check = error["check"]
        with tempfile.TemporaryDirectory() as folder:
            copy = os.path.join(folder, "code")
            shutil.copytree(code, copy, ignore=shutil.ignore_patterns("__pycache__"))
            patch = os.path.join(ROOT, "errors", error["id"] + ".patch")
            subprocess.run(["git", "apply", patch], cwd=copy, check=True,
                           env=dict(os.environ, GIT_CEILING_DIRECTORIES=folder))
            right = call(code, error["module"], check)
            wrong = call(copy, error["module"], check)
        good = same(right, check["right"]) and not same(wrong, check["right"])
        proved += good
        print(f"{error['id']} {'changed' if good else 'NOT PROVED'}: "
              f"{check['function']} correct {right} planted {wrong} ({error['kind']})")
    print(f"{proved} of {len(errors)}")
    return 0 if proved == len(errors) else 1


if __name__ == "__main__":
    sys.exit(main())
