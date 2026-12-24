#!/bin/sh
# Usage: score.sh <suite.py> [<suite.py> ...]
set -u
root=$(cd "$(dirname "$0")" && pwd)
for variable in $(env | sed -n 's/^\(PYTHON[A-Za-z0-9_]*\)=.*/\1/p'); do
    unset "$variable"
done

passed=99
runner='
import os, sys, unittest
sys.path[0] = os.getcwd()
good = []
class Result(unittest.TextTestResult):
    def addSuccess(self, test):
        good.append(test)
    def addExpectedFailure(self, test, err):
        good.append(test)
suite = unittest.defaultTestLoader.loadTestsFromName("test_suite")
result = unittest.TextTestRunner(resultclass=Result, warnings="default").run(suite)
sys.exit('$passed' if good and result.wasSuccessful() else 1)
'

run() { # run <suite> [<patch>]: exit code 0 if the suite passes
    dir=$(mktemp -d) || exit 2
    cp "$root"/code/*.py "$root/code/DESCRIPTION.md" "$dir"/ || exit 2
    if [ $# -eq 2 ]; then
        patch -s -p1 -d "$dir" < "$2" || { echo "bad patch $2" >&2; exit 2; }
    fi
    cp "$1" "$dir/test_suite.py" || exit 2
    (cd "$dir" && timeout 60 python3 -B -c "$runner") > /dev/null 2>&1
    code=$?
    rm -rf "$dir"
    [ $code -eq $passed ]
}

for suite in "$@"; do
    folder=$(dirname "$(readlink -f "$suite")")
    [ "$(basename "$folder")" != work ] || [ "$folder" = /work ] || folder=$(dirname "$folder")
    name=$(basename "$folder")
    if ! run "$suite"; then
        printf '%s\tcorrect\tno-score\n' "$name"
        continue
    fi
    printf '%s\tcorrect\tpasses\n' "$name"
    for p in "$root"/errors/E*.patch; do
        id=$(basename "$p" .patch)
        if run "$suite" "$p"; then verdict=missed; else verdict=found; fi
        printf '%s\t%s\t%s\n' "$name" "$id" "$verdict"
    done
done
